def ai_risk_analyze(static_data: dict, sandbox_data: dict | None) -> dict:
    """
    Basit AI mantığı (kural + ağırlık).
    Gerçek LLM'e geçiş için altyapı hazır.
    """

    score = 0
    reasons = []

    # 🔹 Statik analiz
    script_count = static_data.get("script_count", 0)
    suspicious = static_data.get("suspicious_keywords", [])

    if script_count > 20:
        score += 2
        reasons.append("Çok yüksek script sayısı")

    if suspicious:
        score += len(suspicious)
        reasons.append(f"Şüpheli kelimeler: {', '.join(suspicious)}")

    # 🔹 Sandbox verisi varsa
    if sandbox_data:
        if sandbox_data.get("redirect_count", 0) > 0:
            score += 1
            reasons.append("Redirect tespit edildi")

        ct = sandbox_data.get("content_type", "")
        if ct and "html" not in ct:
            score += 1
            reasons.append("HTML dışı içerik")

    # 🔹 Son karar
    if score >= 6:
        level = "HIGH"
    elif score >= 3:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "ai_risk_level": level,
        "ai_score": min(score, 10),
        "ai_reasons": reasons
    }
