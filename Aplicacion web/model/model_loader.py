"""Modelo inmutable y contrato de inferencia del experimento seleccionado."""
from pathlib import Path
from functools import lru_cache
import hashlib
import os

MODEL_PATH = Path(__file__).resolve().parent / "modelo.keras"
MODEL_SHA256 = "2d78aaec876cb5e00becced363d478e6b7d387b3e22a8f9d76c2af15ee490a14"
MODEL_NAME = "DenseNet121"
CLASS_CODES = ("AgeDegeneration", "Cataract", "DiabeticRetinopathy", "Glaucoma", "Healthy", "Myopia")
CLASS_LABELS = ("Degeneracion Macular por Edad", "Catarata", "Retinopatia Diabetica", "Glaucoma", "Sano", "Miopía")
LAST_CONV_LAYER = "gradcam_features"
LOGIT_LAYER = "logits"
PROB_LAYER = "probabilidades"

def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

@lru_cache(maxsize=1)
def load_model_and_probe():
    """Cargo una sola vez, sin compilación ni modificaciones de pesos."""
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf
    if sha256_file(MODEL_PATH) != MODEL_SHA256:
        raise RuntimeError("El archivo modelo.keras no coincide con el modelo de integración.")
    keras = tf.keras
    keras.backend.set_image_data_format("channels_last")
    keras.mixed_precision.set_global_policy("float32")
    keras.utils.set_random_seed(42)
    try:
        tf.config.experimental.enable_op_determinism()
    except (AttributeError, NotImplementedError, RuntimeError):
        pass
    model = keras.models.load_model(str(MODEL_PATH), compile=False, safe_mode=True)
    if tuple(model.input_shape[1:]) != (224, 224, 3) or model.output_shape[-1] != len(CLASS_CODES):
        raise RuntimeError("Dimensiones de entrada/salida incompatibles.")
    feat = model.get_layer(LAST_CONV_LAYER).output
    lg = model.get_layer(LOGIT_LAYER).output
    prob = model.get_layer(PROB_LAYER).output
    if tuple(feat.shape[1:3]) != (7, 7) or lg.shape[-1] != 6 or prob.shape[-1] != 6:
        raise RuntimeError("Capas de explicación incompatibles.")
    if model.get_layer(PROB_LAYER).activation.__name__ != "softmax":
        raise RuntimeError("La salida no es softmax.")
    # La firma del archivo garantiza que las capas internas de normalización son las examinadas.
    probe = keras.Model(model.inputs, [feat, lg, prob])
    return model, probe
