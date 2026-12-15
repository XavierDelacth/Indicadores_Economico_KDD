"""
Gera apresentacao_essencial.pptx (6 slides) com o essencial para a defesa.
Caminhos absolutos a partir da raiz do projeto.
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SAIDA = ROOT / "apresentacao_essencial.pptx"
FIG = ROOT / "figuras"

NAVY = RGBColor(21, 42, 74)
AZUL = RGBColor(44, 94, 148)
LARANJA = RGBColor(217, 95, 2)
CINZA = RGBColor(90, 103, 117)
CLARO = RGBColor(242, 246, 250)
BRANCO = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "TP02 – Tema 11: Indicadores Económicos (essencial)"
prs.core_properties.subject = "Apresentação para defesa – KDD, Angola + 4 países, 2000–2024"
prs.core_properties.author = "TP02 – Mineração de Dados"

def caixa(slide, x, y, w, h, cor, linha=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = cor
    if linha:
        s.line.color.rgb = linha; s.line.width = Pt(1)
    else:
        s.line.fill.background()
    s.adjustments[0] = 0.08
    return s

def texto(slide, x, y, w, h, txt, size=16, cor=NAVY, bold=False,
          align=PP_ALIGN.LEFT, fonte="Aptos"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run(); r.text = txt
    r.font.name = fonte; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = cor
    return box

def balas(slide, x, y, w, h, itens, size=16, cor=NAVY, espaco=6):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    for i, item in enumerate(itens):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + item
        p.font.name = "Aptos"; p.font.size = Pt(size); p.font.color.rgb = cor
        p.space_after = Pt(espaco)
    return box

def cabecalho(slide, titulo, subtitulo=None):
    barra = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0,
                                   prs.slide_width, Inches(1.02))
    barra.fill.solid(); barra.fill.fore_color.rgb = NAVY; barra.line.fill.background()
    texto(slide, 0.55, 0.16, 12.2, 0.48, titulo, 27, BRANCO, True)
    if subtitulo:
        texto(slide, 0.57, 0.66, 12.2, 0.25, subtitulo, 12, RGBColor(190, 205, 222))
    linha = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.02),
                                   prs.slide_width, Inches(0.06))
    linha.fill.solid(); linha.fill.fore_color.rgb = LARANJA; linha.line.fill.background()

def rodape(slide, n):
    texto(slide, 11.0, 7.12, 2.0, 0.22, f"TP02 · Tema 11 · {n}/6", 10, CINZA,
          align=PP_ALIGN.RIGHT)

def cartao(slide, x, y, w, h, titulo, corpo):
    caixa(slide, x, y, w, h, CLARO)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                 Inches(0.07), Inches(h))
    bar.fill.solid(); bar.fill.fore_color.rgb = LARANJA; bar.line.fill.background()
    texto(slide, x + 0.2, y + 0.12, w - 0.35, 0.35, titulo, 15, NAVY, True)
    texto(slide, x + 0.2, y + 0.52, w - 0.35, h - 0.6, corpo, 12.5, CINZA)

def imagem(slide, nome, x, y, w, h):
    """Ajusta a imagem à caixa preservando a proporção."""
    from PIL import Image
    p = FIG / nome
    iw, ih = Image.open(p).size
    escala = min(w / iw, h / ih)
    nw, nh = iw * escala, ih * escala
    slide.shapes.add_picture(str(p), Inches(x + (w - nw) / 2), Inches(y + (h - nh) / 2),
                             width=Inches(nw), height=Inches(nh))

def nota(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt

def novo(titulo, subtitulo=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    cabecalho(s, titulo, subtitulo)
    return s

# ---------------------------------------------------------------- 1. Capa
s = prs.slides.add_slide(prs.slide_layouts[6])
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(2.15), prs.slide_width,
                   Inches(0.08)).fill.solid()
s.shapes[-1].fill.fore_color.rgb = LARANJA; s.shapes[-1].line.fill.background()
texto(s, 0.9, 0.85, 11.5, 0.7, "TP02 – Tema 11", 22, RGBColor(255, 190, 130), True)
texto(s, 0.85, 2.45, 11.7, 1.3, "Indicadores Económicos", 42, BRANCO, True)
texto(s, 0.9, 3.75, 11.5, 0.6,
      "KDD · Angola + 4 países · 2000–2024 · 125 observações", 19,
      RGBColor(210, 222, 236))
caixa(s, 0.9, 5.05, 5.5, 1.15, RGBColor(34, 61, 99))
texto(s, 1.15, 5.25, 5.0, 0.3, "PERGUNTA-CENTRAL", 12, RGBColor(255, 190, 130), True)
texto(s, 1.15, 5.6, 5.0, 0.5,
      "Como evoluiram renda, preços, emprego e desenvolvimento?", 14, BRANCO)
caixa(s, 6.7, 5.05, 5.5, 1.15, RGBColor(34, 61, 99))
texto(s, 6.95, 5.25, 5.0, 0.3, "MISSÃO", 12, RGBColor(255, 190, 130), True)
texto(s, 6.95, 5.6, 5.0, 0.5,
      "Integrar 3 fontes, limpar e responder a 15 perguntas.", 14, BRANCO)
texto(s, 0.9, 6.75, 11.5, 0.3, "Defesa · 10 minutos · Mineração de Dados (ISPTEC)",
      12, RGBColor(180, 198, 218))
nota(s, "Abrir com a pergunta-central e o âmbito. Reforçar que o foco é Angola "
        "e que os outros quatro países servem de comparação. Metodologia KDD.")

# ---------------------------------------------------------------- 2. Método/fontes
s = novo("O que foi feito", "Três fontes, uma chave comum, um dataset limpo")
cartao(s, 0.55, 1.35, 3.95, 2.0, "1 · Seleção",
       "Banco Mundial (5 indicadores)\nFMI DataMapper (contraste)\nPNUD HDR 2026 (IDH)\n5 países: AGO, MOZ, NGA, ZAF, NAM")
cartao(s, 4.70, 1.35, 3.95, 2.0, "2 · Integração",
       "Chave: iso3 + ano — nunca nomes.\nNomes padronizados.\nColunas *_fonte registam a origem.\nProjecções FMI 2025+ descartadas.")
cartao(s, 8.85, 1.35, 3.95, 2.0, "3 · Pré-processamento",
       "BM ← FMI; interpolação interna ≤ 2 anos; sem extrapolar.\nIntervalos validados.\n125 linhas, 0 valores em falta.")
caixa(s, 0.55, 3.75, 12.25, 0.85, NAVY)
texto(s, 0.85, 3.94, 11.6, 0.5,
      "KDD: seleção → pré-processamento → transformação/redução → EDA → interpretação",
      18, BRANCO, True, PP_ALIGN.CENTER)
balas(s, 0.75, 4.9, 12.0, 1.9, [
    "Dados anuais de 2000 a 2024 = 25 anos por país (granularidade anual).",
    "O IDH do HDR 2026 cobre até 2025 — não foi preciso extrapolar.",
    "O FMI bloqueou pedidos automáticos (403): usámos respostas oficiais guardadas como fallback."
], 15)
rodape(s, 2)
nota(s, "Mostrar que integrámos pelo menos duas fontes (usámos três). "
        "A chave iso3+ano evita o problema dos nomes diferentes. "
        "Mencionar o bloqueio do FMI como problema real e a solução Documentada.")

# ---------------------------------------------------------------- 3. Limpeza
s = novo("Decisões de limpeza que importam", "Os outliers são dados, não erros")
cartao(s, 0.55, 1.32, 3.9, 1.85, "Valores em falta",
       "BM ← FMI (8 valores de inflação).\nDepois interpolação linear só entre anos conhecidos (máx. 2).")
cartao(s, 4.72, 1.32, 3.9, 1.85, "Validações",
       "Desemprego 0–100; IDH 0–1; PIB/PPP > 0.\nSem chaves duplicadas; exactamente 125 linhas.")
cartao(s, 8.88, 1.32, 3.9, 1.85, "Outliers mantidos",
       "Angola: 325%, 153%, 109%, 98% (2000–2003).\nDaí usar inflacao_log e z-score.")
texto(s, 0.6, 3.35, 12.0, 0.3, "Resultado da auditoria — proveniência por variável",
      14, NAVY, True)
imagem(s, "relatorio_qualidade.png", 0.6, 3.7, 12.15, 1.95)
caixa(s, 0.6, 5.85, 12.15, 0.92, CLARO)
texto(s, 0.85, 6.02, 11.6, 0.6,
      "Derivadas usadas na EDA: decada · perfil · pib_pc_var_pct · recessao · "
      "inflacao_log · log_pib_per_capita · z-scores.",
      14, NAVY)
rodape(s, 3)
nota(s, "Sublinhar: não removemos a hiperinflação de Angola porque é real. "
        "A transformação log permite comparar sem destruir a escala. "
        "A anonimização não é necessária: dados agregados e públicos.")

# ---------------------------------------------------------------- 4. Resultados I
s = novo("Resultados I — renda e estabilidade", "Angola é o caso mais extremo")
imagem(s, "p01_pib_per_capita.png", 0.5, 1.25, 6.15, 3.45)
imagem(s, "p06_outliers.png", 6.75, 1.25, 6.1, 3.45)
caixa(s, 0.5, 4.92, 12.35, 1.85, CLARO)
balas(s, 0.8, 5.07, 11.8, 1.6, [
    "2014→2024: todos perderam renda per capita — Nigéria −65%, Angola −52%.",
    "Inflação: σ = 68,6 p.p. em Angola vs 2,1 p.p. na África do Sul.",
    "Curva de Phillips fraca: r ≈ −0,25; não há trade-off estável."
], 15)
rodape(s, 4)
nota(s, "PIB per capita em escala log: Angola começou muito baixo e estagnou após 2014. "
        "A inflação de Angola distorce qualquer média, por isso usamos a escala log e o z-score. "
        "África do Sul é o país mais estável.")

# ---------------------------------------------------------------- 5. Resultados II
s = novo("Resultados II — tendência, IDH e clusters", "O que os gráficos permitem afirmar")
imagem(s, "p07_tendencia_crescimento.png", 0.5, 1.25, 6.15, 3.45)
imagem(s, "p09_pib_idh.png", 6.75, 1.25, 6.1, 3.45)
caixa(s, 0.5, 4.92, 12.35, 1.85, CLARO)
balas(s, 0.8, 5.07, 11.8, 1.6, [
    "Tendência: abrandamento pós-2014 e quebra em 2020 (séries anuais não têm sazonalidade).",
    "Renda × IDH: r = 0,88 (R² ≈ 0,78); Angola e Nigéria abaixo do esperado.",
    "k-means em país-ano (k=3) e dendrogramas: perfis petrolíferos aproximam-se."
], 15)
rodape(s, 5)
nota(s, "Na pergunta 7 usar média móvel e filtro HP; não há sazonalidade em dados anuais. "
        "A relação com IDH é forte, mas não é causal. "
        "Nos clusters, k=2 teve maior silhouette (0,40); k=3 dá mais detalhe.")

# ---------------------------------------------------------------- 6. Conclusão
s = novo("Conclusão e limitações", "O que levar da defesa")
cartao(s, 0.55, 1.32, 6.0, 2.5, "Mensagens-chave",
       "1. Angola: hiperinflação real, renda estagnada e 5 anos de recessão.\n"
       "2. África do Sul lidera em PPP (US$ 15,5 mil) e estabilidade.\n"
       "3. IDH acompanha a renda, mas com trajetórias próprias.")
cartao(s, 6.82, 1.32, 6.0, 2.5, "Cautelas para o professor",
       "• 25 pontos por país: correlações são descritivas, não causais.\n"
       "• FMI/OIT usam estimativas.\n"
       "• 2020s: só 2020–2024 e com efeito COVID-19.")
caixa(s, 0.55, 4.1, 12.27, 1.55, NAVY)
texto(s, 0.85, 4.28, 11.6, 0.35, "ENTREGÁVEIS", 12, RGBColor(255, 190, 130), True)
texto(s, 0.85, 4.68, 11.6, 0.8,
      "Código (01, 02, 03) · 3 CSV brutos + 3 processados · notebook executado · "
      "15 visualizações · relatorio.md · requirements.txt", 15, BRANCO)
texto(s, 0.6, 6.05, 12.0, 0.55, "Perguntas?", 26, LARANJA, True, PP_ALIGN.CENTER)
rodape(s, 6)
nota(s, "Fechar com as três mensagens e as cautelas. "
        "Se perguntarem pela origem dos dados: Banco Mundial + FMI + PNUD. "
        "Se perguntarem sobre outliers: são reais e foram mantidos.")

prs.save(SAIDA)
print("Criado:", SAIDA, "| slides:", len(prs.slides._sldIdLst))
