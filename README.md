# Fruit Freshness Checker
CV: OpenCV. ML: MobileNetV2 transfer learning. AI: LLM storage tips. Java: scan history service.

## Run (Python 3.11 or 3.12, JDK 11+)
    python -m venv venv
    venv\Scripts\activate          # Mac: source venv/bin/activate
    pip install -r requirements.txt
    python app.py                  # open http://127.0.0.1:5000

History (optional, second terminal):

    cd java
    javac HistoryServer.java
    java HistoryServer

## Train the model
Without training, the app runs in DEMO MODE: it only measures dark patches, so don't rely on it.
1. Download "Fruits fresh and rotten for classification" from Kaggle.
2. Copy its class folders (freshapples, rottenapples, ...) into dataset/train and dataset/test.
3. Run `python train.py`, then restart app.py.

## AI tips (optional)
Set LLM_API_KEY (an OpenRouter key) before starting app.py. LLM_MODEL and LLM_URL can override defaults.
Without a key, built-in tips are shown.

A photo cannot prove fruit is safe to eat.
# fruit-freshness-checker
