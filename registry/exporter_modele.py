"""Exporte le champion dans un simple fichier, pour l'API et l'image Docker."""
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn

SORTIE = Path(__file__).resolve().parent.parent / "api" / "model" / "tetouan_model.joblib"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/tetouan-model@champion")

# L'image n'aura besoin ni de MLflow ni de mlflow.db, seulement de ce fichier
SORTIE.parent.mkdir(exist_ok=True)
joblib.dump(model, SORTIE)
print("Champion exporté dans", SORTIE.relative_to(SORTIE.parents[2]).as_posix())
