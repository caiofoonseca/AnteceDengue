"""Figura de estabilidade do F1-macro por fold da CV temporal (python -m src.figura_estabilidade_cv).

Usa só resultados já salvos (reports/busca_rf.csv e reports/busca_logreg.csv, melhor candidato de cada busca):
não reajusta nenhum modelo e não toca o conjunto de teste. O fold 1 é mostrado, mas fica fora da média (folds 2 a 5).
"""
from pathlib import Path

import pandas as pd

from src import config

OUTPUT = config.REPORTS_DIR / "figuras" / "cv_estabilidade_folds.png"
FOLD_COLUMNS = [f"f1_fold{k}" for k in range(1, config.CV_SPLITS + 1)]
SOURCES = {"RandomForest": "busca_rf.csv", "LogisticRegression": "busca_logreg.csv"}
COLORS = {"RandomForest": "#0F766E", "LogisticRegression": "#C2410C"}


def best_candidates(reports_dir: Path = config.REPORTS_DIR) -> pd.DataFrame:
    """Uma linha por modelo (rank 1 da busca) com o F1 de cada fold e a média e o desvio dos folds 2 a 5."""
    linhas = []
    for modelo, arquivo in SOURCES.items():
        busca = pd.read_csv(reports_dir / arquivo)
        melhor = busca.loc[busca["rank"] == busca["rank"].min()].iloc[0]
        linhas.append({"modelo": modelo, **{c: float(melhor[c]) for c in FOLD_COLUMNS},
                       "media_f2_5": float(melhor["f1_cv_media_f2_5"]), "desvio_f2_5": float(melhor["f1_cv_desvio_f2_5"])})
    return pd.DataFrame(linhas)


def draw(tabela: pd.DataFrame, caminho: Path = OUTPUT) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    folds = list(range(1, len(FOLD_COLUMNS) + 1))
    for _, linha in tabela.iterrows():
        cor = COLORS[linha["modelo"]]
        ax.plot(folds, [linha[c] for c in FOLD_COLUMNS], marker="o", color=cor,
                label=f"{linha['modelo']} (média folds 2 a 5: {linha['media_f2_5']:.3f} ± {linha['desvio_f2_5']:.3f})")
    ax.axvspan(0.6, 1.4, color="#E5E7EB", alpha=0.6)
    ax.text(1, 0.06, "fold 1: fora\nda média", ha="center", va="bottom", fontsize=8, color="#374151")
    ax.set_xticks(folds, [f"fold {k}" for k in folds])
    ax.set_ylim(0, 0.8)
    ax.set_ylabel("F1-macro na validação do fold")
    ax.set_title("Estabilidade do F1-macro por fold (CV de janela expansiva)")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def main() -> Path:
    caminho = draw(best_candidates())
    print(f"figura gravada em {caminho}")
    return caminho


if __name__ == "__main__":
    main()
