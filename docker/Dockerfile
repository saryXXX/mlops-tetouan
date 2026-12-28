# À construire depuis la racine : docker build -f docker/Dockerfile -t tetouan-api:1.0 .
FROM python:3.11-slim

WORKDIR /app

# D'abord les bibliothèques : cette couche reste en cache tant que
# requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Ensuite le code et le modèle, qui changent plus souvent
COPY api/ .

# Ne pas faire tourner l'API en administrateur
RUN useradd --create-home api
USER api

EXPOSE 8000

# Docker interroge /health pour savoir si l'API répond vraiment
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]

# 0.0.0.0 : joignable depuis l'extérieur du conteneur
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
