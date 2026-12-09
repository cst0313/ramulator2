"""Recompute paired PGX ratios from archived samples and render article figures."""

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
from scipy.stats import median_abs_deviation


RESULTS = Path(__file__).resolve().parents[1] / "results"
MODES = ("baseline", "hand", "forward", "dominance", "combined")
COMPARATORS = (*MODES[:-1], "best_single")
STANDARDS = ("DDR4", "DDR5", "HBM3", "HBM4")
CASES = (("read", 128), ("mixed", 512), ("mixed", 32), ("h264", 128))
METRICS = ("simulation_seconds", "process_seconds")
COLORS = ["#233d62", "#0b7c83", "#b05725", "#69478a", "#813c58"]
LABELS = {
    "baseline": "Original",
    "hand": "Guarded region",
    "forward": "Forwarding",
    "dominance": "Dominance",
    "combined": "Combined",
    "best_single": "Faster single in round",
}


def read_samples(job, standards):
    path = RESULTS / f"pgx-{job}" / "samples.json"
    data = path.read_bytes()
    samples = pd.DataFrame(json.loads(data))
    if job == 6660:
        samples["standard"] = "DDR4"
    keys = ["standard", "traffic", "q", "tag"]
    expected = [
        (standard, traffic, q, f"r{r}", MODES[(r + position) % len(MODES)])
        for standard in standards for traffic, q in CASES for r in range(5)
        for position in range(len(MODES))
    ]
    actual = list(samples[[*keys, "mode"]].itertuples(index=False, name=None))
    assert len(actual) == len(set(actual)) and set(actual) == set(expected)
    if job == 6661:
        assert actual == expected
    values = samples[list(METRICS)].to_numpy()
    assert np.isfinite(values).all() and (values > 0).all()
    samples["job"] = job
    archived_summary = json.loads(path.with_name("summary.json").read_text(encoding="utf-8"))
    reference = {
        (case.get("standard", "DDR4"), case["traffic"], case["q"]): case
        for case in archived_summary
    }
    paired = []
    for metric in METRICS:
        wide = samples.pivot(index=keys, columns="mode", values=metric)
        wide["best_single"] = wide[["forward", "dominance"]].min(axis=1)
        for case, group in wide.groupby(level=keys[:3]):
            original = reference[case].get("metrics", reference[case].get("measurements"))
            ratios = group[list(COMPARATORS)].div(group["combined"], axis=0)
            for comparator in COMPARATORS:
                np.testing.assert_array_equal(ratios[comparator], original[metric]["paired_ratios"][comparator])
        ratios = wide[list(COMPARATORS)].div(wide["combined"], axis=0)
        tidy = ratios.melt(ignore_index=False, var_name="comparator", value_name="ratio").reset_index()
        tidy["metric"] = metric
        tidy["job"] = job
        paired.append(tidy)
    return samples, pd.concat(paired, ignore_index=True), hashlib.sha256(data).hexdigest()


def save(fig, output, name):
    svg = output / f"{name}.svg"
    fig.savefig(svg, bbox_inches="tight", metadata={"Date": None})
    lines = svg.read_text(encoding="utf-8").splitlines()
    svg.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8", newline="\n")
    fig.savefig(output / f"{name}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    plt.close(fig)


def runtime_pairs(samples, output):
    arms = ("baseline", "best_single", "combined")
    fig, axes = plt.subplots(2, 3, figsize=(9, 5.2), layout="constrained")
    for column, standard in enumerate(STANDARDS[1:]):
        for row, (traffic, q) in enumerate(CASES[:2]):
            ax = axes[row, column]
            case = samples.query("standard == @standard and traffic == @traffic and q == @q")
            wide = case.pivot(index="tag", columns="mode", values="process_seconds")
            wide["best_single"] = wide[["forward", "dominance"]].min(axis=1)
            for y, color in zip(wide[list(arms)].to_numpy(), COLORS, strict=True):
                ax.plot(range(len(arms)), y, "o-", color=color, alpha=.76, lw=1.15, ms=4)
            ax.set_xticks(range(len(arms)), ["Original", "Faster single", "Combined"])
            ax.set_title(f"{standard} / {traffic} q{q}", loc="left", fontsize=10)
    fig.suptitle("Dense whole-process runtimes · Job 6661", fontweight="bold")
    fig.supylabel("Elapsed seconds  (one line per paired round)", fontsize=10)
    save(fig, output, "paired-process")


def ablations(paired, output):
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.8), layout="constrained", sharex=True, sharey=True)
    for ax, standard in zip(axes.flat, STANDARDS, strict=True):
        data = paired.query("standard == @standard and metric == 'simulation_seconds'")
        for case_index, (traffic, q) in enumerate(CASES):
            for arm_index, arm in enumerate(COMPARATORS):
                ratios = data.query("traffic == @traffic and q == @q and comparator == @arm")["ratio"]
                center = case_index + (arm_index - 2) * .145
                ax.scatter(center + np.linspace(-.038, .038, len(ratios)), ratios, s=12,
                           alpha=.58, color=COLORS[arm_index])
                ax.plot([center - .048, center + .048], [ratios.median()] * 2,
                        color=COLORS[arm_index], lw=2.1,
                        label=LABELS[arm] if case_index == 0 else None)
        ax.axhline(1, color="#646975", lw=.9, ls=":")
        ax.set_title(standard + (" · Job 6660" if standard == "DDR4" else " · Job 6661"),
                     loc="left", fontsize=10)
        ax.set_xticks(range(len(CASES)), [f"{traffic} q{q}" for traffic, q in CASES])
    fig.suptitle("Ablations across standards and workloads", fontweight="bold")
    fig.supylabel("Comparator / combined simulation time", fontsize=10)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False, fontsize=9)
    save(fig, output, "simulation-ablations")


def outside_interval(samples, output):
    fig, ax = plt.subplots(figsize=(8.8, 3.6), layout="constrained")
    data = samples.query("job == 6661").copy()
    data["gap_ms"] = 1000 * (data["process_seconds"] - data["simulation_seconds"])
    for index, mode in enumerate(MODES):
        values = data.query("mode == @mode")["gap_ms"]
        ax.scatter(values, index + np.linspace(-.18, .18, len(values)), s=11, alpha=.48,
                   color=COLORS[index])
        ax.scatter(values.median(), index, marker="D", s=38, color=COLORS[index], zorder=3)
    ax.set_yticks(range(len(MODES)), [LABELS[mode] for mode in MODES])
    ax.invert_yaxis()
    ax.set_xlabel("Whole process minus Simulation.run  (ms)")
    ax.set_title("Measured time outside the simulation interval · Job 6661",
                 loc="left", fontweight="bold")
    fig.text(.51, -.01, "Aggregate only. Scheduling, queue and refresh maintenance were not timed separately.",
             ha="center", fontsize=9, color="#3e4958")
    save(fig, output, "process-overhead")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"svg.hashsalt": "ramulator-semester", "svg.fonttype": "none",
                         "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": .2, "font.size": 9})
    old, old_pairs, old_hash = read_samples(6660, STANDARDS[:1])
    new, new_pairs, new_hash = read_samples(6661, STANDARDS[1:])
    paired = pd.concat([old_pairs, new_pairs], ignore_index=True)
    # Job 6660's coarse parent timer was checked against its archive but excluded from plots and reporting.
    public = paired.query("job != 6660 or metric != 'process_seconds'")
    groups = ["job", "standard", "traffic", "q", "metric", "comparator"]
    summary = (
        public.groupby(groups)["ratio"]
        .agg(rounds="size", median="median", minimum="min", maximum="max",
             raw_mad=median_abs_deviation, wins=lambda values: (values > 1).sum())
        .reset_index()
    )
    assert (summary["rounds"] == 5).all()
    summary.to_csv(args.output / "paired-summary.csv", index=False, float_format="%.9f")
    public.to_csv(args.output / "paired-rounds.csv", index=False, float_format="%.12f")
    (args.output / "input-sha256.txt").write_text(
        f"{old_hash}  research/results/pgx-6660/samples.json\n"
        f"{new_hash}  research/results/pgx-6661/samples.json\n", encoding="utf-8", newline="\n")
    runtime_pairs(new, args.output)
    ablations(paired, args.output)
    outside_interval(new, args.output)
    interactive = public.assign(workload=public["traffic"] + " q" + public["q"].astype(str),
                                comparator=public["comparator"].map(LABELS))
    html = px.strip(interactive, x="workload", y="ratio", color="comparator",
                    facet_col="standard", facet_row="metric", hover_data=["tag", "job"],
                    category_orders={"standard": STANDARDS, "metric": METRICS},
                    color_discrete_sequence=COLORS,
                    labels={"ratio": "Comparator / combined elapsed time", "tag": "Round"},
                    title="Ramulator paired ablations · Jobs 6660 and 6661")
    html.add_hline(y=1, line_dash="dot")
    html.for_each_annotation(lambda note: note.update(text=note.text.split("=")[-1]))
    html.write_html(args.output / "interactive.html", include_plotlyjs="cdn", div_id="pgx-paired-ablation")
    print(f"Verified {len(old)} DDR4 and {len(new)} DDR5/HBM samples against archived ratios.")
    print(summary.query("job == 6661 and metric == 'process_seconds' and comparator == 'baseline'")
          .to_string(index=False))


if __name__ == "__main__":
    main()
