import sys
import webbrowser
from app import app

if __name__ == "__main__":
    port = 5000
    url = f"http://127.0.0.1:{port}"
    print(f"\n" + "="*70)
    print(" Smart Hospital Scoring & Recommendation System (Chennai Demo)")
    print(" Authors: Riyansh Lunia, Snehapriya Roy, Zahra Jeelani")
    print(" Powered by: Random Forest & XGBoost Regressors")
    print(f" Web Server running at: {url}")
    print("="*70 + "\n")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    app.run(host="0.0.0.0", port=port, debug=False)
