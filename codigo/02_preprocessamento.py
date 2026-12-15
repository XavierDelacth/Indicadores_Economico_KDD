"""
TP02 - Tema 11 (Indicadores Economicos) - KDD, etapas 2 a 4:
PRE-PROCESSAMENTO, TRANSFORMACAO e REDUCAO.
Entradas (../dados_brutos/): banco_mundial_bruto.csv, fmi_bruto.csv, idh_pnud.csv
Saidas (../dados_processados/): dataset principal, dataset escalado, relatorio de qualidade.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BRUTOS = ROOT / "dados_brutos"
SAIDA = ROOT / "dados_processados"
SAIDA.mkdir(parents=True, exist_ok=True)

PAISES = {"AGO": "Angola", "MOZ": "Mocambique", "NGA": "Nigeria",
          "ZAF": "Africa do Sul", "NAM": "Namibia"}
ANOS = list(range(2000, 2025))
VARS = ["pib_per_capita", "pib_per_capita_ppp", "crescimento_pib", "inflacao", "desemprego"]
LIMITE_INTERPOLACAO = 2   # maximo de anos seguidos a interpolar

# ------------------------------------------------------------------ 1. Carregar
def carregar_wb():
    df = pd.read_csv(BRUTOS / "banco_mundial_bruto.csv")
    return df[["iso3", "ano"] + VARS]

def carregar_imf():
    df = pd.read_csv(BRUTOS / "fmi_bruto.csv")
    return df[["iso3", "ano"] + VARS]

def carregar_idh():
    """Ficheiro do PNUD (HDR composite indices, time series). Colunas hdi_AAAA em formato largo."""
    df = pd.read_csv(BRUTOS / "idh_pnud.csv", encoding="latin-1")
    df.columns = df.columns.str.strip().str.lower()
    cols = [c for c in df.columns if c.startswith("hdi_") and c[4:].isdigit()]
    df = df[df["iso3"].isin(PAISES)]
    longo = df.melt(id_vars="iso3", value_vars=cols, var_name="ano", value_name="idh")
    longo["ano"] = longo["ano"].str[4:].astype(int)
    return longo

# ------------------------------------------------------------------ 2. Integrar
def integrar(wb, imf, idh):
    # chave comum = (iso3, ano); esqueleto completo para os buracos ficarem visiveis
    grelha = pd.MultiIndex.from_product([list(PAISES), ANOS], names=["iso3", "ano"]).to_frame(index=False)
    for d in (wb, imf, idh):
        d["ano"] = pd.to_numeric(d["ano"], errors="coerce").astype("Int64")
    base = (grelha.merge(wb, on=["iso3", "ano"], how="left")
                  .merge(imf, on=["iso3", "ano"], how="left", suffixes=("", "_imf"))
                  .merge(idh, on=["iso3", "ano"], how="left"))
    base["pais"] = base["iso3"].map(PAISES)
    return base.sort_values(["iso3", "ano"]).reset_index(drop=True)

# ------------------------------------------------------------------ 3. Limpar
def limpar(base):
    for v in VARS + [v + "_imf" for v in VARS] + ["idh"]:
        base[v] = pd.to_numeric(base[v], errors="coerce")
    base = base.drop_duplicates(subset=["iso3", "ano"])
    # taxas de desemprego e IDH fora de intervalos plausiveis -> em falta
    for v in ["desemprego", "desemprego_imf"]:
        base.loc[~base[v].between(0, 100), v] = np.nan
    base.loc[~base["idh"].between(0, 1), "idh"] = np.nan
    # PIB e PPP tem de ser positivos para a transformacao logaritmica
    for v in ["pib_per_capita", "pib_per_capita_imf",
              "pib_per_capita_ppp", "pib_per_capita_ppp_imf"]:
        base.loc[base[v] <= 0, v] = np.nan
    # NAO se removem outliers de inflacao: sao reais (ex.: hiperinflacao em Angola nos anos 2000)
    return base

# ------------------------------------------------------------------ 4. Valores em falta
def preencher(base):
    for v in VARS:
        # 4.1 preencher com o FMI onde o Banco Mundial nao tem valor
        fonte = np.where(base[v].notna(), "BM", np.where(base[v + "_imf"].notna(), "FMI", None))
        base[v] = base[v].fillna(base[v + "_imf"])
        # 4.2 interpolacao linear so entre anos conhecidos (sem extrapolar nas pontas)
        antes = base[v].notna()
        base[v] = base.groupby("iso3")[v].transform(
            lambda s: s.interpolate(method="linear", limit=LIMITE_INTERPOLACAO, limit_area="inside"))
        fonte = np.where(base[v].notna() & ~antes, "interpolado", fonte)
        base[v + "_fonte"] = fonte
    antes = base["idh"].notna()
    base["idh"] = base.groupby("iso3")["idh"].transform(
        lambda s: s.interpolate(method="linear", limit=LIMITE_INTERPOLACAO, limit_area="inside"))
    base["idh_fonte"] = np.where(base["idh"].isna(), None, np.where(antes, "PNUD", "interpolado"))
    return base

# ------------------------------------------------------------------ 5. Transformar
PERFIL = {"AGO": "Exportador de petroleo", "NGA": "Exportador de petroleo",
          "MOZ": "Outras economias", "ZAF": "Outras economias", "NAM": "Outras economias"}

def transformar(base):
    base["decada"] = (base["ano"] // 10 * 10).astype(int).astype(str) + "s"
    base["perfil"] = base["iso3"].map(PERFIL)
    base["pib_pc_var_pct"] = base.groupby("iso3")["pib_per_capita"].pct_change(fill_method=None) * 100
    base["recessao"] = (base["crescimento_pib"] < 0).astype("Int64").where(base["crescimento_pib"].notna())
    # log com sinal para domar a inflacao extrema (ver anos 2000-2003 em Angola)
    base["inflacao_log"] = np.sign(base["inflacao"]) * np.log1p(base["inflacao"].abs())
    base["log_pib_per_capita"] = np.log(base["pib_per_capita"].where(base["pib_per_capita"] > 0))
    return base

# ------------------------------------------------------------------ 6. Reduzir
def reduzir(base):
    colunas = (["pais", "iso3", "ano", "decada", "perfil"] + VARS +
               ["idh", "pib_pc_var_pct", "recessao", "inflacao_log", "log_pib_per_capita"] +
               [v + "_fonte" for v in VARS] + ["idh_fonte"])
    return base[colunas]            # remove as colunas *_imf auxiliares

def escalar(df):
    """Z-score para clustering/PCA. So linhas completas."""
    cols = ["log_pib_per_capita", "crescimento_pib", "inflacao_log", "desemprego"]
    d = df.dropna(subset=cols).copy()
    for c in cols:
        d[c + "_z"] = (d[c] - d[c].mean()) / d[c].std(ddof=0)
    return d[["pais", "iso3", "ano"] + [c + "_z" for c in cols]]

# ------------------------------------------------------------------ 7. Qualidade
def relatorio(df):
    linhas = []
    for v in VARS + ["idh"]:
        f = df[v + "_fonte"].value_counts(dropna=False)
        linhas.append({"variavel": v, "total_linhas": len(df),
                       "em_falta_no_fim": int(df[v].isna().sum()),
                       "do_BM_ou_PNUD": int(f.get("BM", 0) + f.get("PNUD", 0)),
                       "do_FMI": int(f.get("FMI", 0)),
                       "interpolados": int(f.get("interpolado", 0))})
    return pd.DataFrame(linhas)

if __name__ == "__main__":
    base = integrar(carregar_wb(), carregar_imf(), carregar_idh())
    base = limpar(base)
    base = preencher(base)
    base = transformar(base)
    final = reduzir(base)
    assert not final.duplicated(["iso3", "ano"]).any(), "chaves duplicadas"
    assert len(final) == len(PAISES) * len(ANOS), "numero de linhas inesperado"
    final.to_csv(SAIDA / "dados_economicos_preprocessados.csv", index=False)
    escalar(final).to_csv(SAIDA / "dados_economicos_escalados.csv", index=False)
    rel = relatorio(final)
    rel.to_csv(SAIDA / "relatorio_qualidade.csv", index=False)
    print(rel.to_string(index=False))
    print("Linhas:", len(final), "| Colunas:", final.shape[1])
