# TP02 – Tema 11: Indicadores Económicos

Pré-processamento (metodologia **KDD**) e análise exploratória de **PIB, inflação, desemprego e IDH** para **Angola + 4 países de comparação**, entre **2000 e 2024**.

> **Resultado:** 3 fontes integradas, 125 registos, 0 valores em falta nas seis variáveis finais e 15 perguntas respondidas com gráficos.

---

## Comece aqui

| Se quer... | Abra |
|---|---|
| Ver as 15 respostas prontas a imprimir | `respostas_EDA.pdf` |
| Apresentar ao professor (6 slides essenciais) | `apresentacao_essencial.pptx` |
| Ver o código e os gráficos executados | `notebooks/03_eda.ipynb` |
| Entregar o dataset processado | `dados_processados/dados_economicos_preprocessados.csv` |
| Entender fontes, limpeza e conclusões | `relatorio.md` |
| Ver decisões e estado do trabalho | `00_CONTEXTO_COMPLETO.md` |

**Países:** Angola (`AGO`, foco), Moçambique (`MOZ`), Nigéria (`NGA`), África do Sul (`ZAF`) e Namíbia (`NAM`).  
**Chave de integração:** `iso3` + `ano` — nunca o nome do país.  
**Granularidade:** anual; **período:** 2000–2024 (25 anos × 5 países = 125 linhas).

---

## Estrutura do projeto

```text
tp02_tema11/
├── README.md                       ← este ficheiro
├── 00_CONTEXTO_COMPLETO.md         decisões, checklist e estado final
├── 01_enunciado_resumo.md          o que o enunciado pede
├── 02_fontes_e_indicadores.md      APIs, códigos e notas sobre o IDH/FMI
├── 03_plano_preprocessamento_KDD.md  regras de limpeza e saídas
├── 04_perguntas_eda_adaptadas.md   as 15 perguntas e as adaptações
│
├── codigo/
│   ├── 01_recolha.py               Banco Mundial + FMI + download do IDH
│   ├── 02_preprocessamento.py      integração, limpeza, transformação, redução
│   ├── 03_eda.py                   as 15 visualizações (gera também o notebook)
│   ├── 04_criar_pptx.py            gera apresentacao_essencial.pptx
│   └── 05_respostas_pdf.py         gera respostas_EDA.pdf
│
├── dados_brutos/
│   ├── banco_mundial_bruto.csv
│   ├── fmi_bruto.csv
│   ├── idh_pnud.csv                HDR 2026 (até 2025)
│   └── imf_api_respostas/          fallback oficial do FMI (JSON)
│
├── dados_processados/
│   ├── dados_economicos_preprocessados.csv   ← dataset principal (125 × 21)
│   ├── dados_economicos_escalados.csv        ← 4 z-scores para clustering/PCA
│   └── relatorio_qualidade.csv               ← proveniência e nulos
│
├── figuras/                         17 PNG (15 perguntas + extras)
├── notebooks/03_eda.ipynb            notebook executado, sem erros
├── relatorio.md                     relatório curto
├── apresentacao.md                  slides Marp (10 min, com tempos)
├── apresentacao_essencial.pptx      PowerPoint de 6 slides com notas
├── respostas_EDA.pdf                16 páginas: 15 perguntas respondidas
└── requirements.txt
```

---

## Como reproduzir

Os comandos funcionam a partir da raiz do projeto (os caminhos nos scripts são absolutos).

```bash
pip install -r requirements.txt

python codigo/01_recolha.py           # recolhe/atualiza os 3 ficheiros brutos
python codigo/02_preprocessamento.py  # gera os 3 ficheiros processados
python codigo/03_eda.py               # gera figuras/ e imprime os resultados

# opcional: voltar a executar o notebook
python -m nbconvert --to notebook --execute notebooks/03_eda.ipynb --inplace

# opcional: regerar apresentação e PDF
python codigo/04_criar_pptx.py
python codigo/05_respostas_pdf.py
```

**Requisitos mínimos:** Python 3.10+, `pandas`, `numpy`, `requests`, `matplotlib`, `seaborn`, `scipy`, `scikit-learn`, `fpdf2` e `Pillow`. Ver `requirements.txt`.

---

## Fontes e decisões principais

| Fonte | Papel | Nota |
|---|---|---|
| Banco Mundial (API) | base principal: PIB pc, PPP, crescimento, inflação, desemprego | séries completas para os 5 países |
| FMI (DataMapper) | contraste e preenchimento | API bloqueia pedidos automáticos (403); o script usa JSON oficiais guardados em `dados_brutos/imf_api_respostas/` e descarta projecções 2025+ |
| PNUD (HDR 2026) | IDH anual | ficheiro descarregado automaticamente; cobre até 2025 |

- **Valores em falta:** Banco Mundial ← FMI; depois interpolação linear interna (máx. 2 anos), sem extrapolar. Cada variável tem uma coluna `*_fonte`.
- **Outliers:** a hiperinflação de Angola em 2000–2003 (325%, 153%, 109%, 98%) é real e foi **mantida**; usa-se `inflacao_log` nos gráficos.
- **Anonimização:** não necessária — dados agregados e públicos.
- **Adaptações EDA:** «continentes» → perfil económico; clusters de **país-ano**; sem decomposição sazonal (dados anuais); dendrograma adicional de país-década.

---

## Resultados-chave

- Angola: renda per capita baixa, hiperinflação inicial e 5 anos de recessão; estagnação após 2014.
- 2014→2024: todos os países perderam renda per capita (Nigéria −65%, Angola −52%).
- África do Sul: maior PIB PPP em 2024 (US$ 15,5 mil internacionais) e menor variabilidade.
- Renda × IDH: correlação forte (r ≈ 0,88), mas Angola e Nigéria abaixo do esperado.
- Curva de Phillips fraca (r ≈ −0,25); associações não implicam causalidade com apenas 25 pontos por país.

---

## Estado

Trabalho concluído com **dados reais**. Notebook executado sem erros, 17 figuras geradas e três formatos de entrega prontos: PDF de respostas, PowerPoint de 6 slides e relatório em Markdown. Para auditoria, ver `dados_processados/relatorio_qualidade.csv` e `relatorio.md`.
