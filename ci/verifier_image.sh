#!/bin/sh
# Lance l'image, attend que l'API réponde, puis vérifie /health et /predict.
# Usage : sh ci/verifier_image.sh nom-de-l-image
# Les requêtes partent de l'intérieur du conteneur : aucun port à ouvrir.
set -eu
CONTENEUR=$(docker run -d "$1")
trap 'docker rm -f "$CONTENEUR" > /dev/null' EXIT

if ! docker exec -i "$CONTENEUR" python - <<'PYTHON'
import json, time, urllib.request
API = "http://localhost:8000"
for essai in range(30):
    try:
        print("/health  ->", urllib.request.urlopen(API + "/health", timeout=2).read().decode())
        break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("L'API ne répond pas après 30 essais")
requete = urllib.request.Request(API + "/predict", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"date": "2017-07-20", "heure": 20}).encode())
reponse = json.load(urllib.request.urlopen(requete, timeout=5))
print("/predict ->", reponse)
assert 90_000 < reponse["consommation_prevue"] < 150_000, "prédiction incohérente"
PYTHON
then
  docker logs "$CONTENEUR"
  exit 1
fi
