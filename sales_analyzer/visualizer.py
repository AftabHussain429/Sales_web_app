"""Chart generation, driven by whatever ended up in the results dict --
so it automatically skips charts for analyses that were unavailable."""

import os
import matplotlib.pyplot as plt


def make_charts(results: dict, outdir: str = "charts") -> list:
    """Save charts for every plottable entry in `results`. Returns the
    list of file paths written."""
    os.makedirs(outdir, exist_ok=True)
    written = []

    plot_specs = [
        ("monthly_trend", "line", "Monthly Revenue Trend", "Revenue ($)", None),
        ("revenue_by_category", "bar", "Revenue by Category", "Revenue ($)", None),
        ("revenue_by_region", "bar", "Revenue by Region", "Revenue ($)", "orange"),
        ("revenue_by_salesperson", "barh", "Revenue by Salesperson", "Revenue ($)", "green"),
        ("top_products", "bar", "Top Products", "Revenue ($)", "purple"),
    ]

    for key, kind, title, ylabel, color in plot_specs:
        if key not in results:
            continue
        plt.figure(figsize=(7, 4))
        kwargs = {"color": color} if color else {}
        if kind == "line":
            results[key].plot(kind=kind, marker="o", **kwargs)
        else:
            results[key].plot(kind=kind, **kwargs)
        plt.title(title)
        if kind == "barh":
            plt.xlabel(ylabel)
        else:
            plt.ylabel(ylabel)
        plt.tight_layout()
        path = os.path.join(outdir, f"{key}.png")
        plt.savefig(path)
        plt.close()
        written.append(path)

    return written
