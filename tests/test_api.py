import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "api"), str(RACINE / "training")]
from app import app, variables  # noqa: E402
from preparation import CALENDRIER, CIBLE, JOUR_ANNEE, charger  # noqa: E402

client = TestClient(app)
DEMANDE = {"date": "2017-07-20", "heure": 20}


def predire(**changements):
    return client.post("/predict", json={**DEMANDE, **changements})


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_prediction_proche_de_la_realite():
    df = charger()
    vrai = df[(df["date"] == "2017-07-20 20:00")][CIBLE].iloc[0]
    reponse = predire()
    assert reponse.status_code == 200
    assert reponse.json()["consommation_prevue"] == pytest.approx(vrai, rel=0.15)
    assert reponse.json()["avertissement"] is None


def test_le_soir_consomme_plus_que_la_nuit():
    soir, nuit = predire(heure=20).json(), predire(heure=5).json()
    assert soir["consommation_prevue"] > nuit["consommation_prevue"]


@pytest.mark.parametrize("changements", [
    {"heure": 24}, {"heure": -1}, {"heure": "abc"},
    {"date": "2017-02-30"}, {"date": "hier"}, {"temperature": 25}])
def test_donnee_invalide_refusee(changements):
    assert predire(**changements).status_code == 422


def test_champ_manquant_refuse():
    assert client.post("/predict", json={"heure": 20}).status_code == 422


def test_autre_annee_avertit():
    reponse = predire(date="2026-07-20")
    assert reponse.status_code == 200
    assert "2017" in reponse.json()["avertissement"]


def test_memes_variables_qu_a_l_entrainement():
    """L'API et l'entraînement doivent calculer les variables pareil."""
    colonnes = CALENDRIER + JOUR_ANNEE
    for _, ligne in charger().iloc[::500].iterrows():
        api = variables(ligne["date"].date(), ligne["date"].hour).iloc[0]
        assert [api[c] for c in colonnes] == [ligne[c] for c in colonnes]
