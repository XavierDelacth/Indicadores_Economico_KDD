"""
TP02 - Tema 11 (Indicadores Economicos) - KDD, etapa 5: EXPLORACAO / VISUALIZACAO
Responde às 15 perguntas de 04_perguntas_eda_adaptadas.md.
Correr como script (python codigo/03_eda.py) ou dentro do notebook 03_eda.ipynb.
Guarda as figuras em figuras/ e mostra-as no notebook.
"""
# %%
# ## Preparação
# Carregamento dos dados processados e configuração gráfica. Todas as figuras
# são guardadas em `figuras/` para servir de apoio ao relatório/apresentação.
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

warnings.filterwarnings("ignore", category=FutureWarning)
try:
    ROOT = Path(__file__).resolve().parent.parent
except NameError:                      # dentro do notebook
    ROOT = Path("..").resolve()
FIG = ROOT / "figuras"
FIG.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", context="notebook")
COR = {"Angola": "#d95f02", "Mocambique": "#1b9e77", "Nigeria": "#7570b3",
       "Africa do Sul": "#e7298a", "Namibia": "#66a61e"}

df = pd.read_csv(ROOT / "dados_processados" / "dados_economicos_preprocessados.csv")
esc = pd.read_csv(ROOT / "dados_processados" / "dados_economicos_escalados.csv")
df = df.sort_values(["iso3", "ano"]).reset_index(drop=True)
print("Dataset:", df.shape, "|", df["ano"].min(), "-", df["ano"].max())

def salvar(nome):
    plt.tight_layout()
    plt.savefig(FIG / f"{nome}.png", dpi=150, bbox_inches="tight")
    plt.show()

def hp_filter(y, lam=6.25):            # filtro Hodrick-Prescott (dados anuais)
    y = np.asarray(y, dtype=float)
    n = len(y)
    D = np.diff(np.eye(n), 2, axis=0)
    return np.linalg.solve(np.eye(n) + lam * D.T @ D, y)

# %%
# ## Qualidade dos dados (figura de apoio à apresentação)
qual = pd.read_csv(ROOT / "dados_processados" / "relatorio_qualidade.csv")
fig, ax = plt.subplots(figsize=(9, 2.6))
ax.axis("off")
tab = ax.table(cellText=qual.values, colLabels=qual.columns, cellLoc="center", loc="center")
tab.auto_set_font_size(False); tab.set_fontsize(9); tab.scale(1, 1.5)
ax.set_title("Proveniência e valores em falta após pré-processamento", fontsize=11)
salvar("relatorio_qualidade")

# %%
# ## P1 – Evolução do PIB per capita
# Angola em destaque; escala logarítmica para comparar níveis muito diferentes.
fig, ax = plt.subplots(figsize=(11, 5))
for pais, g in df.groupby("pais"):
    ax.plot(g["ano"], g["pib_per_capita"], marker="o", ms=3,
            lw=2.8 if pais == "Angola" else 1.5,
            alpha=1 if pais == "Angola" else 0.75,
            color=COR[pais], label=pais)
ax.set_yscale("log")
ax.set(title="P1 – PIB per capita, 2000–2024 (escala log)",
       xlabel="Ano", ylabel="US$ correntes por pessoa (log)")
ax.legend(ncol=5, fontsize=9)
salvar("p01_pib_per_capita")

# %%
# ## P2 – Curva de Phillips (inflação log × desemprego)
# `inflacao_log` evita que os picos de Angola destruam a escala do gráfico.
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.scatterplot(data=df, x="inflacao_log", y="desemprego", hue="pais",
                palette=COR, s=55, ax=axes[0])
x, y = df["inflacao_log"], df["desemprego"]
r = stats.linregress(x, y)
gx = np.linspace(x.min(), x.max(), 100)
axes[0].plot(gx, r.intercept + r.slope * gx, "--", color="black",
             label=f"r={r.rvalue:.2f}, p={r.pvalue:.3f}")
axes[0].set(title=f"P2 – Curva de Phillips (global): r={r.rvalue:.2f}",
            xlabel="Inflação (transformação log-sinal)", ylabel="Desemprego (%)")
axes[0].legend(fontsize=8)
for pais, g in df.groupby("pais"):
    rr = stats.linregress(g["inflacao_log"], g["desemprego"])
    axes[1].scatter(g["inflacao_log"], g["desemprego"], color=COR[pais], s=45, label=pais)
    if gx.min() <= g["inflacao_log"].max():
        axes[1].plot(gx, rr.intercept + rr.slope * gx, color=COR[pais], lw=1.5)
axes[1].set(title="P2 – Ajustes por país (associação, não causalidade)",
            xlabel="Inflação (log-sinal)", ylabel="Desemprego (%)")
axes[1].legend(fontsize=8)
salvar("p02_phillips")

# %%
# ## P3 – Variação do PIB per capita em 10 anos
# Janela 2014→2024: última década completa (exclui o choque pandémico de 2020
# do ponto final, mas inclui a recuperação).
p3 = df[df["ano"].isin([2014, 2024])].pivot(index="pais", columns="ano",
                                              values="pib_per_capita")
p3["var_10anos_pct"] = (p3[2024] / p3[2014] - 1) * 100
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.barplot(x=p3["var_10anos_pct"].sort_values(), y=p3["var_10anos_pct"].sort_values().index,
            hue=p3["var_10anos_pct"].sort_values().index, palette=COR, legend=False, ax=axes[0])
axes[0].axvline(0, color="black", lw=1)
axes[0].set(title="P3 – Variação do PIB pc: 2014 → 2024",
            xlabel="Variação acumulada (%)", ylabel="")
mat = df.pivot(index="pais", columns="ano", values="pib_pc_var_pct")
sns.heatmap(mat, cmap="RdYlGn", center=0, ax=axes[1], cbar_kws={"label": "%"})
axes[1].set(title="P3 – Variação anual do PIB pc por país", xlabel="Ano", ylabel="")
salvar("p3_variacao_pib")

# %%
# ## P4 – Clusters de país-ano
# k=2..5 avaliado por inércia e silhouette;PCA 2D dos pontos country-year
X = esc[[c for c in esc.columns if c.endswith("_z")]].to_numpy()
ks, inercia, sil = range(2, 6), [], []
for k in ks:
    m = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    inercia.append(m.inertia_)
    sil.append(silhouette_score(X, m.labels_))
fig, ax1 = plt.subplots(figsize=(7, 4))
ax1.plot(ks, inercia, "o-", color="#1f77b4", label="Inércia")
ax2 = ax1.twinx()
ax2.plot(ks, sil, "s--", color="#d95f02", label="Silhouette")
ax1.set(xlabel="k", title="P4 – Escolha do número de clusters")
ax1.legend(loc="upper right"); ax2.legend(loc="lower right")
salvar("p04_clusters_k")
k = 3
modelo = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
esc["cluster"] = modelo.labels_
pcs = PCA(2, random_state=42).fit_transform(X)
esc["pc1"], esc["pc2"] = pcs[:, 0], pcs[:, 1]
fig, ax = plt.subplots(figsize=(8, 6))
sns.scatterplot(data=esc, x="pc1", y="pc2", hue="cluster", style="pais",
                palette="Set2", s=90, ax=ax)
ax.set(title=f"P4 – Clusters de país-ano (k={k}); PC1/PC2 explicam "
             f"{100*PCA(2, random_state=42).fit(X).explained_variance_ratio_.sum():.0f}%",
       xlabel="Componente 1", ylabel="Componente 2")
ax.legend(fontsize=8, bbox_to_anchor=(1.02, 1), loc="upper left")
salvar("p04_clusters_pca")

# %%
# ## P5 – Distribuição da inflação por perfil económico e país
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.violinplot(data=df, x="perfil", y="inflacao_log", cut=0, ax=axes[0])
sns.boxplot(data=df, x="perfil", y="inflacao_log", whis=1.5,
            boxprops={"alpha": .35}, ax=axes[0])
axes[0].set(title="P5 – Inflação (log-sinal) por perfil", xlabel="", ylabel="Inflação log")
sns.boxplot(data=df, x="pais", y="inflacao_log", hue="pais", palette=COR,
            legend=False, ax=axes[1])
sns.stripplot(data=df, x="pais", y="inflacao_log", color="black", alpha=.4,
              size=4, ax=axes[1])
axes[1].set(title="P5 – Inflação por país", xlabel="", ylabel="")
axes[1].tick_params(axis="x", rotation=30)
salvar("p05_inflacao_perfil")

# %%
# ## P6 – Outliers de inflação
# Hiperinflação de Angola (2000–2003) é real: assinalar, não remover.
z = (df["inflacao"] - df["inflacao"].mean()) / df["inflacao"].std()
out = df.loc[z.abs() > 3].copy()
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.boxplot(data=df, x="pais", y="inflacao", hue="pais", palette=COR,
            legend=False, ax=axes[0])
axes[0].set(title="P6 – Distribuição da inflação (%)", xlabel="", ylabel="%")
axes[0].tick_params(axis="x", rotation=30)
axes[1].scatter(df["ano"], z, color="steelblue", s=35)
axes[1].axhline(3, ls="--", color="red"); axes[1].axhline(-3, ls="--", color="red")
for _, row in out.iterrows():
    axes[1].annotate(f"{row['pais'][:3]} {int(row['ano'])}",
                     (row["ano"], (row["inflacao"] - df["inflacao"].mean()) / df["inflacao"].std()),
                     fontsize=8, xytext=(4, 4), textcoords="offset points")
axes[1].set(title=f"P6 – Z-score (|z|>3: {len(out)} observações)",
            xlabel="Ano", ylabel="z-score da inflação")
salvar("p06_outliers")

# %%
# ## P7 – Tendência do crescimento (média móvel e filtro HP)
# Dados anuais não têm sazonalidade; a decomposição sazonal não se aplica.
media_paises = df.groupby("ano")["crescimento_pib"].mean()
mm = media_paises.rolling(5, center=True, min_periods=3).mean()
hp = pd.Series(hp_filter(media_paises.to_numpy()), index=media_paises.index)
fig, ax = plt.subplots(figsize=(11, 5))
for pais, g in df.groupby("pais"):
    ax.plot(g["ano"], g["crescimento_pib"], color=COR[pais], alpha=.35, lw=1)
ax.plot(media_paises.index, media_paises, color="black", lw=2.5, label="Média dos 5 países")
ax.plot(mm.index, mm, color="#d95f02", lw=2, ls="--", label="Média móvel (5 anos)")
ax.plot(hp.index, hp, color="#1b9e77", lw=2.5, label="Tendência HP (λ=6,25)")
ax.axhline(0, color="grey", lw=1)
ax.set(title="P7 – Crescimento real do PIB e tendência (sem sazonalidade)",
       xlabel="Ano", ylabel="Crescimento (%)")
ax.legend(fontsize=9)
salvar("p07_tendencia_crescimento")

# %%
# ## P8 – Estabilidade macroeconómica
estab = df.groupby("pais").agg(dp_cresc=("crescimento_pib", "std"),
                               dp_infl=("inflacao", "std"),
                               cv_infl=("inflacao", lambda s: s.std() / abs(s.mean())))
fig, axes = plt.subplots(1, 3, figsize=(14, 4), sharey=False)
for ax, col, tit in zip(axes, ["dp_cresc", "dp_infl", "cv_infl"],
                        ["σ crescimento (%)", "σ inflação (p.p.)", "CV da inflação"]):
    s = estab[col].sort_values()
    ax.barh(s.index, s.values, color=[COR[p] for p in s.index])
    ax.set(title=f"P8 – {tit}", xlabel=tit)
    ax.tick_params(axis="y", rotation=25)
salvar("p08_estabilidade")

# %%
# ## P9 – PIB e IDH
d9 = df.dropna(subset=["idh", "log_pib_per_capita"])
fig, ax = plt.subplots(figsize=(8, 6))
for pais, g in d9.groupby("pais"):
    ax.scatter(g["log_pib_per_capita"], g["idh"], color=COR[pais], s=55, label=pais)
rr = stats.linregress(d9["log_pib_per_capita"], d9["idh"])
gx = np.linspace(d9["log_pib_per_capita"].min(), d9["log_pib_per_capita"].max(), 50)
ax.plot(gx, rr.intercept + rr.slope * gx, "k--",
        label=f"r={rr.rvalue:.2f}, R²={rr.rvalue**2:.2f}")
ax.set(title="P9 – Renda (log) e IDH, 2000–2024 (125 pontos)",
       xlabel="log PIB per capita (US$ correntes)", ylabel="IDH")
ax.legend(fontsize=8)
salvar("p09_pib_idh")

# %%
# ## P10 – Recessões e expansões
fig, axes = plt.subplots(5, 1, figsize=(11, 12), sharex=True)
for ax, (pais, g) in zip(axes, df.groupby("pais")):
    ax.fill_between(g["ano"], g["crescimento_pib"], 0,
                    where=(g["crescimento_pib"] < 0), color="#d95f02", alpha=.45)
    ax.fill_between(g["ano"], g["crescimento_pib"], 0,
                    where=(g["crescimento_pib"] >= 0), color="#1b9e77", alpha=.35)
    ax.plot(g["ano"], g["crescimento_pib"], color=COR[pais], marker="o", ms=3)
    ax.axhline(0, color="black", lw=.8)
    ax.set(ylabel="%", title=pais)
axes[-1].set(xlabel="Ano", xticks=range(2000, 2025, 2))
fig.suptitle("P10 – Laranja: recessão; verde: expansão", y=1.005)
salvar("p10_recessoes")

# %%
# ## P11 – Resposta do desemprego a choques de inflação
# Correlação cruzada: corr(inflação_t, desemprego_{t+lag}); lags negativos
# antecedem a inflação. 25 pontos por país => interpretação cautelosa.
lags = range(-3, 4)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for pais, g in df.groupby("pais"):
    rs = [g["inflacao"].corr(g["desemprego"].shift(-lag)) for lag in lags]
    axes[0].plot(list(lags), rs, "o-", label=pais, color=COR[pais])
axes[0].axhline(0, color="black", lw=1)
axes[0].set(title="P11 – Correlação cruzada (lag positivo = desemprego depois)",
            xlabel="Lag (anos)", ylabel="Correlação")
axes[0].legend(fontsize=8)
a = df[df["iso3"] == "AGO"]
axes[1].scatter(a["desemprego"], a["desemprego"].shift(-1), c=a["inflacao_log"],
                cmap="YlOrRd", s=90, edgecolor="k")
axes[1].set(title="P11 – Lag plot do desemprego (Angola)",
            xlabel="Desemprego_t (%)", ylabel="Desemprego_{t+1} (%)")
plt.colorbar(axes[1].collections[0], ax=axes[1], label="Inflação log")
salvar("p11_cross_corr")

# %%
# ## P12 – Ranking por PIB per capita PPP
ultimo = df[df["ano"] == 2024].set_index("pais")["pib_per_capita_ppp"]
media = df.groupby("pais")["pib_per_capita_ppp"].mean()
p12 = pd.DataFrame({"2024": ultimo, "média 2000–2024": media}).sort_values("2024")
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
p12["2024"].plot.barh(ax=axes[0], color=[COR[p] for p in p12.index])
axes[0].set(title="P12 – PPP por pessoa em 2024", xlabel="US$ internacionais")
p12["média 2000–2024"].plot.barh(ax=axes[1], color=[COR[p] for p in p12.index])
axes[1].set(title="P12 – Média 2000–2024", xlabel="US$ internacionais")
salvar("p12_rank_ppp")

# %%
# ## P13 – Matriz de correlação
cols = ["pib_per_capita", "crescimento_pib", "inflacao_log", "desemprego", "idh"]
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
for ax, met, sub, tit in [
    (axes[0], "pearson", df, "Pearson (todos)"),
    (axes[1], "spearman", df, "Spearman (todos)"),
    (axes[2], "spearman", df[df["iso3"] == "AGO"], "Spearman (Angola)"),
]:
    sns.heatmap(sub[cols].corr(method=met), annot=True, fmt=".2f", cmap="coolwarm",
                center=0, vmin=-1, vmax=1, ax=ax, cbar=False)
    ax.set_title(f"P13 – {tit}")
    ax.tick_params(axis="x", rotation=45)
salvar("p13_correlacoes")

# %%
# ## P14 – Semelhanças entre países (dendrogramas Ward)
zcols = [c for c in esc.columns if c.endswith("_z")]
perfil_pais = esc.groupby("pais")[zcols].mean()
esc["decada"] = (esc["ano"] // 10 * 10).astype(str) + "s"
perfil_pd = esc.groupby(["pais", "decada"])[zcols].mean()
fig, axes = plt.subplots(2, 1, figsize=(12, 8))
dendrogram(linkage(perfil_pais, method="ward"), labels=perfil_pais.index, ax=axes[0])
axes[0].set(title="P14 – Dendrograma dos 5 países (perfil médio padronizado)", ylabel="Distância")
rotulos = [f"{p[:3]}-{d}" for p, d in perfil_pd.index]
dendrogram(linkage(perfil_pd, method="ward"), labels=rotulos, ax=axes[1],
           leaf_rotation=90, leaf_font_size=8)
axes[1].set(title="P14 – Dendrograma país-década (15 folhas)", ylabel="Distância")
salvar("p14_dendrogramas")

# %%
# ## P15 – Médias por década
# 2020s contém apenas 2020–2024 (5 anos); 2000s e 2010s têm 10 anos cada.
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, var, tit in zip(axes, ["crescimento_pib", "inflacao_log", "desemprego"],
                        ["Crescimento real (%)", "Inflação (log-sinal)", "Desemprego (%)"]):
    sns.barplot(data=df, x="decada", y=var, hue="pais", palette=COR, ax=ax, errorbar=None)
    ax.set(title=f"P15 – {tit}", xlabel="Década", ylabel="")
    ax.legend_.remove() if ax.legend_ is not None else None
axes[0].legend(title="País", bbox_to_anchor=(1.02, 1.15), loc="upper left", fontsize=8)
salvar("p15_decadas")

# %%
# ## Síntese
# 1) Angola destaca-se pelo nível de renda e pela hiperinflação inicial, já
#    convergida para um dígito na década de 2020. 2) A Curva de Phillips é fraca
#    nesta amostra; os choques de preços não explicam o desemprego de forma
#    consistente. 3) O IDH acompanha o log da renda, mas com trajetórias próprias.
# 4) Os clusters país-ano e os dendrogramas agrupam sobretudo os exportadores
#    de petróleo. 5) A década de 2020 é incompleta e inclui o choque COVID-19.
print("Figuras guardadas em:", FIG)
