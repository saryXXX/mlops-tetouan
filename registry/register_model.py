"""Choisit le meilleur candidat, le note sur le test et lui donne l'alias champion."""
import sys
from pathlib import Path

import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "training"))
from preparation import CIBLE, charger, decouper  # noqa: E402
from train_mlflow import EXPERIENCE, metriques  # noqa: E402

NOM = "tetouan-model"

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# 1. Le meilleur candidat : la plus petite MAE de validation croisée
runs = mlflow.search_runs(experiment_names=[EXPERIENCE],
                          filter_string="tags.role = 'candidat'",
                          order_by=["metrics.mae ASC"])
best = runs.iloc[0]
print("Meilleur run :", best["tags.mlflow.runName"], "| MAE validation :", round(best["metrics.mae"]))

# 2. L'enregistrer et poser l'alias
version = mlflow.register_model(f"runs:/{best['run_id']}/model", NOM).version
client = MlflowClient()
client.set_registered_model_alias(NOM, "champion", version)
print("Alias champion -> version", version)

# 3. Le test ne sert qu'ici, une fois le choix fait : c'est la note honnête
model = mlflow.sklearn.load_model(f"models:/{NOM}@champion")
_, test = decouper(charger())
notes = metriques(test[CIBLE], model.predict(test[list(model.feature_names_in_)]))
for nom, valeur in notes.items():
    client.log_metric(best["run_id"], f"test_{nom}", valeur)
print("Test :", {k: round(v, 3) for k, v in notes.items()})
