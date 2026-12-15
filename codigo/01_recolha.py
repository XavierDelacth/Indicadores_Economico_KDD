"""
TP02 - Tema 11 (Indicadores Economicos) - KDD, etapa 1: SELECAO / RECOLHA
Descarrega Banco Mundial, FMI (DataMapper) e PNUD (IDH) para ../dados_brutos/.
Correr no computador com internet: python codigo/01_recolha.py
(independentemente da pasta actual, porque os caminhos sao absolutos).

Se o FMI bloquear pedidos automaticos (403), o script usa as respostas JSON
guardadas em dados_brutos/imf_api_respostas/<INDICADOR>.json (obtidas no portal
oficial do DataMapper). Nenhum valor e inventado: apenas se filtram pais/ano.
"""
import json
import time
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent.parent
BRUTOS = ROOT / "dados_brutos"
CACHE_IMF = BRUTOS / "imf_api_respostas"
BRUTOS.mkdir(parents=True, exist_ok=True)

PAISES_ISO3 = ["AGO", "MOZ", "NGA", "ZAF", "NAM"]
ANO_INI, ANO_FIM = 2000, 2024

SESSAO = requests.Session()
SESSAO.headers.update({
    "User-Agent": "Mozilla/5.0 (compatible; TP02-Indicadores-Economicos/1.0)",
    "Accept": "application/json,text/csv,*/*",
})
SESSAO.mount("https://", HTTPAdapter(max_retries=Retry(
    total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))

# --- Banco Mundial -----------------------------------------------------------
WB_INDICADORES = {
    "NY.GDP.PCAP.CD": "pib_per_capita",
    "NY.GDP.PCAP.PP.CD": "pib_per_capita_ppp",
    "NY.GDP.MKTP.KD.ZG": "crescimento_pib",
    "FP.CPI.TOTL.ZG": "inflacao",
    "SL.UEM.TOTL.ZS": "desemprego",
}

def baixar_wb(codigo, nome):
    url = f"https://api.worldbank.org/v2/country/{';'.join(PAISES_ISO3)}/indicator/{codigo}"
    r = SESSAO.get(url, params={"date": f"{ANO_INI}:{ANO_FIM}", "format": "json",
                                "per_page": 1000}, timeout=60)
    r.raise_for_status()
    dados = r.json()[1]
    return pd.DataFrame([
        {"iso3": d["countryiso3code"], "ano": int(d["date"]), nome: d["value"]}
        for d in dados
        if d.get("countryiso3code") in PAISES_ISO3 and ANO_INI <= int(d["date"]) <= ANO_FIM
    ])

def recolher_wb():
    wb = None
    for cod, nome in WB_INDICADORES.items():
        t = baixar_wb(cod, nome)
        wb = t if wb is None else wb.merge(t, on=["iso3", "ano"], how="outer")
    wb = wb.sort_values(["iso3", "ano"]).reset_index(drop=True)
    wb.to_csv(BRUTOS / "banco_mundial_bruto.csv", index=False)
    print("Banco Mundial:", wb.shape)

# --- FMI (DataMapper API) ----------------------------------------------------
IMF_INDICADORES = {
    "NGDPDPC": "pib_per_capita",
    "PPPPC": "pib_per_capita_ppp",
    "NGDP_RPCH": "crescimento_pib",
    "PCPIPCH": "inflacao",
    "LUR": "desemprego",
}

def resposta_imf(codigo):
    """Tenta a API; em caso de bloqueio usa o JSON official guardado localmente."""
    url = f"https://www.imf.org/external/datamapper/api/v1/{codigo}"
    try:
        r = SESSAO.get(url, timeout=60)
        r.raise_for_status()
        return r.json(), "API FMI"
    except (requests.RequestException, ValueError) as exc:
        ficheiro = CACHE_IMF / f"{codigo}.json"
        if not ficheiro.exists():
            raise RuntimeError(f"FMI indisponivel e sem cache local para {codigo}: {exc}") from exc
        print(f"  FMI {codigo}: API falhou ({type(exc).__name__}); usando cache oficial local")
        return json.loads(ficheiro.read_text(encoding="utf-8")), "cache FMI"

def baixar_imf(codigo, nome):
    payload, origem = resposta_imf(codigo)
    # O endpoint ignora por vezes o filtro de pais no path: filtrar explicitamente.
    valores = payload["values"][codigo]
    linhas = [
        {"iso3": iso, "ano": int(a), nome: v}
        for iso, serie in valores.items() if iso in PAISES_ISO3
        for a, v in serie.items()
        if str(a).isdigit() and ANO_INI <= int(a) <= ANO_FIM  # exclui projeccoes 2025+
    ]
    print(f"  {codigo}: {origem}, {len(linhas)} observacoes")
    return pd.DataFrame(linhas)

def recolher_imf():
    imf = None
    for cod, nome in IMF_INDICADORES.items():
        t = baixar_imf(cod, nome)
        imf = t if imf is None else imf.merge(t, on=["iso3", "ano"], how="outer")
        time.sleep(1)
    imf = imf.sort_values(["iso3", "ano"]).reset_index(drop=True)
    imf.to_csv(BRUTOS / "fmi_bruto.csv", index=False)
    print("FMI:", imf.shape)

# --- PNUD / IDH --------------------------------------------------------------
URL_IDH = ("https://hdr.undp.org/sites/default/files/2026_HDR/"
           "HDR26_Composite_indices_complete_time_series.csv")

def recolher_idh():
    destino = BRUTOS / "idh_pnud.csv"
    try:
        r = SESSAO.get(URL_IDH, timeout=120)
        r.raise_for_status()
        destino.write_bytes(r.content)
        print("IDH PNUD:", len(r.content), "bytes (download)")
    except requests.RequestException as exc:
        if not destino.exists():
            raise RuntimeError(f"IDH indisponivel e sem ficheiro local: {exc}") from exc
        print("IDH PNUD: download falhou; usando ficheiro local ja guardado")

if __name__ == "__main__":
    recolher_wb()
    recolher_imf()
    recolher_idh()
