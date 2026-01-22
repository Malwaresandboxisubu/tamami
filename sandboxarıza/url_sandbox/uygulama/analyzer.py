import requests
from bs4 import BeautifulSoup

SUSPICIOUS_KEYWORDS = [

    # 🔐 Kimlik / Hesap
    "login",
    "signin",
    "sign-in",
    "verify",
    "verification",
    "account",
    "user",
    "username",
    "password",
    "passcode",
    "credentials",
    "auth",
    "authentication",

    # 💳 Finans / Banka
    "bank",
    "payment",
    "billing",
    "invoice",
    "credit",
    "debit",
    "card",
    "ccv",
    "iban",
    "swift",
    "crypto",
    "wallet",

    # ⚠️ Aciliyet / Manipülasyon
    "urgent",
    "immediately",
    "action required",
    "suspended",
    "limited",
    "locked",
    "blocked",
    "unusual activity",
    "security alert",

    # 🕵️ Phishing / Scam
    "phish",
    "phishing",
    "scam",
    "fraud",
    "fake",
    "spoof",
    "impersonate",

    # 🦠 Malware / Teknik
    "malware",
    "virus",
    "trojan",
    "spyware",
    "payload",
    "exploit",
    "backdoor",
    "rat",
    "keylogger",

    # 🌐 Teknik ama şüpheli
    "redirect",
    "download",
    "attachment",
    "exe",
    "zip",
    "rar",
    "iso",
    "apk",
    "js",
    "base64",

    # 🧠 Sosyal mühendislik
    "confirm your identity",
    "verify your account",
    "reset your password",
    "click here",
    "continue",
    "update required"
]


def analyze_url(url: str) -> dict:
    """
    URL + içerik bazlı STATİK analiz
    """
    result = {
        "url": url,
        "reachable": False,
        "script_count": 0,
        "suspicious_keywords": [],
        "error": None
    }

    try:
        response = requests.get(url, timeout=5)
        result["reachable"] = True

        content_type = response.headers.get("content-type", "")
        if not content_type.startswith("text/html"):
            return result

        soup = BeautifulSoup(response.text, "html.parser")

        # Script sayısı
        result["script_count"] = len(soup.find_all("script"))

        # 🔥 URL + içerik birlikte analiz edilir
        page_text = soup.get_text().lower()
        url_text = url.lower()
        combined_text = page_text + " " + url_text

        for keyword in SUSPICIOUS_KEYWORDS:
            if keyword in combined_text:
                result["suspicious_keywords"].append(keyword)

    except Exception as e:
        result["error"] = str(e)

    return result


def calculate_risk_score(static_data: dict) -> dict:
    """
    Statik analiz sonucuna göre risk skoru hesaplar
    """
    score = 0
    reasons = []

    # 1️⃣ Şüpheli kelimeler (ana faktör)
    suspicious = static_data.get("suspicious_keywords", [])
    if suspicious:
        score += 2  # taban risk
        reasons.append("Şüpheli URL / içerik deseni")

        score += min(len(suspicious), 4)
        for word in suspicious:
            reasons.append(f"Şüpheli kelime: {word}")

    # 2️⃣ Script yoğunluğu
    script_count = static_data.get("script_count", 0)
    if script_count > 10:
        score += 2
        reasons.append("Yüksek script sayısı")
    elif script_count > 5:
        score += 1
        reasons.append("Orta seviye script sayısı")

    score = min(score, 10)

    return {
        "risk_score": score,
        "reasons": reasons
    }
