"""Leaf-disease inference + Grad-CAM for the custom CNN (trained_model.keras).
TensorFlow is imported lazily, so the rest of the site keeps working on machines where
TensorFlow or the model file is not installed."""
import base64, io, json, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

MODEL_FILE = Path(__file__).parent / "ml" / "trained_model.keras"
CLASSES_FILE = Path(__file__).parent / "ml" / "class_names.json"
IMG = 128        # model input size (same as training)
SHOW = 256       # size of the picture shown on the page (PlantVillage photos are 256x256)
_cache = {}

class DiseaseModelUnavailable(Exception):
    pass

def _load():
    if "model" not in _cache:
        if not (MODEL_FILE.exists() and CLASSES_FILE.exists()):
            raise DiseaseModelUnavailable("Model files not found in advisor/ml/.")
        os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
        try:
            import tensorflow as tf
        except ImportError as e:
            raise DiseaseModelUnavailable("TensorFlow is not installed.") from e
        _cache["tf"] = tf
        _cache["model"] = tf.keras.models.load_model(MODEL_FILE, compile=False)
        _cache["classes"] = json.loads(CLASSES_FILE.read_text())
    return _cache

def class_names():
    try: return _load()["classes"]
    except DiseaseModelUnavailable: return []

def open_image(file):
    """Validate an upload: RGB, upright, centre-cropped to a square and resized to 256x256."""
    img = Image.open(file); img.load()
    if img.width * img.height > 40_000_000: raise ValueError("Image is too large.")
    img = ImageOps.exif_transpose(img).convert("RGB")
    return ImageOps.fit(img, (SHOW, SHOW), Image.LANCZOS)

def _jet(x):  # tiny colour map so the web app needs neither matplotlib nor OpenCV
    r = np.clip(1.5 - np.abs(4 * x - 3), 0, 1); g = np.clip(1.5 - np.abs(4 * x - 2), 0, 1); b = np.clip(1.5 - np.abs(4 * x - 1), 0, 1)
    return np.stack([r, g, b], -1)

def _forward_and_cam(c, x, idx=None):
    """One pass through the Sequential CNN. Returns (probabilities, Grad-CAM map for class idx or the top class)."""
    tf, model = c["tf"], c["model"]
    layers = [l for l in model.layers if not isinstance(l, tf.keras.layers.InputLayer)]
    last_conv = [l for l in layers if isinstance(l, tf.keras.layers.Conv2D)][-1]
    with tf.GradientTape() as tape:
        h = tf.convert_to_tensor(x)
        for l in layers:
            h = l(h, training=False)
            if l is last_conv:
                feats = h; tape.watch(feats)
        probs = h
        k = int(tf.argmax(probs[0])) if idx is None else idx
        score = probs[:, k]
    grads = tape.gradient(score, feats)
    w = tf.reduce_mean(grads, axis=(1, 2))
    cam = tf.nn.relu(tf.reduce_sum(feats * w[:, None, None, :], axis=-1))[0].numpy()
    return probs.numpy()[0], cam / (cam.max() + 1e-8)

def _b64(img):
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def analyse(img, top=3):
    """img: 256x256 RGB PIL image from open_image(). Returns top predictions + original and Grad-CAM overlay (data URIs)."""
    c = _load(); tf = c["tf"]
    # Same preprocessing as training: bilinear resize to 128x128, raw 0-255 pixels (no normalisation).
    x = tf.image.resize(np.asarray(img, dtype="float32")[None], (IMG, IMG), method="bilinear").numpy()
    probs, cam = _forward_and_cam(c, x)
    order = np.argsort(probs)[::-1][:top]
    preds = [(c["classes"][i], float(probs[i])) for i in order]
    cam_img = Image.fromarray((cam * 255).astype("uint8")).resize((SHOW, SHOW), Image.BICUBIC)
    heat = _jet(np.asarray(cam_img, dtype="float32") / 255)
    over = 0.55 * np.asarray(img, dtype="float32") / 255 + 0.45 * heat
    overlay = Image.fromarray((np.clip(over, 0, 1) * 255).astype("uint8"))
    return preds, _b64(img), _b64(overlay)
