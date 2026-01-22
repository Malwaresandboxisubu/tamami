import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


def crawl(start_url: str, max_depth: int = 1) -> set[str]:
    """
    Verilen URL'den başlayarak belirtilen derinlikte linkleri toplar.
    SADECE link toplar, analiz yapmaz.
    """
    visited = set()
    _crawl_recursive(start_url, max_depth, visited)
    return visited


def _crawl_recursive(url: str, depth: int, visited: set[str]):
    if depth < 0:
        return
    if url in visited:
        return

    visited.add(url)

    try:
        response = requests.get(url, timeout=5)
        if not response.headers.get("content-type", "").startswith("text/html"):
            return

        soup = BeautifulSoup(response.text, "html.parser")

        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            full_url = urljoin(url, href)

            # Sadece http/https linkleri al
            parsed = urlparse(full_url)
            if parsed.scheme in ("http", "https"):
                _crawl_recursive(full_url, depth - 1, visited)

    except Exception:
        # Crawl sırasında hata olursa sessizce geç
        return
