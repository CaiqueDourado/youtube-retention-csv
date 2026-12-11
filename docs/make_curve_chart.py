"""What one retention curve looks like (illustrative data, real shape)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
import math

OUT = Path(__file__).parent / "img"
INK, MUTED, LINE, BG = "#111111", "#555555", "#e6e6e6", "#fdfdfc"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
for fam in ("Inter", "DejaVu Sans"):
    try:
        matplotlib.font_manager.findfont(fam, fallback_to_default=False); plt.rcParams["font.family"] = fam; break
    except ValueError:
        pass


def curve(n=100):
    pts = []
    for i in range(n + 1):
        x = i / n
        y = 0.98 * math.exp(-2.6 * x) + 0.10
        y += 0.16 * math.exp(-((x - 0.62) ** 2) / 0.0012)
        y += 0.05 * math.exp(-((x - 0.30) ** 2) / 0.004)
        pts.append((x, min(y, 1.0)))
    return pts


TXT = {
    "": ("What one curve looks like",
         "Illustrative data. In retention.csv each point is one row: video_fraction, approx_second, watch_ratio.",
         "intro drop", "held stretch", "replay peak", "fraction of the audience watching"),
    ".pt-BR": ("Como é uma curva",
               "Dados ilustrativos. No retention.csv cada ponto é uma linha: video_fraction, approx_second, watch_ratio.",
               "queda da abertura", "trecho que segurou", "pico de replay", "fração do público assistindo"),
}
pts = curve()
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
for suf, (t, s, intro, held, peak, ylab) in TXT.items():
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=110)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.76, bottom=0.14)
    fig.text(0.02, 0.9, t, fontsize=16, weight="bold", color=INK)
    fig.text(0.02, 0.83, s, fontsize=10, color=MUTED)
    ax.fill_between(xs, 0, ys, color=BLUE, alpha=0.10)
    ax.plot(xs, ys, color=BLUE, lw=2.6)
    for frac, label, color, dy in ((0.06, intro, MUTED, 0.16), (0.30, held, AQUA, 0.20),
                                   (0.62, peak, ORANGE, 0.20)):
        i = min(range(len(pts)), key=lambda k: abs(pts[k][0] - frac))
        ax.plot([xs[i]], [ys[i]], "o", color=color, ms=8)
        ax.annotate(label, (xs[i], ys[i]), xytext=(xs[i] - 0.03, ys[i] + dy),
                    fontsize=10, color=color, weight="bold",
                    arrowprops=dict(arrowstyle="-", color=color, lw=1.1))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.08)
    ax.set_xlabel("video_fraction", fontsize=10, color=MUTED, family="monospace")
    ax.set_ylabel(ylab, fontsize=10, color=MUTED)
    for k in ("top", "right"):
        ax.spines[k].set_visible(False)
    for k in ("left", "bottom"):
        ax.spines[k].set_color(LINE)
    ax.tick_params(colors=INK, length=0, labelsize=10)
    fig.savefig(OUT / f"curve{suf}.png", facecolor=BG)
    plt.close(fig)
print("ok")
