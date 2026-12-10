from flask import Flask, render_template, request, jsonify
import pandas as pd
import joblib
import os
from urllib.parse import urlsplit
from database.db import (
    init_db,
    save_scan,
    get_history,
    get_stats,
    clear_history
)
from feature_extraction import extract_features


app = Flask(__name__)
init_db()

# ==================================
# LOAD TRAINED MODEL
# ==================================

MODEL_PATH = "models/best_model.pkl"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Trained model not found!")

bundle = joblib.load(MODEL_PATH)

model = bundle["model"]
feature_names = bundle["feature_names"]

print("Loaded model:", bundle["model_name"])


# ==================================
# URL VALIDATION
# ==================================

def validate_url(url):

    url = url.strip()

    if not url:
        return None, "Please enter a URL."

    if len(url) > 2048:
        return None, "URL is too long."

    if any(char.isspace() for char in url):
        return None, "URL must not contain spaces."

    # Add scheme if user enters only a domain
    if "://" not in url:
        url = "https://" + url

    try:
        parsed = urlsplit(url)

        if parsed.scheme.lower() not in ["http", "https"]:
            return None, "Only HTTP and HTTPS URLs are supported."

        if not parsed.hostname:
            return None, "Please enter a valid URL."

        # Check malformed ports
        _ = parsed.port

        return url, None

    except ValueError:
        return None, "Invalid URL format."


# ==================================
# PHISHING INDICATORS
# ==================================

def get_indicators(features, url):

    indicators = []

    if not features["has_https"]:
        indicators.append({
            "name": "No HTTPS",
            "description": "The URL does not use HTTPS."
        })

    if features["has_ip"]:
        indicators.append({
            "name": "IP Address",
            "description": "The URL uses an IP address instead of a domain name."
        })

    if features["has_suspicious_keyword"]:
        indicators.append({
            "name": "Suspicious Keywords",
            "description": "The URL contains words commonly associated with account verification or login requests."
        })

    if features["has_shortener"]:
        indicators.append({
            "name": "URL Shortener",
            "description": "The URL uses a recognized shortening service."
        })

    if features["has_punycode"]:
        indicators.append({
            "name": "Punycode Domain",
            "description": "The hostname contains encoded international characters."
        })

    if features["url_length"] > 75:
        indicators.append({
            "name": "Long URL",
            "description": "The URL is unusually long."
        })

    if features["subdomain_count"] >= 3:
        indicators.append({
            "name": "Multiple Subdomains",
            "description": "The URL contains several subdomain levels."
        })

    if features["at_count"] > 0:
        indicators.append({
            "name": "At Symbol",
            "description": "The URL contains an @ character."
        })

    if features["has_port"]:
        indicators.append({
            "name": "Custom Port",
            "description": "The URL specifies an explicit port."
        })

    if not indicators:
        indicators.append({
            "name": "No Obvious Indicators",
            "description": "No obvious suspicious lexical indicators were detected."
        })

    return indicators


# ==================================
# HOME PAGE
# ==================================

@app.route("/")
def home():
    return render_template("index.html")


# ==================================
# URL ANALYSIS
# ==================================

@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True) or {}

    raw_url = data.get("url", "")

    url, error = validate_url(str(raw_url))

    if error:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    try:

        # Extract URL features
        features = extract_features(url)

        # Maintain exact model feature order
        feature_df = pd.DataFrame(
            [features]
        )[feature_names]

        # Prediction
        prediction = int(model.predict(feature_df)[0])

        # Find phishing probability by class label
        classes = list(model.classes_)
        phishing_index = classes.index(1)

        phishing_probability = model.predict_proba(
            feature_df
        )[0][phishing_index]

        risk_score = round(
            phishing_probability * 100, 2
        )

        # Risk category
        if risk_score >= 80:
            risk_level = "High"
        elif risk_score >= 50:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        # Prediction result
        result = (
            "Potentially Malicious"
            if prediction == 1
            else "Likely Legitimate"
        )

        indicators = get_indicators(features, url)
        # Save scan in SQLite database

        save_scan(
            url=url,
            prediction=prediction,
            result=result,
            risk_score=risk_score,
            risk_level=risk_level,
            indicators=indicators
)

        return jsonify({
            "success": True,
            "url": url,
            "result": result,
            "prediction": prediction,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "indicators": indicators
        })

    except Exception as e:

        app.logger.exception("URL analysis failed")

        return jsonify({
            "success": False,
            "error": "Unable to analyze this URL."
        }), 500

# ==================================
# SCAN HISTORY API
# ==================================

@app.route("/api/history", methods=["GET"])
def scan_history():

    search = request.args.get("search", "").strip()
    risk = request.args.get("risk", "").strip()

    history = get_history(search, risk)

    return jsonify({
        "success": True,
        "history": history
    })


# ==================================
# DASHBOARD STATISTICS API
# ==================================

@app.route("/api/stats", methods=["GET"])
def dashboard_stats():

    stats = get_stats()

    return jsonify({
        "success": True,
        "stats": stats
    })


# ==================================
# CLEAR HISTORY API
# ==================================

@app.route("/api/history/clear", methods=["POST"])
def delete_history():

    clear_history()

    return jsonify({
        "success": True,
        "message": "Scan history cleared successfully."
    })

if __name__ == "__main__":
    app.run(debug=False)