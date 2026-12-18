"""Evaluate the trained model.  Usage: python evaluate.py path/to/dataset [model_name]
Uses the same 20% validation split as train.py. Prints accuracy and a per-class report
and saves model/confusion_matrix_<name>.png (use these figures in your report)."""
import json, sys
from pathlib import Path
import numpy as np, tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).parent / "model"
classes = json.loads((out / "classes.json").read_text())
# Same arguments as train.py (same seed, shuffle left on) so this is exactly the held-out 20%.
val = tf.keras.utils.image_dataset_from_directory(sys.argv[1], validation_split=0.2, subset="validation",
        seed=42, image_size=(224, 224), batch_size=32)
name = sys.argv[2] if len(sys.argv) > 2 else "leaf_model"
model = tf.keras.models.load_model(out / f"{name}.keras")
print("Model:", name)
y_true, y_pred = [], []
for x, y in val:  # one pass, so images and labels stay aligned
    y_pred.append(model.predict_on_batch(x).argmax(axis=1)); y_true.append(y.numpy())
y_true, y_pred = np.concatenate(y_true), np.concatenate(y_pred)
labels = list(range(len(classes)))
print("Test images:", len(y_true))
print("Accuracy: %.2f%%" % (100 * (y_true == y_pred).mean()))
print(classification_report(y_true, y_pred, labels=labels, target_names=classes, zero_division=0))
fig, ax = plt.subplots(figsize=(10, 10))
ConfusionMatrixDisplay(confusion_matrix(y_true, y_pred, labels=labels)).plot(ax=ax, xticks_rotation=90, colorbar=False)
ax.set_xticklabels(classes, rotation=90); ax.set_yticklabels(classes)
plt.tight_layout(); plt.savefig(out / f"confusion_matrix_{name}.png", dpi=150)          