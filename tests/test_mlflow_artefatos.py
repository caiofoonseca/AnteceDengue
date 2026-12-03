import json

import pytest

from src import config, mlflow_artefatos as ma


@pytest.fixture
def final(tmp_path):
    caminho = tmp_path / "teste_final.json"
    matriz = [[8, 1, 1], [2, 5, 3], [0, 1, 9]]
    caminho.write_text(json.dumps({"modelo": "RandomForest", "periodo_teste": {"inicio": "2025-02-09", "fim": "2025-08-10"},
                                   "modelo_teste": {"confusion_matrix": matriz}}), encoding="utf-8")
    return caminho


def test_classification_report_sai_so_da_matriz_salva(final):
    texto = ma.classification_report_text(final)
    assert "o teste não foi reavaliado" in texto
    linha_baixo = next(l for l in texto.splitlines() if l.strip().startswith("baixo"))
    precisao, recall, f1, suporte = linha_baixo.split()[1:]
    assert float(precisao) == pytest.approx(8 / 10, abs=1e-3) and float(recall) == pytest.approx(0.8, abs=1e-3)
    assert int(suporte) == 10
    assert "macro avg" in texto and "weighted avg" in texto and "30" in texto


def test_so_anexa_o_que_ainda_nao_esta_no_run(final):
    anexados = []
    novos = ma.attach_final_files(lambda p: anexados.append(p.name), already={"model_meta.json", "cm_final_teste.png"},
                                  final_path=final)
    assert ma.CLASSIFICATION_REPORT_NAME in novos and "model_meta.json" not in novos and "cm_final_teste.png" not in novos
    assert set(novos) == set(anexados)
    repetido = ma.attach_final_files(lambda p: None, already={a.name for a in ma.FINAL_FILES} | {ma.CLASSIFICATION_REPORT_NAME},
                                     final_path=final)
    assert repetido == []


def test_arquivos_a_anexar_existem_no_repositorio():
    for arquivo in ma.FINAL_FILES + ma.SUMMARY_FILES:
        assert arquivo.exists(), arquivo
    assert "classification" in ma.CLASSIFICATION_REPORT_NAME and config.FINAL_TEST_PATH.exists()
