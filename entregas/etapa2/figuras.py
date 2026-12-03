#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

AQUI = Path(__file__).resolve().parent
N = json.loads((AQUI / "numeros.json").read_text())
SAIDA = AQUI / "figs"

TINTA, TINTA2, LINHA, GRADE, NAVY = "#1F2733", "#5B6574", "#CBD3DE", "#E6EAF0", "#223550"
AZUL, LARANJA, ROXO, CINZA = "#257DE0", "#F47230", "#8E44AD", "#98A2B0"
SEXO = {"A": ("Ambos", NAVY, "o"), "M": ("Masculino", AZUL, "s"), "F": ("Feminino", LARANJA, "D")}

for p in ["/usr/share/texmf", "/usr/share/texlive", "/usr/local/texlive"]:
    if Path(p).exists():
        for f in Path(p).rglob("texgyreheros-*.otf"):
            font_manager.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["TeX Gyre Heros", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 7.5, "text.color": TINTA, "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
    "axes.edgecolor": LINHA, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 3, "ytick.major.pad": 3,
    "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlecolor": NAVY, "axes.titlelocation": "left",
    "axes.titlepad": 6, "legend.frameon": False, "legend.fontsize": 7, "pdf.fonttype": 3, "savefig.dpi": 300,
})
LARGURA = 6.3

def br(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")

def salvar(fig, nome):
    SAIDA.mkdir(exist_ok=True)
    fig.savefig(SAIDA / f"{nome}.pdf")
    fig.savefig(SAIDA / f"{nome}.png")
    plt.close(fig)

def concentracao():
    fig = plt.figure(figsize=(LARGURA, 2.55))
    ax1 = fig.add_axes([0.08, 0.15, 0.35, 0.72])
    ax2 = fig.add_axes([0.62, 0.15, 0.30, 0.72])
    eq = N["A"]["equipes"]
    gs = [e["gini"] for e in eq]
    menor, maior = eq[int(np.argmin(gs))]["t"], eq[int(np.argmax(gs))]["t"]
    ax1.plot([0, 1], [0, 1], color=LINHA, lw=0.9, ls=(0, (3, 2)))
    ax1.text(0.2, 0.235, "igualdade", rotation=33, color=TINTA2, fontsize=6.5, ha="center")
    for e in sorted(eq, key=lambda e: e["t"] in (menor, maior)):
        x, y = zip(*e["L"])
        destaque = e["t"] in (menor, maior)
        cor = AZUL if e["t"] == menor else LARANJA if e["t"] == maior else CINZA
        ax1.plot(x, y, color=cor, lw=1.6 if destaque else 0.8, alpha=1 if destaque else 0.55, zorder=3 if destaque else 2)
        if destaque:
            i = int(len(x) * (0.86 if e["t"] == menor else 0.78))
            ax1.annotate(f"{e['t']}  G = {br(e['gini'])}", (x[i], y[i]), xytext=(-78 if e["t"] == menor else 4, 6 if e["t"] == menor else -2),
                         textcoords="offset points", color=cor, fontsize=6.8, fontweight="bold",
                         arrowprops=dict(arrowstyle="-", color=cor, lw=0.6))
    ax1.fill_between([0, 1], [0, 1], color=GRADE, alpha=0.35, lw=0)
    ax1.set_xlim(0, 1); ax1.set_ylim(0, 1); ax1.set_aspect("auto")
    ax1.set_xticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax1.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax1.set_xlabel("atletas da equipe, do que menos pontua ao que mais pontua")
    ax1.set_ylabel("pontos acumulados")
    ax1.set_title("Curvas de Lorenz (sete equipes com mais pontos)")

    ordem = [e["t"] for e in sorted(eq, key=lambda e: e["gini"])]
    todas = {s: {e["t"]: e for e in N[s]["todasEquipes"]} for s in "AMF"}
    ys = np.arange(len(ordem))
    for s, dy in zip("AMF", (0, 0.22, -0.22)):
        rot, cor, mk = SEXO[s]
        xs = [todas[s][t]["gini"] if t in todas[s] else np.nan for t in ordem]
        ax2.scatter(xs, ys + dy, s=26 if s == "A" else 15, color=cor, marker=mk, zorder=3, label=rot, edgecolor="white", linewidth=0.5)
    for y, t in zip(ys, ordem):
        e = todas["A"][t]
        ax2.text(1.005, y, f"{e['metade']} de {e['n']}", va="center", ha="left", fontsize=6.5, color=TINTA2, transform=ax2.get_yaxis_transform())
    ax2.text(1.005, len(ordem) - 0.35, "metade dos\npontos", va="bottom", ha="left", fontsize=6, color=TINTA2, transform=ax2.get_yaxis_transform(), linespacing=0.95)
    ax2.set_yticks(ys, ordem); ax2.tick_params(axis="y", labelsize=7, labelcolor=TINTA)
    ax2.set_xlim(0.45, 0.9); ax2.set_ylim(-0.6, len(ordem) - 0.4)
    ax2.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9], [br(v, 1) for v in [0.5, 0.6, 0.7, 0.8, 0.9]])
    ax2.set_xlabel("índice de Gini dos pontos por atleta")
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Gini por equipe e recorte")
    ax2.legend(loc="lower right", ncol=1, handletextpad=0.2, borderaxespad=0.2)
    salvar(fig, "concentracao")

def perfis():
    fig = plt.figure(figsize=(LARGURA, 2.45))
    ax1 = fig.add_axes([0.15, 0.2, 0.47, 0.66])
    ax2 = fig.add_axes([0.765, 0.2, 0.22, 0.66])
    A = N["A"]
    nomes = ["Nível", "Livre", "Costas", "Peito", "Borb.", "Medley", "Distância", "Versatil."]
    gs = sorted(A["grupos"], key=lambda g: -g["zc"][0])
    Z = np.array([g["zc"] for g in gs])
    cmap = LinearSegmentedColormap.from_list("az", ["#C25A1A", "#F6C9A8", "#FFFFFF", "#B9D6F5", "#1D5FAE"])
    lim = 1.6
    ax1.imshow(Z, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            v = Z[i, j]
            ax1.text(j, i, br(v, 1).replace("-", "−"), ha="center", va="center", fontsize=6.5,
                     color="white" if abs(v) > 1.0 else TINTA)
    ax1.set_xticks(range(len(nomes)), nomes, rotation=0, fontsize=6.6)
    ax1.set_yticks(range(len(gs)), [f"{g['nome']}\n({g['n']} atletas)" for g in gs], fontsize=6.6, color=TINTA)
    ax1.grid(False)
    for s in ax1.spines.values():
        s.set_visible(False)
    ax1.set_title("Centróide de cada grupo (desvios-padrão da média)")

    rot = [SEXO[s][0] for s in "AMF"]
    pc1 = [N[s]["pca"]["explicada"][0] * 100 for s in "AMF"]
    pc2 = [N[s]["pca"]["explicada"][1] * 100 for s in "AMF"]
    y = np.arange(3)[::-1]
    ax2.barh(y, pc1, color=NAVY, height=0.55, label="CP1")
    ax2.barh(y, pc2, left=pc1, color="#7F9CC4", height=0.55, label="CP2")
    for yi, a, b in zip(y, pc1, pc2):
        ax2.text(a / 2, yi, f"{a:.0f}%", ha="center", va="center", color="white", fontsize=6.5, fontweight="bold")
        ax2.text(a + b / 2, yi, f"{b:.0f}%", ha="center", va="center", color="white", fontsize=6.5, fontweight="bold")
        ax2.text(a + b + 1.5, yi, f"{a + b:.0f}%", ha="left", va="center", color=TINTA2, fontsize=6.5)
    ax2.set_yticks(y, rot, fontsize=7, color=TINTA)
    ax2.set_xlim(0, 60); ax2.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Variância explicada")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, handlelength=1, columnspacing=0.8)
    salvar(fig, "perfis")

concentracao()
perfis()
print("ok")

def numeros_tex():
    L = []
    def m(nome, valor):
        L.append(f"\\newcommand{{\\{nome}}}{{{valor}}}")
    for s, rot in (("A", "Amb"), ("M", "Masc"), ("F", "Fem")):
        o = N[s]
        m(f"pcUm{rot}", f"{o['pca']['explicada'][0]*100:.0f}\\%")
        m(f"pcDois{rot}", f"{o['pca']['explicada'][1]*100:.0f}\\%")
        m(f"atletas{rot}", f"{o['atletasPerfis']}")
    eq = {e["t"]: e for e in N["A"]["todasEquipes"]}
    def nm(t):
        return "".join(ch for ch in t.title() if ch.isalpha() and ch.isascii())
    for t, e in eq.items():
        m(f"gini{nm(t)}", br(e["gini"]))
        m(f"metade{nm(t)}", f"{e['metade']} de {e['n']}")
    fe = {e["t"]: e for e in N["F"]["todasEquipes"]}
    for t in ("UFSCAR", "ODONTO"):
        m(f"giniFem{nm(t)}", br(fe[t]["gini"]))
    m("resultadosInd", f"{N['A']['resultados']:,}".replace(",", "."))
    (AQUI / "numeros.tex").write_text("% gerado por figuras.py a partir de numeros.json\n" + "\n".join(L) + "\n")

numeros_tex()
