"""Experimento de ILUSTRAÇÃO: k-fold aleatório x validação temporal (python -m src.ilustracao_kfold).

Mostra, com o RandomForest final, quanto o StratifiedKFold embaralhado (que mistura semanas futuras no treino)
infla o F1-macro em relação à CV de janela expansiva. É só ilustração para o relatório: NÃO é usado para
selecionar modelo, não muda nenhum resultado já reportado e NUNCA toca o conjunto de teste (só treino + validação).
Registrado no MLflow como 06-ilustracao-kfold-aleatorio.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold

from src import config
from src.features import build_features, load_inputs
from src.labels import apply_thresholds
from src.models import build_model
from src.tracking import Tracker
from src.validation import expanding_window_splits, temporal_split

OUTPUT_JSON = config.REPORTS_DIR / "ilustracao_kfold.json"
OUTPUT_FIGURE = config.REPORTS_DIR / "figuras" / "ilustracao_kfold_vs_temporal.png"
EXPERIMENT = config.EXP_ILLUSTRATION
AVISO = ("ILUSTRAÇÃO do vazamento de informação do k-fold aleatório em série temporal. Não é usada para selecionar "
         "modelo e não usa o conjunto de teste.")


def f1_macro(y_true, y_pred) -> float:
    return float(f1_score(y_true, y_pred, labels=[0, 1, 2], average="macro", zero_division=0))


def random_kfold_scores(trainval: pd.DataFrame, features: list[str], y: np.ndarray, params: dict, name: str,
                        n_splits: int = config.CV_SPLITS) -> list[float]:
    """F1-macro por fold de um StratifiedKFold embaralhado (SEED fixa) sobre treino + validação."""
    scores = []
    splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=config.SEED)
    for tr, va in splitter.split(trainval[features], y):
        modelo = build_model(name, params).fit(trainval.iloc[tr][features], y[tr])
        scores.append(f1_macro(y[va], modelo.predict(trainval.iloc[va][features])))
    return scores


def temporal_cv_scores(trainval: pd.DataFrame, features: list[str], thresholds, params: dict, name: str,
                       n_splits: int = config.CV_SPLITS) -> list[float]:
    """F1-macro por fold da CV de janela expansiva, com os mesmos dados e os mesmos limiares fixos."""
    scores = []
    for fold in expanding_window_splits(trainval, n_splits=n_splits, thresholds=thresholds):
        modelo = build_model(name, params).fit(trainval.iloc[fold.train_idx][features], fold.y_train)
        scores.append(f1_macro(fold.y_valid, modelo.predict(trainval.iloc[fold.valid_idx][features])))
    return scores


def run(tracker: Tracker, choice_path: Path = config.CHOICE_PATH, output: Path = OUTPUT_JSON,
        figure: Path | None = OUTPUT_FIGURE, df: pd.DataFrame | None = None) -> dict:
    choice = json.loads(choice_path.read_text(encoding="utf-8"))
    features = choice["features"]
    if df is None:
        panel, clima = load_inputs()
        df = build_features(panel, clima, city=any(f.startswith("cidade_") for f in features))
    split = temporal_split(df)
    thresholds = tuple(choice["thresholds"])
    trainval = pd.concat([split.train, split.val], ignore_index=True)
    if trainval["week_start"].max() >= split.test["week_start"].min():
        raise RuntimeError("treino + validação não podem alcançar o teste")
    y = np.asarray(apply_thresholds(trainval["target_casos"], thresholds))
    params, name = choice["best_params"], choice["name"]

    aleatorio = random_kfold_scores(trainval, features, y, params, name)
    temporal = temporal_cv_scores(trainval, features, thresholds, params, name)
    media_aleatorio, media_temporal = float(np.mean(aleatorio)), float(np.mean(temporal[1:]))
    resultado = {
        "aviso": AVISO,
        "modelo": choice["display"],
        "dados": {"inicio": str(trainval["week_start"].min().date()), "fim": str(trainval["week_start"].max().date()),
                  "linhas": int(len(trainval)), "teste_usado": False},
        "limiares": list(thresholds),
        "kfold_aleatorio": {"f1_por_fold": aleatorio, "f1_media": media_aleatorio},
        "cv_temporal_janela_expansiva": {"f1_por_fold": temporal, "f1_media_folds_2_a_5": media_temporal,
                                         "f1_media_folds_2_a_5_do_experimento_03": choice["cv_f1_media_f2_5"]},
        "otimismo_por_vazamento": media_aleatorio - media_temporal,
        "leitura": (f"O k-fold aleatório dá F1-macro {media_aleatorio:.3f} contra {media_temporal:.3f} da CV temporal "
                    f"(diferença {media_aleatorio - media_temporal:+.3f}). Aqui o otimismo é pequeno porque o RandomForest "
                    "final é bastante regularizado (min_samples_leaf alto); mesmo assim o k-fold aleatório coloca semanas "
                    "vizinhas do mesmo bairro no treino e na validação e esconde a variação entre períodos "
                    f"(desvio entre folds: {np.std(aleatorio):.3f} no aleatório contra {np.std(temporal[1:]):.3f} no temporal, "
                    "folds 2 a 5). Por isso a seleção usa só a CV temporal."),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8")
    if figure is not None:
        draw_figure(resultado, figure)
    with tracker.run("ilustracao-kfold-aleatorio", tags={"finalidade": "ilustracao", "usado_na_selecao": "nao",
                                                          "teste_usado": "nao"}):
        tracker.log_params({"modelo": choice["display"], "n_splits": config.CV_SPLITS, "seed": config.SEED,
                            "limiares": str(list(thresholds)), "aviso": AVISO})
        tracker.log_metrics({"f1_macro_kfold_aleatorio": media_aleatorio, "f1_macro_cv_temporal_f2_5": media_temporal,
                             "otimismo_por_vazamento": media_aleatorio - media_temporal})
        tracker.log_dict(resultado, "ilustracao_kfold.json")
        if figure is not None and figure.exists():
            tracker.log_artifact(figure)
    return resultado


def draw_figure(resultado: dict, caminho: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    k = resultado["kfold_aleatorio"]["f1_por_fold"]
    t = resultado["cv_temporal_janela_expansiva"]["f1_por_fold"]
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(k))
    ax.bar(x - 0.2, k, 0.4, label="k-fold aleatório (vaza o futuro)", color="#C2410C")
    ax.bar(x + 0.2, t, 0.4, label="CV temporal (janela expansiva)", color="#0F766E")
    ax.set_xticks(x, [f"fold {i + 1}" for i in x])
    ax.set_ylabel("F1-macro")
    ax.set_ylim(0, 1)
    ax.set_title("Ilustração: otimismo do k-fold aleatório (treino + validação)")
    ax.legend(loc="lower right", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    plt.close(fig)


def main(argv=None) -> dict:
    parser = argparse.ArgumentParser(description="Ilustração: k-fold aleatório x CV temporal (não usa o teste)")
    parser.add_argument("--no-mlflow", action="store_true")
    args = parser.parse_args(argv)
    resultado = run(Tracker(EXPERIMENT, enabled=not args.no_mlflow))
    print(resultado["aviso"])
    print(resultado["leitura"])
    return resultado


if __name__ == "__main__":
    main()
