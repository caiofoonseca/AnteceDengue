"""Anexa ao MLflow artefatos que já existem em disco, SEM retreinar e SEM reavaliar o teste.

(python -m src.mlflow_artefatos)

- No run `modelo-final` do experimento 03: classification report do teste (montado só a partir da matriz de
  confusão já salva em reports/teste_final.json), gap treino x validação, estabilidade por fold, matriz de
  confusão, ROC, importância das features e models/model_meta.json. Só o que ainda não está no run é anexado.
- No experimento 02: um run novo `resumo-comparacao` (só artefatos, nenhuma métrica nova), criado uma vez.
Os runs antigos não são alterados além de ganharem os arquivos que faltavam.
"""
import argparse
import json
import tempfile
from pathlib import Path
from typing import Callable

from src import config

FIGURES = config.REPORTS_DIR / "figuras"
FINAL_RUN_NAME = "modelo-final"
SUMMARY_RUN_NAME = "resumo-comparacao"
CLASSIFICATION_REPORT_NAME = "classification_report_teste.txt"
FINAL_FILES = [FIGURES / "gap_overfitting.png", FIGURES / "cv_estabilidade_folds.png", FIGURES / "cm_final_teste.png",
               FIGURES / "roc_final_teste.png", FIGURES / "importancia_rf.png", config.MODEL_META_PATH]
SUMMARY_FILES = [FIGURES / "f1_macro_comparacao.png", FIGURES / "recall_alto_comparacao.png",
                 FIGURES / "gap_overfitting.png", config.REPORTS_DIR / "metricas_comparacao.csv"]


def classification_report_text(final_path: Path = config.FINAL_TEST_PATH) -> str:
    """Relatório por classe (precisão, recall, F1, suporte) calculado da matriz de confusão salva do teste."""
    resultado = json.loads(final_path.read_text(encoding="utf-8"))
    matriz = resultado["modelo_teste"]["confusion_matrix"]
    n = len(matriz)
    total = sum(sum(linha) for linha in matriz)
    linhas, f1s, suportes, precisoes, recalls = [], [], [], [], []
    for i, nome in enumerate(config.CLASSES[:n]):
        tp = matriz[i][i]
        suporte = sum(matriz[i])
        previstos = sum(matriz[k][i] for k in range(n))
        precisao = tp / previstos if previstos else 0.0
        recall = tp / suporte if suporte else 0.0
        f1 = 2 * precisao * recall / (precisao + recall) if precisao + recall else 0.0
        precisoes.append(precisao), recalls.append(recall), f1s.append(f1), suportes.append(suporte)
        linhas.append(f"{nome:>12} {precisao:10.3f} {recall:10.3f} {f1:10.3f} {suporte:10d}")
    acerto = sum(matriz[i][i] for i in range(n)) / total
    pesos = [s / total for s in suportes]
    medias = [
        f"{'acurácia':>12} {'':10} {'':10} {acerto:10.3f} {total:10d}",
        f"{'macro avg':>12} {sum(precisoes) / n:10.3f} {sum(recalls) / n:10.3f} {sum(f1s) / n:10.3f} {total:10d}",
        f"{'weighted avg':>12} {sum(p * w for p, w in zip(precisoes, pesos)):10.3f} "
        f"{sum(r * w for r, w in zip(recalls, pesos)):10.3f} {sum(f * w for f, w in zip(f1s, pesos)):10.3f} {total:10d}",
    ]
    cabecalho = [
        f"Classification report do teste final ({resultado['modelo']}), período "
        f"{resultado['periodo_teste']['inicio']} a {resultado['periodo_teste']['fim']}.",
        "Montado só a partir da matriz de confusão salva em reports/teste_final.json; o teste não foi reavaliado.",
        "", f"{'classe':>12} {'precisão':>10} {'recall':>10} {'f1':>10} {'suporte':>10}"]
    return "\n".join(cabecalho + linhas + [""] + medias) + "\n"


def attach_final_files(log_artifact: Callable[[Path], None], already: set[str] | None = None,
                       final_path: Path = config.FINAL_TEST_PATH) -> list[str]:
    """Anexa o report e os arquivos que ainda não estão no run (nomes em `already`); devolve o que foi anexado."""
    ja = already or set()
    anexados = []
    if CLASSIFICATION_REPORT_NAME not in ja:
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / CLASSIFICATION_REPORT_NAME
            caminho.write_text(classification_report_text(final_path), encoding="utf-8")
            log_artifact(caminho)
        anexados.append(CLASSIFICATION_REPORT_NAME)
    for arquivo in FINAL_FILES:
        if arquivo.name not in ja and arquivo.exists():
            log_artifact(arquivo)
            anexados.append(arquivo.name)
    return anexados


def attach_to_existing_runs() -> dict:
    """Aplica ao MLflow configurado (MLFLOW_TRACKING_URI): runs existentes ganham só o que falta."""
    import mlflow
    from mlflow.tracking import MlflowClient

    mlflow.set_tracking_uri(config.MLFLOW_TRACKING_URI)
    cliente = MlflowClient()
    saida = {"modelo_final": None, "resumo_comparacao": None}

    exp03 = cliente.get_experiment_by_name(config.EXP_TUNING)
    if exp03 is not None:
        runs = [r for r in cliente.search_runs([exp03.experiment_id])
                if r.data.tags.get("mlflow.runName") == FINAL_RUN_NAME]
        if runs:
            run = max(runs, key=lambda r: r.info.start_time)
            existentes = {a.path for a in cliente.list_artifacts(run.info.run_id)}
            saida["modelo_final"] = attach_final_files(lambda p: cliente.log_artifact(run.info.run_id, str(p)), existentes)

    exp02 = cliente.get_experiment_by_name(config.EXP_COMPARE)
    if exp02 is not None:
        ja_existe = [r for r in cliente.search_runs([exp02.experiment_id])
                     if r.data.tags.get("mlflow.runName") == SUMMARY_RUN_NAME]
        if not ja_existe:
            run = cliente.create_run(exp02.experiment_id, tags={"mlflow.runName": SUMMARY_RUN_NAME,
                                                                 "finalidade": "resumo (somente artefatos)"})
            for arquivo in SUMMARY_FILES:
                if arquivo.exists():
                    cliente.log_artifact(run.info.run_id, str(arquivo))
            cliente.set_terminated(run.info.run_id, "FINISHED")
            saida["resumo_comparacao"] = [a.path for a in cliente.list_artifacts(run.info.run_id)]
    return saida


def listing() -> dict:
    """Listagem dos artefatos dos runs `modelo-final` (03) e `resumo-comparacao` (02), via MlflowClient."""
    import mlflow
    from mlflow.tracking import MlflowClient

    mlflow.set_tracking_uri(config.MLFLOW_TRACKING_URI)
    cliente = MlflowClient()
    resultado = {}
    for experimento, nome in ((config.EXP_TUNING, FINAL_RUN_NAME), (config.EXP_COMPARE, SUMMARY_RUN_NAME)):
        exp = cliente.get_experiment_by_name(experimento)
        if exp is None:
            continue
        for run in cliente.search_runs([exp.experiment_id]):
            if run.data.tags.get("mlflow.runName") == nome:
                resultado[f"{experimento}/{nome}"] = sorted(a.path for a in cliente.list_artifacts(run.info.run_id))
    return resultado


def main(argv=None) -> dict:
    argparse.ArgumentParser(description="Anexa artefatos existentes ao MLflow (sem retreinar)").parse_args(argv)
    anexados = attach_to_existing_runs()
    print(json.dumps(anexados, indent=2, ensure_ascii=False))
    for chave, arquivos in listing().items():
        print(chave)
        for arquivo in arquivos:
            print("  -", arquivo)
    return anexados


if __name__ == "__main__":
    main()
