from flask import Flask, request
import json, os
from datetime import datetime
from collections import Counter
import urllib.request

app = Flask(__name__)
LOG_FILE = "visits.json"


def get_location(ip):
    """Returns (country, state/region, city); 'Unknown' if lookup fails."""
    try:
        url = f"https://ipapi.co/{ip}/json/"
        with urllib.request.urlopen(url, timeout=3) as r:
            data = json.loads(r.read().decode())
            country = data.get("country_name", "Unknown")
            state = data.get("region", "Unknown")
            city = data.get("city", "Unknown")
            return country, state, city
    except Exception:
        return "Unknown", "Unknown", "Unknown"


def load_visits():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            return json.load(f)
    return []


def save_visit(record):
    data = load_visits()
    data.append(record)
    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=2)


@app.route("/")
def home():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr).split(",")[0].strip()
    country, state, city = get_location(ip)

    record = {
        "time": datetime.utcnow().isoformat(),
        "country": country,
        "state": state,
        "city": city
    }
    save_visit(record)

    return "<h1>Welcome!</h1>"


@app.route("/stats")
def stats():
    data = load_visits()
    if not data:
        return "No visits yet."

    total = len(data)
    countries = Counter(d["country"] for d in data)
    states = Counter(f'{d["country"]} - {d["state"]}' for d in data)
    cities = Counter(f'{d["state"]} - {d["city"]}' for d in data)

    html = f"<h2>Total visits: {total}</h2>"
    html += "<h3>By country</h3><pre>" + json.dumps(countries, indent=2) + "</pre>"
    html += "<h3>By state/region</h3><pre>" + json.dumps(states, indent=2) + "</pre>"
    html += "<h3>By city</h3><pre>" + json.dumps(cities, indent=2) + "</pre>"
    return html


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
