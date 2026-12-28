# Consommation électrique de Tétouan : projet MLOps

Prédire la consommation électrique totale de la ville de Tétouan (Maroc) pour une heure donnée, à partir de la date.

## La chaîne

```
data/ -> training/ (essais MLflow) -> registry/ (champion) -> api/ -> docker/ -> CI (GitHub Actions, Jenkins)
[  parties 1 à 3 : fait                                                 ]    [  à venir                   ]
```

## Installation (Python 3.11)

```powershell
py -3.11 -m venv venv      # ou : uv venv --python 3.11 --seed venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-train.txt -r requirements-dev.txt
```

## Utilisation, depuis la racine du projet

```powershell
python training/train_mlflow.py      # 8 essais et 2 contrôles
python training/lire_runs.py         # comparer les essais
python registry/register_model.py    # champion et note sur le test
python registry/load_champion.py     # une prédiction
python registry/exporter_modele.py   # écrit api/model/, nécessaire à l'API et aux tests
pytest tests -v
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

## L'API

```powershell
uvicorn app:app --app-dir api --port 8000
```

Ou dans un conteneur :

```powershell
docker compose -f docker/docker-compose.yml up -d --build
docker compose -f docker/docker-compose.yml down
```

Si le port 8000 est pris : `$env:API_PORT = "8010"` avant `docker compose`.

| Route | Rôle |
|---|---|
| `GET /health` | L'API répond-elle ? |
| `POST /predict` | Reçoit `{"date": "2017-07-20", "heure": 20}`, renvoie la consommation prévue |
| `GET /docs` | Page de test Swagger |

Une heure hors de 0-23, une date impossible ou un champ inconnu est refusé (422). Pour une autre année que 2017, la réponse contient un avertissement : le modèle n'a appris que 2017.

## Résultats

| Essai | MAE | R2 |
|---|---|---|
| Moyenne (référence) | 13 774 | -0,01 |
| Linéaire avec météo | 4 258 | 0,88 |
| Forêt aléatoire avec météo | 2 781 | 0,94 |
| **Boosting avec jour de l'année (champion)** | **2 158** | **0,96** |

Validation croisée sur des semaines entières. Sur le test, jamais utilisé pour choisir : **MAE 2 296, erreur moyenne 3,2 %, R2 0,96**.

Le raisonnement (découpage, météo, limites) est dans [docs/REFLEXION.md](docs/REFLEXION.md).

## Données

[Power Consumption of Tetouan City](https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city), UCI, 2017 : 52 416 mesures, une toutes les 10 minutes.

Source : A. Salam et A. El Hibaoui, IRSEC 2018, licence CC BY 4.0. L'unité n'est pas précisée sur la page UCI, nous ne l'affirmons donc pas.
