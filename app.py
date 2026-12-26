import json, os, urllib.parse, urllib.request
import cv2, numpy as np
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
MODEL, LABELS = None, []
if os.path.exists("model/fruit.keras"):
    import tensorflow as tf
    MODEL = tf.keras.models.load_model("model/fruit.keras")
    with open("model/labels.json") as f:
        LABELS = json.load(f)

def classify(img):
    """Return (fruit, is_fresh, confidence, mode)."""
    if MODEL:
        x = cv2.cvtColor(cv2.resize(img, (224, 224)), cv2.COLOR_BGR2RGB)
        p = MODEL.predict(x[None].astype("float32"), verbose=0)[0]
        label = LABELS[int(p.argmax())]
        fruit = label.replace("fresh", "").replace("rotten", "").strip("_ ")
        return fruit, label.startswith("fresh"), float(p.max()), "trained model"
    # Demo mode: share of dark pixels on the fruit (rough, not real ML)
    hsv = cv2.cvtColor(cv2.resize(img, (300, 300)), cv2.COLOR_BGR2HSV)
    fruit_px = (hsv[:, :, 1] > 40) | (hsv[:, :, 2] < 90)
    dark = (hsv[:, :, 2] < 90) & fruit_px
    ratio = dark.sum() / max(fruit_px.sum(), 1)
    return "fruit", bool(ratio < 0.15), None, "demo mode (not trained)"

def storage_tips(fruit, fresh):
    if not fresh:
        fallback = "It looks spoiled. Don't eat it if it is mouldy, leaking or smells sour. Keep it away from other fruit."
    else:
        fallback = {"banana": "Keep at room temperature, away from other ripening fruit.",
                    "apple": "Refrigerate in a loose bag, away from leafy vegetables.",
                    "orange": "Keep somewhere cool and airy, or refrigerate for longer life."
                    }.get(fruit.rstrip("s"), "Keep cool and dry, and wash only before eating.")
    key = os.getenv("LLM_API_KEY")
    if not key:
        return fallback, "built-in"
    state = "fresh" if fresh else "spoiled"
    body = {"model": os.getenv("LLM_MODEL", "openrouter/auto"), "messages": [{"role": "user",
            "content": f"Give 3 short, safe storage or disposal tips for a {state} {fruit}."}]}
    req = urllib.request.Request(os.getenv("LLM_URL", "https://openrouter.ai/api/v1/chat/completions"),
        json.dumps(body).encode(), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)["choices"][0]["message"]["content"], "AI"
    except Exception as e:
        app.logger.warning("AI tips failed: %s", e)
        return fallback, "built-in"

def java(path, data=None):
    """Talk to the optional Java history service."""
    try:
        body = urllib.parse.urlencode(data).encode() if data else None
        with urllib.request.urlopen("http://127.0.0.1:8081" + path, body, timeout=2) as r:
            return r.read().decode()
    except OSError:
        return ""

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/scan")
def scan():
    f = request.files.get("image")
    data = np.frombuffer(f.read(), np.uint8) if f else np.array([], np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
    if img is None:
        return jsonify(error="Choose a JPG or PNG photo of one fruit."), 400
    fruit, fresh, conf, mode = classify(img)
    tips, source = storage_tips(fruit, fresh)
    java("/history", {"fruit": fruit, "result": "Fresh" if fresh else "Rotten"})
    return jsonify(fruit=fruit, fresh=fresh, confidence=conf, mode=mode, tips=tips, source=source)

@app.get("/history")
def history():
    return jsonify(java("/history").splitlines())

if __name__ == "__main__":
    app.run(debug=False)
