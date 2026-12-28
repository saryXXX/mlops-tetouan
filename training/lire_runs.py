"""Affiche les runs MLflow, du meilleur au moins bon (MAE)."""
import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
runs = mlflow.search_runs(experiment_names=["tetouan-consommation"],
                          order_by=["metrics.mae ASC"])
colonnes = ["tags.mlflow.runName", "tags.role", "metrics.mae", "metrics.rmse",
            "metrics.mape", "metrics.r2", "params.features"]
print(runs[colonnes].round(3).to_string(index=False))
