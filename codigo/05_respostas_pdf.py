"""
Gera respostas_EDA.pdf: as 15 perguntas de EDA respondidas, uma por pagina,
com as figuras correspondentes. Usa fpdf2 (pip install fpdf2).
"""
from pathlib import Path

from fpdf import FPDF
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figuras"
SAIDA = ROOT / "respostas_EDA.pdf"

NAVY = (21, 42, 74)
LARANJA = (217, 95, 2)
CINZA = (90, 103, 117)
CLARO = (242, 246, 250)

PERGUNTAS = [
    (1, "Como evoluiu o PIB per capita de cada pais entre 2000 e 2024?",
     "Evolucao do PIB per capita",
     ["Angola comecou em USD 564 (2000), cresceu rapido na decada de 2000 e estagnou depois de 2014.",
      "Na janela 2014->2024 todos perderam renda per capita: Nigeria -65%, Angola -52%, Namibia -16%,",
      "Africa do Sul -9% e Mocambique -6%. Escala log para comparar niveis diferentes."],
     ["p01_pib_per_capita.png"]),
    (2, "Ha relacao entre inflacao e desemprego (Curva de Phillips)?",
     "Curva de Phillips",
     ["Regressao global usando inflacao_log: r = -0,25 (associacao fraca e negativa).",
      "Os ajustes por pais tem direcoes muito diferentes; nao ha evidencia de um trade-off estavel.",
      "Trata-se de associacao descritiva: com 25 pontos por pais nao se afirma causalidade."],
     ["p02_phillips.png"]),
    (3, "Que pais teve maior variacao percentual do PIB per capita em 10 anos?",
     "Variacao em 10 anos (2014->2024)",
     ["Janela escolhida: ultima decada completa, terminando em 2024.",
      "Variacao acumulada: Nigeria -64,9%; Angola -51,8%; Namibia -16,3%; Africa do Sul -8,6%;",
      "Mocambique -5,8%. O heatmap mostra quedas em 2015-2016 e o choque de 2020."],
     ["p3_variacao_pib.png"]),
    (4, "Existem clusters economicos de pais-ano?",
     "Clusters de pais-ano (k-means + PCA)",
     ["Pontos = pais-ano, com 4 z-scores (PIB log, crescimento, inflacao log, desemprego).",
      "Silhouette: k=2 0,398; k=3 0,370; k=4 0,397; k=5 0,373. k=3 mantido para dar detalhe.",
      "A PCA 2D separa sobretudo por nivel de renda e estabilidade, nao por pais isolado."],
     ["p04_clusters_k.png", "p04_clusters_pca.png"]),
    (5, "Como se distribui a inflacao por perfil economico?",
     "Inflacao por perfil (adaptacao de continentes)",
     ["Adaptacao: todos os paises sao africanos, logo 'continente' passou a 'perfil economico'.",
      "Mediana de inflacao_log: exportadores de petroleo 2,70; outras economias 1,91.",
      " Angola tem a distribuicao mais dispersa e a cauda longa da hiperinflacao inicial."],
     ["p05_inflacao_perfil.png"]),
    (6, "Existem outliers macroeconomicos (hiperinflacao)?",
     "Outliers de inflacao",
     ["Z-score global |z| > 3 encontrou 4 observacoes, todas de Angola em 2000-2003:",
      "325%, 153%, 109% e 98%. Sao episodios reais de hiperinflacao, nao erros de digitacao.",
      "Nao foram removidos; usa-se inflacao_log e discute-se o caso na defesa."],
     ["p06_outliers.png"]),
    (7, "Qual a tendencia do crescimento medio anual do PIB?",
     "Tendencia do crescimento",
     ["Crescimento medio por decada: 6,4% (2000s), 3,4% (2010s) e 1,4% (2020s).",
      "Media movel de 5 anos e filtro HP (lambda = 6,25) confirmam abrandamento apos 2014",
      "e quebra em 2020. Dados anuais nao tem sazonalidade: nao se aplica decomposicao sazonal."],
     ["p07_tendencia_crescimento.png"]),
    (8, "Que pais e mais estavel (menor variancia)?",
     "Estabilidade macroeconomica",
     ["Desvio-padrao do crescimento: ZAF 2,5; MOZ 3,1; NAM 3,7; NGA 4,1; AGO 5,2.",
      "Desvio-padrao da inflacao: ZAF 2,1; NAM 2,6; MOZ 4,9; NGA 5,9; AGO 68,6.",
      "Africa do Sul e a mais estavel; Angola e a menos estavel, sobretudo por causa dos anos 2000."],
     ["p08_estabilidade.png"]),
    (9, "Relacao entre PIB e IDH?",
     "PIB per capita e IDH",
     ["Regressao log(PIB per capita) ~ IDH: r = 0,88, R2 = 0,78 (associacao forte e positiva).",
      "Maior renda tende a acompanhar maior IDH, mas Angola e Nigeria ficam abaixo da reta ajustada.",
      "Ou seja, o desenvolvimento humano e menor do que a renda sugeriria."],
     ["p09_pib_idh.png"]),
    (10, "Que periodos sao de recessao ou expansao?",
     "Recessoes e expansoes",
     ["Anos com crescimento real negativo: Angola 5; Namibia 3; Nigeria 2; Africa do Sul 2;",
      "Mocambique 1. As linhas temporal mostram os choques de 2009 e 2020 e recuperacoes desiguais.",
      "Verde = expansao; laranja = recessao."],
     ["p10_recessoes.png"]),
    (11, "Como o desemprego reage a choques de inflacao?",
     "Correlacao cruzada e lag plot",
     ["Correlacao cruzada corr(inflacao_t, desemprego_{t+lag}) fica entre -0,31 e +0,20.",
      "O padrao e fraco e nao mostra defasagem consistente; o lag plot de Angola tambem e irregular.",
      "Interpretacao cautelosa: 25 pontos por pais e nenhuma afirmacao de causalidade."],
     ["p11_cross_corr.png"]),
    (12, "Qual o ranking por PIB per capita PPP?",
     "Ranking PPP",
     ["Em 2024 (USD internacionais): Africa do Sul 15.479; Namibia 11.698; Angola 9.964;",
      "Nigeria 9.100; Mocambique 1.708. A media de 2000-2024 confirma a mesma ordem geral.",
      "Mocambique e o caso mais baixo, menos de um sexto do valor da Africa do Sul."],
     ["p12_rank_ppp.png"]),
    (13, "Como se correlacionam as variaveis?",
     "Matriz de correlacao",
     ["Spearman (todos os paises): PIB PPP ~ IDH 0,96; PIB ~ IDH 0,89; desemprego ~ IDH 0,84.",
      "Crescimento ~ desemprego -0,48 e crescimento ~ IDH -0,54; inflacao_log ~ desemprego -0,42.",
      "Em Angola as correlacoes mudam: amostra pequena e estrutura economica diferente."],
     ["p13_correlacoes.png"]),
    (14, "Que paises tem padroes semelhantes?",
     "Dendrogramas Ward (adaptacao)",
     ["Foram feitos dois dendrogramas: 5 paises e 15 combinacoes pais-decada (mais substancia).",
      "Os perfis medio z-score aproximam pares com comportamento semelhante;",
      "os exportadores de petroleo (Angola e Nigeria) tendem a ficar mais proximos."],
     ["p14_dendrogramas.png"]),
    (15, "Como mudam as medias por decada?",
     "Medias por decada",
     ["Crescimento: 6,4% (2000s) -> 3,4% (2010s) -> 1,4% (2020s).",
      "Desemprego: 13,5% -> 14,1% -> 15,5%; IDH: 0,50 -> 0,58 -> 0,62.",
      "Atencao: a decada de 2020 tem apenas 2020-2024 e inclui o efeito COVID-19."],
     ["p15_decadas.png"]),
]

pdf = FPDF(orientation="L", unit="mm", format="A4")
pdf.set_auto_page_break(False)
pdf.set_title("TP02 - Tema 11 - Respostas da EDA")
pdf.set_author("TP02 - Mineracao de Dados")

def imagem_ajustada(caminho, x, y, w, h):
    iw, ih = Image.open(caminho).size
    escala = min(w / iw, h / ih)
    nw, nh = iw * escala, ih * escala
    pdf.image(str(caminho), x + (w - nw) / 2, y + (h - nh) / 2, nw, nh)

def cabecalho(numero, pergunta, titulo):
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 297, 25, "F")
    pdf.set_fill_color(*LARANJA)
    pdf.rect(0, 25, 297, 1.5, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(13, 5)
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 8, f"P{numero} - {titulo}")
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(13, 15)
    pdf.cell(0, 6, pergunta)
    pdf.set_text_color(*NAVY)

def rodape():
    pdf.set_text_color(*CINZA)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_xy(13, 203)
    pdf.cell(0, 5, "TP02 - Tema 11 | Indicadores Economicos | KDD | 2000-2024")
    pdf.set_xy(270, 203)
    pdf.cell(0, 5, f"{pdf.page_no()}", align="R")
    pdf.set_text_color(*NAVY)

# --- Capa -------------------------------------------------------------------
pdf.add_page()
pdf.set_fill_color(*NAVY)
pdf.rect(0, 0, 297, 210, "F")
pdf.set_fill_color(*LARANJA)
pdf.rect(0, 72, 297, 2, "F")
pdf.set_text_color(255, 255, 255)
pdf.set_xy(22, 28)
pdf.set_font("Helvetica", "B", 14)
pdf.cell(0, 8, "TP02 - Tema 11 - Mineracao de Dados")
pdf.set_xy(22, 45)
pdf.set_font("Helvetica", "B", 32)
pdf.cell(0, 18, "Respostas da Analise Exploratoria")
pdf.set_xy(22, 84)
pdf.set_font("Helvetica", "", 15)
pdf.cell(0, 10, "15 perguntas | 15 respostas | Angola + 4 paises | 2000-2024")
pdf.set_xy(22, 103)
pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(250, 6,
               "Dataset processado: 125 linhas (5 paises x 25 anos), sem valores em falta nas seis variaveis. "
               "Fontes: Banco Mundial, FMI e PNUD (HDR 2026). Metodologia: KDD.")
pdf.set_fill_color(34, 61, 99)
pdf.rect(22, 140, 253, 42, "F")
pdf.set_xy(30, 147)
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 6, "COMO USAR ESTE DOCUMENTO")
pdf.set_xy(30, 157)
pdf.set_font("Helvetica", "", 10.5)
pdf.multi_cell(235, 5.5,
               "Cada pagina seguinte responde a uma pergunta, com o grafico correspondente. "
               "Os numeros foram calculados a partir de dados_processados/dados_economicos_preprocessados.csv. "
               "As figuras foram geradas por codigo/03_eda.py e estao tambem em figuras/.")

# --- Uma pagina por pergunta -------------------------------------------------
for numero, pergunta, titulo, linhas, figs in PERGUNTAS:
    pdf.add_page()
    cabecalho(numero, pergunta, titulo)
    pdf.set_xy(13, 33)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 6, "Resposta")
    pdf.set_xy(13, 40)
    pdf.set_font("Helvetica", "", 10)
    for linha in linhas:
        pdf.multi_cell(271, 5.2, "- " + linha)
    topo = max(pdf.get_y() + 3, 82)
    altura = 210 - topo - 10
    if len(figs) == 1:
        imagem_ajustada(FIG / figs[0], 13, topo, 271, altura)
    else:
        largura = (271 - 8) / len(figs)
        for i, nome in enumerate(figs):
            imagem_ajustada(FIG / nome, 13 + i * (largura + 8), topo, largura, altura)
    rodape()

pdf.output(str(SAIDA))
print("Criado:", SAIDA, "| paginas:", pdf.page_no())
