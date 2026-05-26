"""
core/predictor.py — Single responsibility: load models and run inference.
"""
import os
import numpy as np
import cv2
import tensorflow as tf
from tensorflow.keras.applications.efficientnet import preprocess_input

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, '..', 'models')

MODALITY_CONFIG = {
    'Ultrasound': {
        'model_file': 'ultrasound_model.h5',
        'classes':    ['benign', 'malignant'],
    },
    'Histopathology': {
        'model_file': 'histopathology_model.h5',
        'classes':    ['benign', 'malignant'],
    },
    'MRI': {
        'model_file': 'mri_model.h5',
        'classes':    ['benign', 'malignant'],
    },
    'CT/X-ray': {
        'model_file': 'ct_xray_model.h5',
        'classes':    ['benign', 'malignant'],
    },
}

IMG_SIZE = 224
_model_cache: dict = {}


def get_model_path(modality: str) -> str:
    cfg = MODALITY_CONFIG[modality]
    return os.path.abspath(os.path.join(MODELS_DIR, cfg['model_file']))


def is_model_available(modality: str) -> bool:
    return os.path.isfile(get_model_path(modality))


def load_model(modality: str) -> tf.keras.Model:
    if modality not in _model_cache:
        path = get_model_path(modality)
        _model_cache[modality] = tf.keras.models.load_model(
            path,
            custom_objects={'preprocess_input': preprocess_input}
        )
    return _model_cache[modality]


def preprocess_image(image_path: str) -> np.ndarray:
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    # Return raw [0,255] float32 — EfficientNetB3 preprocess_input is inside the model
    return img.astype('float32')[np.newaxis, ...]


def predict(modality: str, image_path: str) -> dict:
    """Returns {'classes': [...], 'confidences': [...], 'top_class': str, 'top_confidence': float}"""
    model   = load_model(modality)
    tensor  = preprocess_image(image_path)
    probs   = model.predict(tensor, verbose=0)[0]
    classes = MODALITY_CONFIG[modality]['classes']
    top_idx = int(np.argmax(probs))
    return {
        'classes':        classes,
        'confidences':    [float(p) for p in probs],
        'top_class':      classes[top_idx],
        'top_confidence': float(probs[top_idx]),
    }


GRADCAM_LAYER = 'top_conv'


def generate_gradcam(modality: str, image_path: str, class_idx: int) -> np.ndarray:
    """Returns a Grad-CAM heatmap blended onto the original image (RGB uint8, 224x224)."""
    path  = get_model_path(modality)
    model = tf.keras.models.load_model(
        path, compile=False,
        custom_objects={'preprocess_input': preprocess_input}
    )
    tensor = preprocess_image(image_path)

    sub = next((l for l in model.layers if isinstance(l, tf.keras.Model)), None)

    if sub:
        # Model structure: input → lambda(preprocess) → efficientnetb3 → dense layers
        conv_layer = sub.get_layer(GRADCAM_LAYER)
        extractor  = tf.keras.Model(inputs=sub.input, outputs=[conv_layer.output, sub.output])
        sub_idx    = model.layers.index(sub)
        # run pre-layers (Lambda/preprocess) without training kwarg — Lambda doesn't accept it
        x = tf.constant(tensor)
        for layer in model.layers[1:sub_idx]:   # skip InputLayer
            x = layer(x)
        with tf.GradientTape() as tape:
            conv_out, sub_out = extractor(x, training=False)
            tape.watch(conv_out)
            out = sub_out
            for layer in model.layers[sub_idx + 1:]:
                out = layer(out, training=False)
            loss = out[:, class_idx]
    else:
        conv_layer = model.get_layer(GRADCAM_LAYER)
        extractor  = tf.keras.Model(inputs=model.input, outputs=[conv_layer.output, model.output])
        with tf.GradientTape() as tape:
            conv_out, preds = extractor(tensor, training=False)
            tape.watch(conv_out)
            loss = preds[:, class_idx]

    grads   = tape.gradient(loss, conv_out)[0]
    weights = tf.reduce_mean(grads, axis=(0, 1))
    cam     = tf.reduce_sum(conv_out[0] * weights, axis=-1).numpy()
    cam     = np.maximum(cam, 0)
    cam     = cam / (cam.max() + 1e-8)

    cam_resized = cv2.resize(cam, (IMG_SIZE, IMG_SIZE))
    heatmap     = cv2.applyColorMap(np.uint8(255 * cam_resized), cv2.COLORMAP_JET)
    heatmap     = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)

    orig = cv2.imread(image_path)
    orig = cv2.resize(orig, (IMG_SIZE, IMG_SIZE))
    orig = cv2.cvtColor(orig, cv2.COLOR_BGR2RGB)

    return (0.55 * orig + 0.45 * heatmap).astype(np.uint8)
