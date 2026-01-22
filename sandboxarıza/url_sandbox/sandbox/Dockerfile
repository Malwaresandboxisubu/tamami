FROM python:3.11-slim

# Güvenlik: root olmayan kullanıcı
RUN useradd -m sandboxuser

WORKDIR /home/sandboxuser
USER sandboxuser

# Gerekli bağımlılık
RUN pip install --no-cache-dir requests

# Sandbox script
COPY fetch_url.py .

ENTRYPOINT ["python", "fetch_url.py"]
