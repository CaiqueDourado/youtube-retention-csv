"""Low-fidelity mockups of the Google Cloud Console credential steps."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from pathlib import Path

OUT = Path(__file__).parent / "img"
INK, MUTED, LINE, BG = "#111111", "#555555", "#d9dde3", "#fdfdfc"
BLUE, ORANGE, AQUA, GRAY, SKEL = "#2a78d6", "#eb6834", "#1baf7a", "#8a94a3", "#e9edf2"
for fam in ("Inter", "DejaVu Sans"):
    try:
        matplotlib.font_manager.findfont(fam, fallback_to_default=False); plt.rcParams["font.family"] = fam; break
    except ValueError:
        pass


def panel(ax, x, y, w, h, num, caption):
    """A mini browser window with a numbered badge and a caption under it."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="white", ec=LINE, lw=1.2))
    ax.plot([x + 0.4, x + w - 0.4], [y + h - 3.2, y + h - 3.2], color=LINE, lw=1)
    for i in range(3):
        ax.plot([x + 2 + i * 2.2], [y + h - 1.6], "o", color=SKEL, ms=5)
    ax.add_patch(Rectangle((x + 9, y + h - 2.5), w - 12, 1.8, fc=SKEL, ec="none"))
    ax.text(x + 10, y + h - 1.6, "console.cloud.google.com", fontsize=6.5,
            color=MUTED, va="center", family="monospace")
    ax.add_patch(Circle((x + 1.2, y + h + 0.6), 1.9, fc=ORANGE, ec="none", zorder=5))
    ax.text(x + 1.2, y + h + 0.6, str(num), fontsize=10, weight="bold",
            color="white", ha="center", va="center", zorder=6)
    ax.text(x + 4.5, y - 3.0, caption, fontsize=9, color=INK, va="center")


def lines(ax, x, y, widths, gap=2.6, h=1.3):
    for i, wd in enumerate(widths):
        ax.add_patch(Rectangle((x, y - i * gap), wd, h, fc=SKEL, ec="none"))


def button(ax, x, y, w, label, hot=True):
    fc = BLUE if hot else SKEL
    ax.add_patch(FancyBboxPatch((x, y), w, 3.4, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=ORANGE if hot else "none", lw=1.6))
    ax.text(x + w / 2, y + 1.7, label, fontsize=8, weight="bold",
            color="white" if hot else MUTED, ha="center", va="center")


def field(ax, x, y, w, label):
    ax.text(x, y + 3.6, label, fontsize=7, color=MUTED)
    ax.add_patch(FancyBboxPatch((x, y), w, 3.0, boxstyle="round,pad=0,rounding_size=0.6",
                                fc="white", ec=LINE, lw=1))


TXT = {
    "": dict(title="Getting your Google credential",
             sub="Five minutes, once. The orange outline is the element to click.",
             caps=["1. Create a project, any name",
                   "2. Enable YouTube Data API v3 + YouTube Analytics API",
                   "3. Consent screen: External, you as test user",
                   "4. Create credentials → OAuth client ID → Desktop app",
                   "5. Download the JSON, rename to client_secrets.json",
                   "6. Run it: first run opens the browser to authorize"]),
    ".pt-BR": dict(title="Pegando sua credencial do Google",
                   sub="Cinco minutos, uma vez só. O contorno laranja é onde clicar.",
                   caps=["1. Crie um projeto, qualquer nome",
                         "2. Ative YouTube Data API v3 + YouTube Analytics API",
                         "3. Consentimento: Externo, você como usuário de teste",
                         "4. Criar credenciais → ID do cliente OAuth → Desktop",
                         "5. Baixe o JSON, renomeie para client_secrets.json",
                         "6. Rode: a 1ª vez abre o navegador para autorizar"]),
}

OUT.mkdir(parents=True, exist_ok=True)
for suf, t in TXT.items():
    fig = plt.figure(figsize=(10, 7.7), dpi=110)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(7, 84); ax.axis("off")
    ax.text(2, 81.5, t["title"], fontsize=16, weight="bold", color=INK)
    ax.text(2, 78.3, t["sub"], fontsize=10, color=MUTED)

    W, H = 45, 17
    pos = [(3, 58), (52, 58), (3, 35.5), (52, 35.5), (3, 13), (52, 13)]
    for i, (x, y) in enumerate(pos):
        panel(ax, x, y, W, H, i + 1, t["caps"][i])
        cx, cy = x + 3, y + H - 6.5  # content top-left

        if i == 0:  # project selector
            lines(ax, cx, cy - 1, [16, 22])
            ax.add_patch(FancyBboxPatch((cx, cy - 9.5), 24, 6.5,
                                        boxstyle="round,pad=0,rounding_size=0.8",
                                        fc="white", ec=LINE, lw=1))
            lines(ax, cx + 2, cy - 5.2, [14, 10])
            button(ax, cx + 26, cy - 9.5, 14, "New Project")
        elif i == 1:  # API library
            field(ax, cx, cy - 3.4, 30, "APIs & Services → Library")
            ax.text(cx + 1.5, cy - 1.9, "YouTube Data API v3", fontsize=8,
                    color=INK, family="monospace")
            lines(ax, cx, cy - 6.5, [26, 18])
            button(ax, cx + 31, cy - 9.5, 10, "Enable")
            ax.text(cx, cy - 10.2, "+ repeat for YouTube Analytics API",
                    fontsize=7.5, color=MUTED, va="bottom")
        elif i == 2:  # consent screen
            ax.plot([cx + 1], [cy - 1.5], "o", color=BLUE, ms=9)
            ax.text(cx + 3.5, cy - 1.5, "External", fontsize=9, weight="bold",
                    color=INK, va="center")
            ax.plot([cx + 16], [cy - 1.5], "o", color=SKEL, ms=9)
            ax.text(cx + 18.5, cy - 1.5, "Internal", fontsize=9, color=MUTED, va="center")
            field(ax, cx, cy - 8.5, 20, "App name")
            field(ax, cx + 23, cy - 8.5, 17, "Test users: your email")
        elif i == 3:  # credentials menu
            button(ax, cx, cy - 3.4, 20, "+ Create credentials")
            ax.add_patch(FancyBboxPatch((cx, cy - 10.3), 24, 6.5,
                                        boxstyle="round,pad=0,rounding_size=0.8",
                                        fc="white", ec=LINE, lw=1))
            ax.add_patch(Rectangle((cx + 0.6, cy - 7.2), 22.8, 2.8, fc="#fdeee7", ec=ORANGE, lw=1.4))
            ax.text(cx + 2, cy - 5.8, "OAuth client ID", fontsize=8.5, weight="bold",
                    color=INK, va="center")
            lines(ax, cx + 2, cy - 9.6, [12])
            ax.text(cx + 27, cy - 5.8, "type:\nDesktop app", fontsize=8.5,
                    color=INK, va="center", linespacing=1.3)
        elif i == 4:  # download
            ax.text(cx, cy - 1, "OAuth client created", fontsize=9.5,
                    weight="bold", color=INK)
            lines(ax, cx, cy - 4.2, [24, 18])
            button(ax, cx, cy - 10, 13, "Download JSON")
            ax.annotate("", xy=(cx + 21, cy - 8.3), xytext=(cx + 14.5, cy - 8.3),
                        arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.4))
            ax.text(cx + 22.5, cy - 8.3, "client_secrets.json", fontsize=8.5,
                    color=AQUA, weight="bold", va="center", family="monospace")
        else:  # run
            ax.add_patch(Rectangle((cx, cy - 10.3), 39, 11.8, fc="#111111", ec="none"))
            ax.text(cx + 2, cy - 2.2, "$ youtube-retention-csv", fontsize=8.5,
                    color="white", family="monospace")
            ax.text(cx + 2, cy - 5.6, "Channel: ...", fontsize=8.5,
                    color="#9cc2ef", family="monospace")
            ax.text(cx + 2, cy - 9.0, "videos.csv  retention.csv", fontsize=8.5,
                    color=AQUA, family="monospace")

    fig.savefig(OUT / f"credential-steps{suf}.png", facecolor=BG)
    plt.close(fig)
print("ok")
