"""Train the leaf disease model.  Usage: python train.py path/to/dataset [--epochs 3] [--finetune 3] [--name leaf_model_finetuned]
The dataset folder holds one sub-folder of images per class."""
import argparse, json
from pathlib import Path
import tensorflow as tf
from tensorflow.keras import layers

ap = argparse.ArgumentParser()
ap.add_argument("data")
ap.add_argument("--epochs", type=int, default=5)
ap.add_argument("--weights", default="imagenet")
ap.add_argument("--finetune", type=int, default=0, help="extra epochs that also train the top layers of MobileNetV2")
ap.add_argument("--name", default="leaf_model", help="model file name (without .keras)")
args = ap.parse_args()

def split(subset):
    return tf.keras.utils.image_dataset_from_directory(
        args.data, validation_split=0.2, subset=subset, seed=42, image_size=(224, 224), batch_size=32)

train, val = split("training"), split("validation")
classes = train.class_names

base = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False,
                                         weights=None if args.weights == "none" else args.weights)
base.trainable = False
inp = layers.Input((224, 224, 3))
x = layers.RandomFlip("horizontal")(inp)
x = layers.RandomRotation(0.1)(x)
x = layers.Rescaling(1 / 127.5, offset=-1)(x)
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
model = tf.keras.Model(inp, layers.Dense(len(classes), activation="softmax")(x))
model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, validation_data=val, epochs=args.epochs)

if args.finetune:  # phase 2: unfreeze the last 30 layers and train gently
    base.trainable = True
    for layer in base.layers[:-30]:
        layer.trainable = False
    model.compile(tf.keras.optimizers.Adam(1e-5), "sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train, validation_data=val, epochs=args.finetune)

out = Path(__file__).parent / "model"
out.mkdir(exist_ok=True)
model.save(out / f"{args.name}.keras")
(out / "classes.json").write_text(json.dumps(classes))
print("Saved model for classes:", classes)