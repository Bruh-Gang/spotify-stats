import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

# radar charts are hard to make wtf
def make_radar_chart(feature_avgs, playlist_name):
    categories = list(feature_avgs.keys())
    values = list(feature_avgs.values())

    N = len(categories)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    values_plot = values + [values[0]]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, size=11)
    ax.set_ylim(0, 1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"], size=7, color="grey")

    ax.plot(angles, values_plot, "o-", linewidth=2, color="#1DB954")
    ax.fill(angles, values_plot, alpha=0.25, color="#1DB954")

    plt.title(f"Vibe: {playlist_name}", size=13, pad=20)
    plt.tight_layout()
    plt.savefig("playlist_radar.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("radar chart saved to: playlist_radar.png")


def make_bar_chart(df, playlist_name):
    features = ["danceability", "energy", "valence", "acousticness", "instrumentalness"]
    existing = [f for f in features if f in df.columns]
    avgs = df[existing].mean()

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(avgs.index, avgs.values, color="#1DB954", edgecolor="black", linewidth=0.5)

    for bar, val in zip(bars, avgs.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.01,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Average Score")
    ax.set_title(f"Audio Features — {playlist_name}")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig("playlist_bars.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("bar chart saved to: playlist_bars.png")


def make_comparison_chart(avgs1, avgs2, name1, name2):
    features = ["danceability", "energy", "valence", "acousticness", "instrumentalness"]
    vals1 = [avgs1.get(f, 0) for f in features]
    vals2 = [avgs2.get(f, 0) for f in features]

    x = np.arange(len(features))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))

    bars1 = ax.bar(x - width / 2, vals1, width, label=name1[:25], color="#1DB954", edgecolor="black", linewidth=0.5)
    bars2 = ax.bar(x + width / 2, vals2, width, label=name2[:25], color="#FF6B6B", edgecolor="black", linewidth=0.5)

    ax.set_xticks(x)
    ax.set_xticklabels(features)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Average Score")
    ax.set_title("Playlist Comparison")
    ax.legend()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig("comparison_chart.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("comparison chart saved to: comparison_chart.png")
