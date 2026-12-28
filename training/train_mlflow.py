"""Entraîne les essais et enregistre chacun comme un run MLflow.

À lancer depuis la racine du projet : python training/train_mlflow.py
"""
import mlflow
import mlflow.sklearn
import numpy as np
from sklearn.base import clone
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import (mean_absolute_error, mean_absolute_percentage_error,
                             r2_score, root_mean_squared_error)
from sklearn.model_selection import GroupKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from preparation import (CALENDRIER, CIBLE, JOUR_ANNEE, METEO, RAYONNEMENT, charger,
                         decouper, semaines)

EXPERIENCE = "tetouan-consommation"


def metriques(vrai, pred):
    return {"mae": mean_absolute_error(vrai, pred),
            "rmse": root_mean_squared_error(vrai, pred),
            "mape": mean_absolute_percentage_error(vrai, pred),
            "r2": r2_score(vrai, pred)}


def valider(model, colonnes, df):
    """Validation croisée : 5 fois, on cache des semaines entières au modèle."""
    plis = GroupKFold(n_splits=5, shuffle=True, random_state=42)
    notes = []
    for i, j in plis.split(df, groups=semaines(df)):
        m = clone(model).fit(df.iloc[i][colonnes], df.iloc[i][CIBLE])
        notes.append(metriques(df.iloc[j][CIBLE], m.predict(df.iloc[j][colonnes])))
    moyennes = {cle: float(np.mean([n[cle] for n in notes])) for cle in notes[0]}
    moyennes["mae_ecart_type"] = float(np.std([n["mae"] for n in notes]))
    return moyennes


def enregistrer(nom, model, colonnes, resultats, role, decoupage):
    """Un essai = un run : paramètres, métriques et, pour un candidat, le modèle."""
    with mlflow.start_run(run_name=nom):
        # role : seuls les « candidat » peuvent devenir champion
        mlflow.set_tags({"role": role, "decoupage": decoupage})
        final = model.steps[-1][1] if hasattr(model, "steps") else model
        mlflow.log_param("algorithme", type(final).__name__)
        mlflow.log_param("features", ",".join(colonnes))
        for cle in ("n_estimators", "min_samples_leaf", "max_iter", "learning_rate", "alpha"):
            if cle in final.get_params():
                mlflow.log_param(cle, final.get_params()[cle])
        mlflow.log_metrics(resultats)
        if role == "candidat":
            mlflow.sklearn.log_model(
                model, name="model", serialization_format="cloudpickle",
                pip_requirements=["scikit-learn==1.9.1", "pandas==3.0.5"])
    print(f"{nom:26s} MAE {resultats['mae']:7.0f} | RMSE {resultats['rmse']:7.0f} | "
          f"MAPE {resultats['mape']:.1%} | R2 {resultats['r2']:.3f}")


def essai(nom, model, colonnes, train):
    """Note le modèle par validation croisée, puis l'entraîne sur tout le train."""
    resultats = valider(model, colonnes, train)
    model.fit(train[colonnes], train[CIBLE])
    enregistrer(nom, model, colonnes, resultats, "candidat", "semaines entières")


def controle(nom, model, colonnes, train, evaluation, decoupage):
    """Même modèle, autre découpage : montre l'effet du découpage sur la note."""
    model.fit(train[colonnes], train[CIBLE])
    resultats = metriques(evaluation[CIBLE], model.predict(evaluation[colonnes]))
    enregistrer(nom, model, colonnes, resultats, "controle", decoupage)


def foret():
    return RandomForestRegressor(n_estimators=100, min_samples_leaf=2,
                                 random_state=42, n_jobs=4)


def boosting():
    return HistGradientBoostingRegressor(random_state=42)


def lineaire():
    # heure, mois et jour sont des catégories pour un modèle linéaire
    codage = make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore"), CALENDRIER), remainder="passthrough")
    return make_pipeline(codage, Ridge(alpha=1.0))


def main():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment(EXPERIENCE)
    df = charger()
    train, _ = decouper(df)  # le test n'est pas utilisé ici

    print("--- Candidats (validation croisée par semaines) ---")
    essai("1-reference-moyenne", DummyRegressor(), CALENDRIER, train)
    essai("2-lineaire-meteo", lineaire(), CALENDRIER + METEO, train)
    essai("3-foret-meteo-rayonnement", foret(), CALENDRIER + METEO + RAYONNEMENT, train)
    essai("4-foret-meteo", foret(), CALENDRIER + METEO, train)
    essai("5-boosting-meteo", boosting(), CALENDRIER + METEO, train)
    essai("6-boosting-calendrier", boosting(), CALENDRIER, train)
    essai("7-boosting-jour-annee", boosting(), CALENDRIER + JOUR_ANNEE, train)
    essai("8-boosting-jour-meteo", boosting(), CALENDRIER + JOUR_ANNEE + METEO, train)

    print("--- Contrôles du découpage (jamais champion) ---")
    colonnes = CALENDRIER + JOUR_ANNEE
    a, b = train_test_split(df, test_size=0.2, random_state=42)
    controle("controle-hasard", boosting(), colonnes, a, b, "hasard")
    coupe = int(len(df) * 0.8)
    controle("controle-futur", boosting(), colonnes, df[:coupe], df[coupe:],
             "20 % les plus récents")


if __name__ == "__main__":
    main()
