"""Entraîne le modèle champion dans la CI, sans MLflow.

Le serveur de CI ne récupère que ce qui est dans Git : ni mlflow.db, ni le
modèle exporté. Il réentraîne donc le champion (essai 7), avec les mêmes
données et les mêmes réglages.
"""
import sys
from pathlib import Path

import joblib
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "training"))
from preparation import CALENDRIER, CIBLE, JOUR_ANNEE, charger, decouper  # noqa: E402

SORTIE = RACINE / "api" / "model" / "tetouan_model.joblib"
MAE_MAX = 3000  # le champion fait environ 2 300 : au-delà, quelque chose a cassé

train, test = decouper(charger())
colonnes = CALENDRIER + JOUR_ANNEE
model = HistGradientBoostingRegressor(random_state=42).fit(train[colonnes], train[CIBLE])

mae = mean_absolute_error(test[CIBLE], model.predict(test[colonnes]))
print(f"MAE sur le test : {mae:.0f} (maximum accepté : {MAE_MAX})")
if mae > MAE_MAX:
    sys.exit("Modèle trop mauvais : le pipeline s'arrête ici.")

SORTIE.parent.mkdir(exist_ok=True)
joblib.dump(model, SORTIE)
print("Modèle écrit dans", SORTIE.relative_to(RACINE).as_posix())
