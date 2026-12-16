"""Conservo el orden experimental y expongo probabilidades sin confundirlas con precisión."""
import numpy as np
from model.model_loader import CLASS_CODES, CLASS_LABELS

def format_predictions(probs):
    probs = np.asarray(probs, dtype=float)
    if probs.shape != (6,) or not np.isfinite(probs).all() or (probs < 0).any() or (probs > 1).any() or not np.isclose(probs.sum(), 1, atol=1e-5):
        raise RuntimeError("Vector de probabilidades inválido.")
    chosen = int(np.argmax(probs))
    results = [
        {"class_code": code, "class_index": i, "disease": label, "probability": float(probs[i] * 100)}
        for i, (code, label) in enumerate(zip(CLASS_CODES, CLASS_LABELS))
    ]
    return {"predicted_index": chosen, "predicted_class": CLASS_LABELS[chosen],
            "predicted_code": CLASS_CODES[chosen], "results": sorted(results, key=lambda x: -x["probability"])}
