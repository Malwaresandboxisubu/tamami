import sys
import json
import requests
import urllib.parse
import os
import hashlib

ALLOW_FETCH = os.getenv("ALLOW_FETCH", "false").lower() == "true"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "URL parametresi eksik"}))
        sys.exit(1)

    url = sys.argv[1]
    parsed = urllib.parse.urlparse(url)

    result = {
        "url": url,
        "scheme": parsed.scheme,
        "host": parsed.hostname,
        "path": parsed.path,
        "http_status": None,
        "content_type": None,
        "redirect_count": None,
        "content_snippet": None,
        "content_hash": None,
        "hash_source": None,   # 👈 nereden üretildi
        "error": None
    }

    if parsed.scheme not in ("http", "https"):
        result["error"] = "Sadece http/https desteklenir"
        print(json.dumps(result, ensure_ascii=False))
        return

    if not ALLOW_FETCH:
        result["error"] = "Ağ erişimi kapalı (ALLOW_FETCH=false)"
        print(json.dumps(result, ensure_ascii=False))
        return

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            stream=True
        )

        result["http_status"] = response.status_code
        result["redirect_count"] = len(response.history)
        result["content_type"] = response.headers.get("content-type", "")

        body_bytes = b""
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                body_bytes += chunk
            if len(body_bytes) >= 4096:
                break

        if body_bytes:
            # ✅ 1️⃣ BODY HASH
            result["content_hash"] = sha256(body_bytes)
            result["hash_source"] = "body"
            result["content_snippet"] = body_bytes.decode(errors="ignore")[:500]

        else:
            # ✅ 2️⃣ FALLBACK HASH (URL + HEADER)
            fallback_data = (
                url +
                str(result["http_status"]) +
                str(result["redirect_count"]) +
                str(result["content_type"])
            ).encode()

            result["content_hash"] = sha256(fallback_data)
            result["hash_source"] = "metadata"

    except Exception as e:
        result["error"] = str(e)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
