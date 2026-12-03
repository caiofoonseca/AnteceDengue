import json

import numpy as np
import pandas as pd
import pytest

from src import config, ilustracao_kfold as ik
from src.features import build_features, feature_columns
from src.tracking import Tracker
from src.validation import temporal_split
from tests.conftest import make_clima, make_panel

BAIRROS = tuple(f"B{i:02d}" for i in range(8))


@pytest.fixture(scope="module")
def ambiente(tmp_path_factory):
    base = tmp_path_factory.mktemp("kfold")
    df = build_features(make_panel(n_weeks=160, bairros=BAIRROS), make_clima(160), city=True)
    split = temporal_split(df)
    escolha = {"name": "rf", "display": "RandomForest", "best_params": {"clf__n_estimators": 10},
               "features": feature_columns(True), "thresholds": list(split.thresholds), "cv_f1_media_f2_5": 0.6}
    (base / "escolha.json").write_text(json.dumps(escolha), encoding="utf-8")
    return base, df, split


def test_ilustracao_nunca_usa_o_teste_e_grava_resultado(ambiente):
    base, df, split = ambiente
    saida = base / "out.json"
    r = ik.run(Tracker("x", enabled=False), choice_path=base / "escolha.json", output=saida, figure=base / "f.png", df=df)
    assert r["dados"]["teste_usado"] is False
    assert pd.Timestamp(r["dados"]["fim"]) < split.test["week_start"].min()
    assert len(r["kfold_aleatorio"]["f1_por_fold"]) == config.CV_SPLITS
    assert len(r["cv_temporal_janela_expansiva"]["f1_por_fold"]) == config.CV_SPLITS
    assert np.isclose(r["otimismo_por_vazamento"], r["kfold_aleatorio"]["f1_media"]
                      - r["cv_temporal_janela_expansiva"]["f1_media_folds_2_a_5"])
    assert json.loads(saida.read_text(encoding="utf-8"))["aviso"].startswith("ILUSTRAÇÃO")
    assert (base / "f.png").exists()


def test_recusa_dados_que_alcancam_o_teste(ambiente, monkeypatch):
    base, df, split = ambiente
    monkeypatch.setattr(ik, "temporal_split", lambda d: type(split)(pd.concat([split.train, split.test]), split.val,
                                                                    split.test, split.gap_weeks, split.thresholds))
    with pytest.raises(RuntimeError, match="teste"):
        ik.run(Tracker("x", enabled=False), choice_path=base / "escolha.json", output=base / "o.json", figure=None, df=df)


def test_experimento_tem_o_nome_pedido():
    assert config.EXP_ILLUSTRATION == "06-ilustracao-kfold-aleatorio"


def test_figura_de_estabilidade_usa_so_resultados_salvos(tmp_path):
    from src import figura_estabilidade_cv as fe

    tabela = fe.best_candidates()
    assert list(tabela["modelo"]) == ["RandomForest", "LogisticRegression"]
    assert tabela[fe.FOLD_COLUMNS].notna().all().all()
    assert fe.draw(tabela, tmp_path / "f.png").exists()
