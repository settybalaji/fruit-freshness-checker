import json
import tensorflow as tf
from tensorflow.keras import layers

def load(path):
    return tf.keras.utils.image_dataset_from_directory(path, image_size=(224, 224), batch_size=32)

train, test = load("dataset/train"), load("dataset/test")
base = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights="imagenet")
base.trainable = False
model = tf.keras.Sequential([
    tf.keras.Input((224, 224, 3)),
    layers.RandomFlip(), layers.RandomRotation(0.1),
    layers.Rescaling(1 / 127.5, offset=-1),
    base, layers.GlobalAveragePooling2D(), layers.Dropout(0.2),
    layers.Dense(len(train.class_names), activation="softmax")])
model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, epochs=5)
print("Test accuracy:", model.evaluate(test)[1])
model.save("model/fruit.keras")
with open("model/labels.json", "w") as f:
    json.dump(train.class_names, f)
