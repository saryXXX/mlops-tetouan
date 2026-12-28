# Consommation électrique de Tétouan : projet MLOps

Prédire la consommation électrique totale de la ville de Tétouan (Maroc) pour une heure donnée, à partir de la date.

## La chaîne

```
data/ -> training/ (essais MLflow) -> registry/ (champion) -> api/ -> docker/ -> CI (GitHub Actions, Jenkins)
[  partie 1 et 2 : fait                                ]    [  à venir                                    ]
```

## Installation (Python 3.11)

```powershell
py -3.11 -m venv venv      # ou : uv venv --python 3.11 --seed venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-train.txt
```

## Utilisation, depuis la racine du projet

```powershell
python training/train_mlflow.py      # 8 essais et 2 contrôles
python training/lire_runs.py         # comparer les essais
python registry/register_model.py    # champion et note sur le test
python registry/load_champion.py     # une prédiction
pytest tests -v
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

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
