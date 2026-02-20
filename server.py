from flask import Flask, request, jsonify
import os
import time

app = Flask(__name__)

# =============================
# 🔐 CONFIGURATION
# =============================

SECRET_API_KEY = "my_super_secret_key_123"

BLACKLIST_FILE = "blocked_numbers.txt"
SPAM_COUNT_FILE = "spam_counts.txt"
LOG_FILE = "api_logs.txt"

RATE_LIMIT = 10        # max requests
TIME_WINDOW = 60       # seconds
request_tracker = {}

spam_keywords = {
    "loan": 3,
    "credit card": 3,
    "offer": 2,
    "free": 2,
    "win": 2,
    "prize": 2,
    "insurance": 2
}

# =============================
# 🔧 HELPER FUNCTIONS
# =============================

def log_request(ip, number, category, risk):
    with open(LOG_FILE, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | {ip} | {number} | {category} | {risk}\n")

def calculate_score(text, keyword_dict):
    score = 0
    for word, weight in keyword_dict.items():
        if word in text:
            score += weight
    return score

def load_blacklist():
    if not os.path.exists(BLACKLIST_FILE):
        return set()
    with open(BLACKLIST_FILE, "r") as file:
        return set(file.read().splitlines())

def load_spam_counts():
    counts = {}
    if os.path.exists(SPAM_COUNT_FILE):
        with open(SPAM_COUNT_FILE, "r") as file:
            for line in file:
                number, count = line.strip().split(",")
                counts[number] = int(count)
    return counts

def save_spam_counts(counts):
    with open(SPAM_COUNT_FILE, "w") as file:
        for number, count in counts.items():
            file.write(f"{number},{count}\n")

def add_to_blacklist(number):
    with open(BLACKLIST_FILE, "a") as file:
        file.write(f"{number}\n")

def check_rate_limit(ip):
    current_time = time.time()

    if ip not in request_tracker:
        request_tracker[ip] = []

    request_tracker[ip] = [
        timestamp for timestamp in request_tracker[ip]
        if current_time - timestamp < TIME_WINDOW
    ]

    if len(request_tracker[ip]) >= RATE_LIMIT:
        return False

    request_tracker[ip].append(current_time)
    return True

def authenticate():
    client_key = request.headers.get("X-API-KEY")
    if client_key != SECRET_API_KEY:
        return False
    return True

# =============================
# 🚀 MAIN ANALYZE ENDPOINT
# =============================

@app.route("/analyze", methods=["POST"])
def analyze():

    if not authenticate():
        return jsonify({"error": "Unauthorized"}), 401

    ip = request.remote_addr

    if not check_rate_limit(ip):
        return jsonify({"error": "Too Many Requests"}), 429

    data = request.json
    number = data.get("number")
    message = data.get("message")

    blacklist = load_blacklist()

    if number in blacklist:
        log_request(ip, number, "Blocked", "High")
        return jsonify({
            "status": "blocked",
            "reason": "Number is blacklisted"
        })

    spam_score = calculate_score(message.lower(), spam_keywords)

    category = "Personal"
    confidence = 40
    risk = "Low"

    if spam_score > 0:
        category = "Spam"
        confidence = min(95, spam_score * 20)
        risk = "High"

        spam_counts = load_spam_counts()
        spam_counts[number] = spam_counts.get(number, 0) + 1
        save_spam_counts(spam_counts)

        if spam_counts[number] >= 3:
            add_to_blacklist(number)

    log_request(ip, number, category, risk)

    return jsonify({
        "number": number,
        "category": category,
        "confidence": confidence,
        "risk": risk
    })

# =============================
# 🔎 ADMIN ENDPOINTS
# =============================

@app.route("/logs", methods=["GET"])
def view_logs():

    if not authenticate():
        return jsonify({"error": "Unauthorized"}), 401

    if not os.path.exists(LOG_FILE):
        return jsonify({"logs": []})

    with open(LOG_FILE, "r") as f:
        lines = f.readlines()

    return jsonify({"logs": lines})


@app.route("/blacklist", methods=["GET"])
def view_blacklist():

    if not authenticate():
        return jsonify({"error": "Unauthorized"}), 401

    blacklist = load_blacklist()
    return jsonify({"blacklisted_numbers": list(blacklist)})


@app.route("/stats", methods=["GET"])
def view_stats():

    if not authenticate():
        return jsonify({"error": "Unauthorized"}), 401

    counts = load_spam_counts()
    total_spam = sum(counts.values())
    total_numbers = len(counts)

    return jsonify({
        "total_flagged_numbers": total_numbers,
        "total_spam_detections": total_spam
    })

# =============================
# ▶ START SERVER
# =============================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
