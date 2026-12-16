"""Grad-CAM con logits y visualización del notebook de fidelidad."""
import numpy as np
from matplotlib import colormaps

def normalize_map(raw):
    raw = np.asarray(raw, dtype=np.float32)
    if raw.shape != (7, 7) or not np.isfinite(raw).all():
        raise RuntimeError("Mapa espacial inválido.")
    activated = np.maximum(raw, 0)
    maxval = float(activated.max())
    return activated / maxval if maxval > 0 else np.zeros_like(activated)

def generate_heatmap(img_array, probe, pred_index=None):
    """La decisión y su mapa proceden de la misma pasada de inferencia."""
    import tensorflow as tf
    x = tf.convert_to_tensor(img_array, dtype=tf.float32)
    with tf.GradientTape() as tape:
        tape.watch(x)
        fmap, logits, probabilities = probe(x, training=False)
        chosen = int(tf.argmax(probabilities[0]).numpy()) if pred_index is None else int(pred_index)
        if not 0 <= chosen < 6:
            raise ValueError("Clase objetivo no válida.")
        score = logits[0, chosen]
    gradients = tape.gradient(score, fmap)
    if gradients is None:
        raise RuntimeError("No se obtuvo un gradiente conectado.")
    if not bool(tf.reduce_all(tf.math.is_finite(gradients)).numpy()) or not bool(tf.reduce_all(tf.math.is_finite(fmap)).numpy()):
        raise RuntimeError("Gradientes o activaciones no finitos.")
    np.testing.assert_allclose(tf.nn.softmax(logits, axis=-1).numpy(), probabilities.numpy(), rtol=1e-5, atol=1e-6)
    weights = tf.reduce_mean(gradients, axis=(0, 1, 2))
    raw = tf.reduce_sum(fmap[0] * weights, axis=-1).numpy().astype(np.float32)
    native = normalize_map(raw)
    up = np.clip(tf.image.resize(native[..., None], (224, 224), method="bilinear").numpy()[..., 0], 0, 1).astype(np.float32)
    return probabilities.numpy()[0], logits.numpy()[0], chosen, native, up

def create_gradcam_image(rgb, heatmap):
    """Jet RGB, opacidad 0.60, como el notebook de fidelidad."""
    if rgb.shape != (224, 224, 3) or heatmap.shape != (224, 224) or not np.isfinite(heatmap).all():
        raise RuntimeError("Dimensiones de mapa e imagen incompatibles.")
    # Un mapa nulo no tiene relevancia positiva: no inventar color de importancia.
    if not np.any(heatmap > 0):
        return rgb.copy()
    color = colormaps["jet"](heatmap)[..., :3]
    return np.uint8(np.rint(np.clip(.40 * (rgb.astype(np.float32) / 255.) + .60 * color, 0, 1) * 255))
