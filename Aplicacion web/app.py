"""Aplicativo local de investigación; no persiste las fotografías enviadas."""
import base64
import io
import threading
import time
import os
from flask import Flask, render_template, request, jsonify
from PIL import Image
from model.preprocess import preprocess_image, MAX_BYTES
from model.predictor import format_predictions
from model.gradcam import generate_heatmap, create_gradcam_image
from model.model_loader import load_model_and_probe, MODEL_NAME, MODEL_SHA256

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES + 1024 * 1024
_inference_lock = threading.Lock()

def as_png_uri(rgb):
    buffer = io.BytesIO()
    Image.fromarray(rgb).save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")

@app.route("/")
def home():
    return render_template("index.html", model_name=MODEL_NAME)

@app.after_request
def no_cache(response):
    if request.path == "/predict":
        response.headers["Cache-Control"] = "no-store"
    return response

@app.errorhandler(413)
def too_large(error):
    return jsonify(error="La imagen supera el límite admitido de 20 MB."), 413

@app.route("/predict", methods=["POST"])
def predict():
    upload = request.files.get("image")
    if upload is None or not upload.filename:
        return jsonify(error="Seleccione una imagen JPEG o PNG."), 400
    start = time.perf_counter()
    try:
        rgb, batch, method = preprocess_image(upload.stream.read(MAX_BYTES + 1), upload.filename)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Error de preprocesamiento.")
        return jsonify(error="No se pudo preparar la entrada del modelo."), 500
    try:
        with _inference_lock:
            _, probe = load_model_and_probe()
            inference_start = time.perf_counter()
            probs, logits, target, native, resized = generate_heatmap(batch, probe)
            inference_seconds = time.perf_counter() - inference_start
        data = format_predictions(probs)
        if target != data["predicted_index"]:
            raise RuntimeError("Clase objetivo discordante.")
        overlay = create_gradcam_image(rgb, resized)
        return jsonify(
            best_class=data["predicted_class"], best_code=data["predicted_code"], predicted_index=target,
            predictions=data["results"], model=MODEL_NAME, model_sha256=MODEL_SHA256,
            gradcam_target=target, gradcam_native=native.tolist(), gradcam_positive=bool(native.max() > 0),
            gradcam_image=as_png_uri(overlay), processed_image=as_png_uri(rgb),
            preprocessing=method, inference_seconds=inference_seconds,
            total_seconds=time.perf_counter() - start,
        )
    except Exception:
        app.logger.exception("Error de inferencia.")
        return jsonify(error="No fue posible completar la inferencia. Consulte el registro local."), 500

if __name__ == "__main__":
    load_model_and_probe()  # Verifico el modelo antes de abrir el servidor.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
