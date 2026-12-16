"""Validación binaria y geometría reproducible, sin normalización externa."""
import io
import re
import warnings
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageFile, UnidentifiedImageError
from scipy.ndimage import binary_opening, binary_closing, label, binary_fill_holes

SIZE = 224
MAX_PIXELS = 50_000_000
MAX_BYTES = 20 * 1024 * 1024
JPEG_EXT = {".jpg", ".jpeg", ".jfif"}
TIFF_SIGNATURES = (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+")
Image.MAX_IMAGE_PIXELS = MAX_PIXELS
ImageFile.LOAD_TRUNCATED_IMAGES = False

def validate_and_open(data: bytes, filename: str):
    """Rechazo TIFF reales/disfrazados y archivos con .tif/.tiff en el nombre."""
    if not filename or not data:
        raise ValueError("Seleccione un archivo de imagen.")
    if len(data) > MAX_BYTES:
        raise ValueError("El archivo supera el límite de 20 MB.")
    if re.search(r"\.tiff?", filename, re.I) or data[:4] in TIFF_SIGNATURES:
        raise ValueError("No se admiten archivos TIFF ni archivos con nombre TIFF.")
    suffix = Path(filename).suffix.lower()
    expected = "JPEG" if suffix in JPEG_EXT else "PNG" if suffix == ".png" else None
    actual = "JPEG" if data.startswith(b"\xff\xd8\xff") else "PNG" if data.startswith(b"\x89PNG\r\n\x1a\n") else None
    if not expected or actual != expected:
        raise ValueError("Solo se admiten JPEG o PNG con firma binaria compatible.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as source:
                if source.format != expected or source.width * source.height > MAX_PIXELS or getattr(source, "n_frames", 1) != 1:
                    raise ValueError("Formato interno, dimensiones o número de fotogramas no admitidos.")
                if min(source.size) < SIZE:
                    raise ValueError("La imagen debe tener al menos 224 × 224 píxeles.")
                source.verify()
            with Image.open(io.BytesIO(data)) as source:
                source.load()
                orientation = source.getexif().get(274, 1)
                direct = expected == "JPEG" and source.size == (SIZE, SIZE) and source.mode == "RGB" and orientation == 1
                image = ImageOps.exif_transpose(source)
                if image.mode in ("RGBA", "LA") or "transparency" in image.info:
                    rgba = image.convert("RGBA")
                    image = Image.alpha_composite(Image.new("RGBA", rgba.size, (0, 0, 0, 255)), rgba)
                image = image.convert("RGB")
        return image, direct
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValueError("No se pudo decodificar la imagen de forma segura.") from exc

def mask_field(rgb):
    """Misma estimación del campo visible que en la consolidación del dataset."""
    v = rgb.max(axis=2)
    m = (v > 25) & (rgb.sum(axis=2, dtype=np.uint16) > 80)
    m = binary_opening(m, iterations=1, border_value=1) & m
    m = binary_closing(m, iterations=2, border_value=1) | m
    lab, n = label(m)
    if n:
        counts = np.bincount(lab.ravel())
        counts[0] = 0
        m = binary_fill_holes(lab == counts.argmax())
    return m

def standardize_geometry(image):
    """Aplico recorte centrado si retiene al menos 98 % del campo; si no, letterbox."""
    w, h = image.size
    mini = image.copy()
    mini.thumbnail((320, 320), Image.Resampling.LANCZOS)
    m = mask_field(np.asarray(mini))
    side = min(w, h)
    x, y = (w - side) // 2, (h - side) // 2
    yy, xx = np.indices(m.shape)
    inside = (((xx + .5) * w / m.shape[1] >= x) & ((xx + .5) * w / m.shape[1] < x + side)
              & ((yy + .5) * h / m.shape[0] >= y) & ((yy + .5) * h / m.shape[0] < y + side))
    retention = float((m & inside).sum() / m.sum()) if m.any() else None
    if m.mean() >= .12 and retention is not None and retention >= .98:
        return image.crop((x, y, x + side, y + side)).resize((SIZE, SIZE), Image.Resampling.LANCZOS), "center_crop"
    scaled = image.copy()
    scaled.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (SIZE, SIZE), (0, 0, 0))
    canvas.paste(scaled, ((SIZE - scaled.width) // 2, (SIZE - scaled.height) // 2))
    return canvas, "letterbox"

def prepare_jpeg(data, filename):
    """El JPEG canónico de test se conserva byte a byte; no se recomprime."""
    image, direct = validate_and_open(data, filename)
    if direct:
        return data, "jpeg_224_directo"
    normalized, method = standardize_geometry(image)
    buf = io.BytesIO()
    normalized.save(buf, format="JPEG", quality=95, subsampling=0, optimize=False, progressive=False)
    return buf.getvalue(), method

def preprocess_image(data, filename):
    canonical, method = prepare_jpeg(data, filename)
    import tensorflow as tf
    rgb = tf.io.decode_jpeg(canonical, channels=3)
    rgb = tf.ensure_shape(rgb, (224, 224, 3)).numpy()
    # El modelo contiene Rescaling y Normalization; no aplicar preprocess_input.
    return rgb, rgb[None].astype(np.float32), method
