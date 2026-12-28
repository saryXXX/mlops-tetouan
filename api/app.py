"""API de prédiction de la consommation électrique de Tétouan."""
import datetime as dt
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

ANNEE_APPRISE = 2017  # la seule année présente dans les données

app = FastAPI(title="API Consommation Tétouan", version="1.0")

# Chargé une seule fois, au démarrage : chaque requête le réutilise
model = joblib.load(Path(__file__).resolve().parent / "model" / "tetouan_model.joblib")


class Demande(BaseModel):
    """Ce que l'API accepte. Tout le reste est refusé avec un code 422."""
    model_config = ConfigDict(extra="forbid", json_schema_extra={
        "example": {"date": "2017-07-20", "heure": 20}})

    date: dt.date = Field(description="Jour à prédire, au format AAAA-MM-JJ")
    heure: int = Field(ge=0, le=23, description="Heure de la journée, de 0 à 23")


class Reponse(BaseModel):
    date: dt.date
    heure: int
    consommation_prevue: float
    avertissement: str | None = None


def variables(date, heure):
    """Calcule les mêmes variables que training/preparation.py."""
    return pd.DataFrame([{
        "heure": heure,
        "mois": date.month,
        "jour_semaine": date.weekday(),  # 0 = lundi, comme pandas
        "jour_annee": date.timetuple().tm_yday,
    }])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(demande: Demande) -> Reponse:
    ligne = variables(demande.date, demande.heure)[list(model.feature_names_in_)]
    avertissement = None
    if demande.date.year != ANNEE_APPRISE:
        avertissement = (f"Le modèle n'a appris que l'année {ANNEE_APPRISE} : "
                         "sa précision sur une autre année n'est pas connue.")
    return Reponse(date=demande.date, heure=demande.heure,
                   consommation_prevue=round(float(model.predict(ligne)[0]), 1),
                   avertissement=avertissement)
