"""Recharge le champion par son alias et prédit une heure donnée."""
import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/tetouan-model@champion")
print("Variables attendues :", list(model.feature_names_in_))

quand = pd.Timestamp("2017-07-20 20:00")
ligne = pd.DataFrame([{"heure": quand.hour, "mois": quand.month,
                       "jour_semaine": quand.dayofweek, "jour_annee": quand.dayofyear, "temperature": 27.0,
                       "humidite": 60.0, "vent": 2.0, "rayonnement": 0.0}])
prediction = model.predict(ligne[list(model.feature_names_in_)])[0]
print(f"Consommation prévue le {quand:%d/%m/%Y à %Hh} : {prediction:,.0f}")
