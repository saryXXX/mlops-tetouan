"""Préparation des données : lecture, moyenne horaire, variables, découpage."""
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parent.parent / "data" / "tetouan_power.csv"

CIBLE = "consommation"
CALENDRIER = ["heure", "mois", "jour_semaine"]
JOUR_ANNEE = ["jour_annee"]
METEO = ["temperature", "humidite", "vent"]
RAYONNEMENT = ["rayonnement"]


def charger(chemin=CSV):
    """Lit le CSV brut (10 minutes) et renvoie une ligne par heure."""
    brut = pd.read_csv(chemin)
    brut["date"] = pd.to_datetime(brut["DateTime"], format="%m/%d/%Y %H:%M")
    zones = [c for c in brut.columns if c.startswith("Zone")]
    # La cible : la consommation totale de la ville (les 3 zones)
    brut[CIBLE] = brut[zones].sum(axis=1)
    brut = brut.rename(columns={
        "Temperature": "temperature", "Humidity": "humidite",
        "Wind Speed": "vent", "general diffuse flows": "rayonnement"})

    colonnes = METEO + RAYONNEMENT + [CIBLE]
    df = brut.set_index("date")[colonnes].resample("1h").mean().reset_index()
    df["heure"] = df["date"].dt.hour
    df["mois"] = df["date"].dt.month
    df["jour_semaine"] = df["date"].dt.dayofweek  # 0 = lundi, 6 = dimanche
    df["jour_annee"] = df["date"].dt.dayofyear
    return df


def semaines(df):
    """Numéro de la semaine (0, 1, 2...) : le groupe qu'on ne coupe jamais."""
    return (df["date"] - df["date"].min()).dt.days // 7


def decouper(df):
    """Met de côté une semaine entière sur cinq pour le test.

    Un tirage au hasard mettrait 14h dans le train et 15h du même jour dans le
    test : le modèle semblerait bien meilleur qu'il ne l'est.
    Le reste (train) sert à choisir le modèle, par validation croisée.
    """
    test = semaines(df) % 5 == 4
    return df[~test], df[test]
