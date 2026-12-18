import json
from functools import lru_cache
from pathlib import Path
from PIL import Image

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
MIN_CONFIDENCE = 0.60

@lru_cache(maxsize=1)
def load():
    import tensorflow as tf
    model = tf.keras.models.load_model(MODEL_DIR / "leaf_model.keras")
    classes = json.loads((MODEL_DIR / "classes.json").read_text())
    return model, classes

def predict(file):
    import numpy as np
    model, classes = load()
    img = Image.open(file).convert("RGB").resize((224, 224))
    scores = model.predict(np.array(img, dtype="float32")[None], verbose=0)[0]
    best = int(scores.argmax())
    return classes[best], float(scores[best])

def model_ready():
    return (MODEL_DIR / "leaf_model.keras").exists()
