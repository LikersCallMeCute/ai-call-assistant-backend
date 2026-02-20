import datetime
import os

BLACKLIST_FILE = "blocked_numbers.txt"
SPAM_COUNT_FILE = "spam_counts.txt"

spam_keywords = {
    "loan": 3,
    "credit card": 3,
    "offer": 2,
    "free": 2,
    "win": 2,
    "prize": 2,
    "insurance": 2
}

delivery_keywords = {
    "delivery": 3,
    "parcel": 3,
    "courier": 2,
    "amazon": 2,
    "flipkart": 2,
    "order": 2
}

business_keywords = {
    "meeting": 3,
    "project": 2,
    "client": 2,
    "office": 2,
    "interview": 3,
    "company": 2
}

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

def classify_call(text):
    text = text.lower()

    spam_score = calculate_score(text, spam_keywords)
    delivery_score = calculate_score(text, delivery_keywords)
    business_score = calculate_score(text, business_keywords)

    scores = {
        "Spam": spam_score,
        "Delivery": delivery_score,
        "Business": business_score
    }

    if all(score == 0 for score in scores.values()):
        return "Personal", 40, "Low", "Allow"

    category = max(scores, key=scores.get)
    confidence = min(95, scores[category] * 20)

    if category == "Spam":
        risk = "High"
        recommendation = "Block Number"
    elif category == "Delivery":
        risk = "Low"
        recommendation = "Allow"
    else:
        risk = "Medium"
        recommendation = "Allow"

    return category, confidence, risk, recommendation

def analyze_call():
    number = input("Caller Number: ")
    blacklist = load_blacklist()

    if number in blacklist:
        print("\n⚠ This number is BLACKLISTED. Auto-blocked.\n")
        return

    message = input("Caller Message: ")
    category, confidence, risk, recommendation = classify_call(message)

    print("\n===== CALL ANALYSIS REPORT =====")
    print(f"Number        : {number}")
    print(f"Category      : {category}")
    print(f"Confidence    : {confidence}%")
    print(f"Risk Level    : {risk}")
    print(f"Recommendation: {recommendation}")
    print("================================\n")

    spam_counts = load_spam_counts()

    if category == "Spam":
        spam_counts[number] = spam_counts.get(number, 0) + 1
        save_spam_counts(spam_counts)

        if spam_counts[number] >= 3:
            add_to_blacklist(number)
            print("🚫 Number added to BLACKLIST after 3 spam detections!\n")

def view_spam_counts():
    counts = load_spam_counts()
    if not counts:
        print("\nNo spam records found.\n")
        return

    print("\n===== SPAM COUNT REPORT =====")
    for number, count in counts.items():
        print(f"{number} -> {count} spam detections")
    print("=============================\n")

def view_blacklist():
    blacklist = load_blacklist()
    if not blacklist:
        print("\nBlacklist is empty.\n")
        return

    print("\n===== BLACKLISTED NUMBERS =====")
    for number in blacklist:
        print(number)
    print("===============================\n")

def show_statistics():
    counts = load_spam_counts()
    blacklist = load_blacklist()

    total_spam = sum(counts.values())
    total_numbers = len(counts)
    total_blocked = len(blacklist)

    if total_numbers == 0:
        print("\nNo statistics available yet.\n")
        return

    top_spammer = max(counts, key=counts.get)

    print("\n===== SYSTEM STATISTICS =====")
    print(f"Total Numbers Flagged : {total_numbers}")
    print(f"Total Spam Detections : {total_spam}")
    print(f"Total Blocked Numbers : {total_blocked}")
    print(f"Top Spammer Number    : {top_spammer}")
    print("=============================\n")

while True:
    print("=== AI CALL ASSISTANT MENU ===")
    print("1. Analyze Call")
    print("2. View Spam Counts")
    print("3. View Blacklisted Numbers")
    print("4. View Statistics")
    print("5. Exit")

    choice = input("Select option: ")

    if choice == "1":
        analyze_call()
    elif choice == "2":
        view_spam_counts()
    elif choice == "3":
        view_blacklist()
    elif choice == "4":
        show_statistics()
    elif choice == "5":
        print("Exiting... Stay Secure 🔐")
        break
    else:
        print("Invalid option.\n")
