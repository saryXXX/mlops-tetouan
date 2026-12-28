import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "training"))
from preparation import CIBLE, charger, decouper, semaines  # noqa: E402

df = charger()


def test_une_ligne_par_heure_sans_trou():
    assert len(df) == 52416 // 6
    assert df["date"].is_unique
    assert df.isna().sum().sum() == 0


def test_cible_est_la_somme_des_zones():
    # moyenne des 6 premières lignes du CSV brut, 3 zones additionnées
    import pandas as pd
    from preparation import CSV
    brut = pd.read_csv(CSV, nrows=6)
    zones = [c for c in brut.columns if c.startswith("Zone")]
    assert abs(df[CIBLE].iloc[0] - brut[zones].sum(axis=1).mean()) < 1e-6


def test_aucune_semaine_partagee_entre_train_et_test():
    train, test = decouper(df)
    s = semaines(df)
    assert not set(s[train.index]) & set(s[test.index])
    assert len(train) + len(test) == len(df)
    assert 0.15 < len(test) / len(df) < 0.25
