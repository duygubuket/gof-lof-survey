"""Reproduce Figures 5, 8, 9 and 11 of the GoF/LoF survey from the CSV files in data/."""
import argparse
import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

COLORS = {
    "GoFCards": (176, 196, 222), "LOFTEE": (112, 128, 144), "LoFTK": (159, 180, 199),
    "Gera": (188, 143, 95), "Jung": (191, 191, 191), "MutPred": (230, 159, 159),
    "Bayrak": (253, 180, 98), "LoGoFunc": (111, 155, 198), "VPatho": (198, 164, 206),
    "MissION": (38, 166, 154), "GLOF": (255, 167, 38), "Boss": (169, 209, 182),
    "Hack": (141, 211, 199), "Badonyi": (232, 212, 77), "Xie": (143, 188, 143),
    "Wang": (205, 92, 92), "GENTLY": (124, 179, 66), "PIEZO": (120, 144, 156),
}
COLORS = {k: tuple(c / 255 for c in v) for k, v in COLORS.items()}

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"], "font.size": 9,
    "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "axes.titlelocation": "left",
    "savefig.dpi": 400, "savefig.bbox": "tight",
})


def read_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ref_numbers(aux_path):
    if aux_path is None:
        return {}
    text = Path(aux_path).read_text(encoding="utf-8")
    return dict(re.findall(r"\\bibcite\{([^}]+)\}\{(\d+)\}", text))


def label(name, key, refs):
    return f"{name} [{refs[key]}]" if key in refs else name


def fig_bubble(rows, refs, out):
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    for r in rows:
        n, perf, nf = float(r["dataset_size"]), float(r["reported_performance"]), int(r["n_features"])
        infra = r["is_infrastructure"] == "1"
        size = 15 + 55 * np.log10(nf + 1)
        ax.scatter(n, perf, s=size * (1.5 if infra else 1), marker="D" if infra else "o",
                   color=COLORS[r["color_key"]], edgecolor="black", linewidth=0.6, zorder=3)
        ax.annotate(label(r["framework"], r["bib_key"], refs), (n, perf),
                    xytext=(float(r["label_dx"]), float(r["label_dy"])), textcoords="offset points",
                    ha="center", va="center", fontsize=7, zorder=4)
    ax.set_xscale("log")
    ax.set_xlim(40, 4e5)
    ax.set_ylim(0.69, 0.975)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: {1e2: "100", 1e3: "1k", 1e4: "10k", 1e5: "100k"}.get(v, "")))
    ax.set_xlabel("Dataset size (variants or individuals, log scale)")
    ax.set_ylabel("Reported performance (AUC or accuracy)")
    ax.grid(True, linestyle=":", color="0.8", linewidth=0.6, zorder=0)
    handles = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="0.85", markeredgecolor="k", markersize=7, label="Predictive model or study"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="0.85", markeredgecolor="k", markersize=6, label="Infrastructure tool"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="w", markeredgecolor="k", markersize=4, label="Marker area ~ log(feature count)"),
    ]
    ax.legend(handles=handles, loc="center left", bbox_to_anchor=(0.62, 0.30))
    fig.savefig(out / "fig8_performance_vs_scale.png")
    plt.close(fig)


def fig_feature_count(rows, refs, out):
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    x = np.arange(len(rows))
    vals = [int(r["n_features"]) for r in rows]
    ax.bar(x, vals, color=[COLORS[r["color_key"]] for r in rows], edgecolor="black", linewidth=0.5, width=0.65, zorder=3)
    for xi, r, v in zip(x, rows, vals):
        txt = (f"{v / 1000:.1f}k".replace(".0k", "k") if v >= 1000 else str(v))
        if r["framework"] in ("MissION", "GLOF"):
            txt += "*"
        ax.text(xi, v * 1.15, txt, ha="center", va="bottom", fontsize=7)
    ax.set_yscale("log")
    ax.set_ylim(1, 12000)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: {1: "1", 10: "10", 100: "100", 1000: "1k", 10000: "10k"}.get(v, "")))
    ticks = [r["framework"] + (f"\n[{refs[r['bib_key']]}]" if r["bib_key"] in refs else "") for r in rows]
    ax.set_xticks(x)
    ax.set_xticklabels(ticks, rotation=60, ha="right", rotation_mode="anchor", fontsize=7)
    ax.set_ylabel("Input features (log scale)")
    ax.grid(True, axis="y", linestyle=":", color="0.8", linewidth=0.6, zorder=0)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    fig.savefig(out / "fig9_feature_count.png")
    plt.close(fig)


def fig_gof_growth(rows, refs, out):
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    colors = [COLORS["Jung"], COLORS["Bayrak"], COLORS["GoFCards"], COLORS["GoFCards"]]
    short = lambda v: f"{v / 1e6:.1f}M" if v >= 1e6 else (f"{v / 1e3:.1f}k" if v >= 1e3 else str(int(v)))
    for i, (r, c) in enumerate(zip(rows, colors)):
        v = float(r["n_gof_variants"])
        ax.vlines(i, 300, v, color="0.6", linewidth=1, zorder=2)
        ax.scatter(i, v, s=60, color=c, edgecolor="black", linewidth=0.6, zorder=3, marker="s" if i == 3 else "o")
        ax.annotate(short(v), (i, v), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7)
    ax.set_yscale("log")
    ax.set_ylim(300, 3e7)
    ax.set_xlim(-0.5, len(rows) - 0.5)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: {1e3: "1k", 1e4: "10k", 1e5: "100k", 1e6: "1M", 1e7: "10M"}.get(v, "")))
    names = [r["resource"].replace(" (", "\n(").replace("GoFCards ", "GoFCards\n").replace("ClinVar GoF ", "ClinVar GoF\n") for r in rows]
    names = [n + (f" [{refs[r['bib_key']]}]" if r["bib_key"] in refs else "") for n, r in zip(names, rows)]
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(names, fontsize=7)
    ax.set_ylabel("GoF variants (log scale)")
    fig.savefig(out / "fig5_gof_data_growth.png")
    plt.close(fig)


def toy_ranking(n_neg=95, lof_above_each_gof=(0, 0, 0, 48, 63)):
    """Labels (1 = GoF) in rank order for a classifier that places each GoF below the given number of LoF."""
    labels, placed = [], 0
    for above in lof_above_each_gof:
        labels += [0] * (above - placed) + [1]
        placed = above
    return np.array(labels + [0] * (n_neg - placed))


def fig_auc_illusion(out):
    y = toy_ranking()
    pos, neg = y.sum(), (1 - y).sum()
    tp, fp = np.cumsum(y), np.cumsum(1 - y)
    tpr, fpr = np.r_[0, tp / pos], np.r_[0, fp / neg]
    recall, precision = np.r_[0, tp / pos], np.r_[1, tp / (tp + fp)]
    auc = np.mean((neg - fp[y == 1]) / neg)
    ap = np.mean(precision[1:][y == 1])
    print(f"AU-ROC = {auc:.3f}, AP = {ap:.3f}")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    a1.plot([0, 1], [0, 1], linestyle="--", color="0.7", linewidth=0.8)
    a1.plot(fpr, tpr, color=COLORS["Bayrak"], linewidth=1.6)
    a1.set(xlabel="False positive rate", ylabel="True positive rate", title=f"ROC curve: AU-ROC = {auc:.2f}")
    a2.axhline(pos / len(y), linestyle="--", color="0.7", linewidth=0.8)
    a2.text(0.25, 0.22, f"chance level (GoF prevalence {pos / len(y):.2f})", fontsize=7, color="0.45")
    a2.step(recall, precision, where="post", color=COLORS["LoGoFunc"], linewidth=1.6)
    a2.set(xlabel="Recall (GoF)", ylabel="Precision (GoF)", title=f"Precision-recall curve: AP = {ap:.2f}")
    for ax, letter in ((a1, "A"), (a2, "B")):
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(-0.02, 1.05)
        ax.text(-0.18, 1.02, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
    fig.subplots_adjust(wspace=0.35)
    fig.savefig(out / "fig11_auc_illusion.png")
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--aux", help="LaTeX main.aux of the manuscript, to print reference numbers in labels")
    p.add_argument("--out", default=str(ROOT / "figures"))
    args = p.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    refs = ref_numbers(args.aux)
    frameworks = read_csv("frameworks.csv")
    fig_bubble(frameworks, refs, out)
    fig_feature_count(frameworks, refs, out)
    fig_gof_growth(read_csv("gof_resources.csv"), refs, out)
    fig_auc_illusion(out)
    print(f"Figures written to {out}")


if __name__ == "__main__":
    main()
