#!/usr/bin/env python3
"""Gera as artes animadas do README (assets/*.svg).

Tudo fica embutido em cada SVG (fontes recortadas e logos), porque o GitHub
mostra o SVG como imagem e imagem não busca nada de fora.

    python3 -I gerador/gerar.py
"""
import base64
import io
import math
import os
import random

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SAIDA = os.path.join(RAIZ, 'assets')

FONTES = {
    'outfit': os.path.join(AQUI, 'fontes', 'Outfit.ttf'),
    'grotesk': os.path.join(AQUI, 'fontes', 'SpaceGrotesk.ttf'),
}

# Paleta: um destaque só (o verde-água da Digivolution), sem roxo.
FUNDO = '#070a0c'
CARTAO = '#0a0e10'
BORDA = '#172024'
VERDE = '#2dd4bf'
VERDE_CLARO = '#5eead4'
TEXTO = '#eef4f2'
TEXTO_2 = '#c3d1ce'
CINZA = '#7d9692'

# ─── Conteúdo ────────────────────────────────────────────────────────────────

FRASES = [
    'Construo sistemas que fazem empresas rodarem.',
    'Atendimento, gestão e automação com IA.',
    'Da primeira conversa ao sistema no ar.',
]

PRODUTOS = [
    dict(id='probarber', nome='ProBarber Manager', nicho='Barbearias', logo='probarber.png',
         texto='Agenda, comanda, caixa e comissões num lugar só, com a IA marcando horário pelo WhatsApp.',
         site='probarbermanager.com.br'),
    dict(id='chatz', nome='chatz', nicho='Atendimento em todos os canais', logo='chatz.png',
         texto='WhatsApp, Instagram, Telegram, e-mail e chat do site na mesma caixa de entrada, com equipe e IA juntas.',
         site='ochatz.com.br'),
    dict(id='catalogo', nome='Catálogo Plus', nicho='Lojas e distribuidores', logo='catalogo.png',
         texto='Catálogo digital com carrinho: o cliente abre o link, escolhe e fecha o pedido sem instalar nada.',
         site='seucatalogoplus.com.br'),
    dict(id='automax', nome='AUTOMAX + OTTO', nicho='Automação com IA', logo='automax.png',
         texto='Automações sob medida e o OTTO, a IA que recebe pedidos pelo WhatsApp e entrega pronto.',
         site='oautomax.com.br'),
    dict(id='goleads', nome='GoLeads', nicho='Prospecção B2B', logo='goleads.png',
         texto='Encontra empresas por nicho e região, organiza em carteiras e faz a primeira abordagem pelo WhatsApp.',
         site='ogoleads.com.br'),
    dict(id='healthy', nome='Healthy Ecom', nicho='E-commerce multicanal', logo='healthy.png',
         texto='Loja própria e marketplaces num painel só, com estoque, pedidos, nota fiscal e financeiro juntos.',
         site='healthy-ecom.digivols.com.br'),
]

PESSOAIS = [
    dict(id='gambito', nome='Gambito Eterno', tipo='jogo',
         texto='Xadrez reinventado como roguelike de cartas: peças exóticas, relíquias e um desafio novo por dia.',
         site='jogo-xadrez.digivols.com.br'),
    dict(id='investidor', nome='Investidor', tipo='IA aplicada',
         texto='Assistente que lê a bolsa brasileira e a americana com vários modelos de IA ao mesmo tempo.',
         site='lucasaraujo-dev.com/investidor'),
    dict(id='innobyte', nome='InnoByte Shop', tipo='e-commerce',
         texto='Loja de tecnologia com painel de gestão próprio e catálogo de fornecedores que se atualiza sozinho.',
         site='innobyteshop.com.br'),
]

CONTATOS = [
    dict(id='linkedin', rotulo='LinkedIn', icone='linkedin'),
    dict(id='portfolio', rotulo='Portfólio', icone='globo'),
    dict(id='email', rotulo='E-mail', icone='email'),
    dict(id='digivolution', rotulo='Digivolution', icone='seta'),
]

# ─── Fontes ──────────────────────────────────────────────────────────────────

_inst = {}


def _instancia(nome, peso):
    chave = (nome, peso)
    if chave not in _inst:
        f = TTFont(FONTES[nome])
        _inst[chave] = instancer.instantiateVariableFont(f, {'wght': peso})
    return _inst[chave]


def medir(texto, nome, peso, tam, espaco=0.0):
    f = _instancia(nome, peso)
    cmap, hmtx, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    larg = 0
    for ch in texto:
        g = cmap.get(ord(ch), '.notdef')
        larg += hmtx[g][0]
    return larg * tam / upm + espaco * len(texto)


def quebrar(texto, nome, peso, tam, largura):
    linhas, atual = [], ''
    for palavra in texto.split():
        teste = (atual + ' ' + palavra).strip()
        if medir(teste, nome, peso, tam) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _font_face(familia, nome, peso, chars):
    buf = io.BytesIO()
    _instancia(nome, peso).save(buf)
    buf.seek(0)
    f = TTFont(buf)
    op = subset.Options()
    op.layout_features = ['kern', 'liga']
    op.name_IDs = []
    op.notdef_outline = True
    sub = subset.Subsetter(op)
    sub.populate(text=''.join(sorted(set(chars) | {' '})))
    sub.subset(f)
    f.flavor = 'woff2'
    out = io.BytesIO()
    f.save(out)
    b64 = base64.b64encode(out.getvalue()).decode()
    return (f"@font-face{{font-family:'{familia}';font-weight:{peso};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def logo_b64(arquivo, lado=112):
    im = Image.open(os.path.join(AQUI, 'logos', arquivo)).convert('RGBA')
    im.thumbnail((lado, lado), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


# ─── Montador de SVG ─────────────────────────────────────────────────────────

CSS_BASE = """
.sobe{animation:sobe .9s cubic-bezier(.2,.7,.2,1) both}
@keyframes sobe{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.p1{animation:pisca 4.2s ease-in-out infinite}
.p2{animation:pisca 5.6s ease-in-out -1.7s infinite}
.p3{animation:pisca 7.1s ease-in-out -3.1s infinite}
.p4{animation:pisca 3.4s ease-in-out -.8s infinite}
@keyframes pisca{0%,100%{opacity:.12}50%{opacity:.85}}
.cursor{animation:cursor 1s steps(1) infinite}
@keyframes cursor{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Svg:
    FAMILIAS = {('outfit', 700): 'O7', ('outfit', 500): 'O5',
                ('grotesk', 400): 'G4', ('grotesk', 500): 'G5'}

    def __init__(self, w, h, titulo):
        self.w, self.h, self.titulo = w, h, titulo
        self.defs, self.corpo, self.css = [], [], [CSS_BASE]
        self.usado = {}

    def texto(self, x, y, s, fonte=('outfit', 700), tam=20, cor=TEXTO, extra='', ancora='start', espaco=0):
        fam = self.FAMILIAS[fonte]
        self.usado.setdefault(fonte, set()).update(s)
        ls = f' letter-spacing="{espaco}"' if espaco else ''
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{fonte[1]}" '
                f'font-size="{tam}" fill="{cor}" text-anchor="{ancora}"{ls} {extra}>{esc(s)}</text>')

    def add(self, *partes):
        self.corpo.extend(partes)

    def render(self):
        faces = [_font_face(self.FAMILIAS[k], k[0], k[1], v) for k, v in self.usado.items()]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{esc(self.titulo)}"><title>{esc(self.titulo)}</title>'
                f'<style>{"".join(faces)}{"".join(self.css)}</style>'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.corpo)}</svg>')

    def salvar(self, nome):
        caminho = os.path.join(SAIDA, nome)
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(self.render())
        print(f'{nome:34s} {os.path.getsize(caminho) // 1024:4d} KB')


def poeira(rnd, n, x0, y0, x1, y1, cor=VERDE_CLARO, rmin=.6, rmax=1.5):
    """Pontos de luz espalhados que piscam devagar."""
    out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.uniform(rmin, rmax)
        c = cor if rnd.random() < .75 else '#ffffff'
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{c}" class="p{rnd.randint(1, 4)}"/>')
    return ''.join(out)


def cometa(x, y, w, h, rx, dur, atraso, cor=VERDE, tam=80):
    """Luz que percorre a borda do cartão."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="{cor}" '
            f'stroke-width="1.6" stroke-linecap="round" pathLength="1000" stroke-dasharray="{tam} {1000 - tam}" opacity=".9">'
            f'<animate attributeName="stroke-dashoffset" values="1000;0" dur="{dur}s" begin="{-atraso}s" '
            f'repeatCount="indefinite"/></rect>')


# ─── Esfera de pontos com os sistemas em órbita ──────────────────────────────

def holograma(cx, cy, R, n=170, quadros=20, giro=32, inclinacao=18, orbita=True, lado_logo=40, rx_orb=None):
    partes = []
    ouro = math.pi * (3 - math.sqrt(5))
    t = math.radians(inclinacao)
    for i in range(n):
        y = 1 - (i / (n - 1)) * 2
        r = math.sqrt(max(0.0, 1 - y * y))
        th = ouro * i
        xs, ys, ops = [], [], []
        for q in range(quadros + 1):
            a = th + 2 * math.pi * q / quadros
            x, z = r * math.cos(a), r * math.sin(a)
            y2 = y * math.cos(t) - z * math.sin(t)
            z2 = y * math.sin(t) + z * math.cos(t)
            xs.append(f'{cx + R * x:.1f}')
            ys.append(f'{cy - R * y2:.1f}')
            ops.append(f'{0.08 + 0.85 * ((z2 + 1) / 2) ** 1.7:.2f}')
        cor = '#ffffff' if i % 9 == 0 else VERDE_CLARO
        partes.append(
            f'<circle cx="{xs[0]}" cy="{ys[0]}" r="{2.1 if i % 9 == 0 else 1.8}" fill="{cor}" opacity="{ops[0]}">'
            f'<animate attributeName="cx" values="{";".join(xs)}" dur="{giro}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{";".join(ys)}" dur="{giro}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{";".join(ops)}" dur="{giro}s" repeatCount="indefinite"/>'
            f'</circle>')
    if not orbita:
        return ''.join(partes)

    rxo = rx_orb or R * 1.55
    ryo = R * 0.42
    caminho = (f'M {cx + rxo:.1f},{cy:.1f} A {rxo:.1f} {ryo:.1f} 0 1 1 {cx - rxo:.1f},{cy:.1f} '
               f'A {rxo:.1f} {ryo:.1f} 0 1 1 {cx + rxo:.1f},{cy:.1f}')
    partes.insert(0, f'<g transform="rotate(-9 {cx} {cy})">'
                     f'<path d="{caminho}" fill="none" stroke="{VERDE}" stroke-opacity=".28" '
                     f'stroke-width="1" stroke-dasharray="2 7"/></g>')
    volta = 42
    meio = lado_logo / 2
    logos = []
    for k, p in enumerate(PRODUTOS):
        atraso = volta * k / len(PRODUTOS)
        logos.append(
            f'<g opacity=".8">'
            f'<animateMotion path="{caminho}" dur="{volta}s" begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".75;1;.75;.22;.75" keyTimes="0;.25;.5;.75;1" '
            f'dur="{volta}s" begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="1;1.18;1;.72;1" '
            f'keyTimes="0;.25;.5;.75;1" dur="{volta}s" begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
            f'<image href="{logo_b64(p["logo"])}" x="{-meio}" y="{-meio}" width="{lado_logo}" '
            f'height="{lado_logo}" clip-path="url(#cantos)"/></g></g>')
    partes.append(f'<g transform="rotate(-9 {cx} {cy})">{"".join(logos)}</g>')
    return ''.join(partes)


# ─── Peças ───────────────────────────────────────────────────────────────────

def cabecalho():
    W, H = 1200, 440
    s = Svg(W, H, 'Lucas Araújo, fundador da Digivolution')
    rnd = random.Random(7)
    s.defs.append(f'<clipPath id="cantos"><rect x="-20" y="-20" width="40" height="40" rx="10"/></clipPath>')
    s.defs.append(f'<clipPath id="moldura"><rect width="{W}" height="{H}" rx="26"/></clipPath>')
    s.defs.append(
        '<linearGradient id="varre" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="150" y2="0" gradientTransform="translate(-400 0)">'
        f'<stop offset="0" stop-color="{VERDE_CLARO}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{VERDE_CLARO}" stop-opacity=".95"/>'
        f'<stop offset="1" stop-color="{VERDE_CLARO}" stop-opacity="0"/>'
        '<animateTransform attributeName="gradientTransform" type="translate" values="-220 0;700 0;700 0" '
        'keyTimes="0;.26;1" dur="8s" begin="1.2s" repeatCount="indefinite"/></linearGradient>')

    s.add(f'<g clip-path="url(#moldura)"><rect width="{W}" height="{H}" fill="{FUNDO}"/>',
          poeira(rnd, 70, 0, 0, W, H),
          poeira(rnd, 60, 700, 30, W - 20, H - 30),
          holograma(930, 220, 150, n=260),
          '</g>',
          f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="none" stroke="{BORDA}"/>')

    x0 = 72
    s.add(f'<g class="sobe" style="animation-delay:.1s">'
          f'<rect x="{x0}" y="103" width="26" height="2" fill="{VERDE}"/>',
          s.texto(x0 + 40, 110, 'Fundador da Digivolution  ·  Minas Gerais, Brasil', ('grotesk', 500), 17, CINZA),
          '</g>')
    titulo = 'Lucas Araújo'
    s.add('<g class="sobe" style="animation-delay:.25s">',
          s.texto(x0 - 3, 212, titulo, ('outfit', 700), 92, TEXTO, espaco=-1.5),
          s.texto(x0 - 3, 212, titulo, ('outfit', 700), 92, 'url(#varre)', espaco=-1.5),
          '</g>')

    # Frases que se escrevem e se apagam, uma de cada vez.
    tam, y = 25, 272
    ciclo = 5.0 * len(FRASES)
    s.add('<g class="sobe" style="animation-delay:.45s">')
    for i, frase in enumerate(FRASES):
        larg = medir(frase, 'grotesk', 400, tam) + 4
        kt = '0;.11;.28;.32;1'
        s.defs.append(
            f'<clipPath id="f{i}"><rect x="{x0}" y="{y - 30}" width="0" height="42">'
            f'<animate attributeName="width" values="0;{larg:.1f};{larg:.1f};0;0" keyTimes="{kt}" '
            f'dur="{ciclo}s" begin="{.8 + i * 5}s" repeatCount="indefinite"/></rect></clipPath>')
        s.add(f'<g clip-path="url(#f{i})">', s.texto(x0, y, frase, ('grotesk', 400), tam, TEXTO_2), '</g>',
              f'<g opacity="0"><animate attributeName="opacity" values="1;0" keyTimes="0;.32" calcMode="discrete" '
              f'dur="{ciclo}s" begin="{.8 + i * 5}s" repeatCount="indefinite"/>'
              f'<rect x="{x0}" y="{y - 22}" width="2.5" height="28" fill="{VERDE}" class="cursor">'
              f'<animate attributeName="x" values="{x0};{x0 + larg:.1f};{x0 + larg:.1f};{x0};{x0}" keyTimes="{kt}" '
              f'dur="{ciclo}s" begin="{.8 + i * 5}s" repeatCount="indefinite"/></rect></g>')
    s.add('</g>')

    s.add(f'<g class="sobe" style="animation-delay:.65s">{marcha(s, x0 + 22, 386)}</g>')
    s.salvar('cabecalho.svg')


def marcha(s, x_ini, base, espaco=46, altura=78, passo=2.8):
    """Logo da Digivolution andando: cada bonequinho dá um passo e evolui para o próximo.

    Os seis avançam uma posição por ciclo e trocam de silhueta no meio do passo; o último sai
    pela direita e um novo entra pela esquerda. O fim do ciclo é igual ao começo, então o loop
    não tem emenda.
    """
    pasta = os.path.join(AQUI, 'logo-evolucao')
    figs = []
    for i in range(6):
        im = Image.open(os.path.join(pasta, f'fig{i}.png'))
        figs.append(im.size)
    escala = altura / 362  # 362 = pé da figura mais alta no recorte (3x)
    for i, (w, h) in enumerate(figs):
        with open(os.path.join(pasta, f'fig{i}.png'), 'rb') as f:
            b64 = base64.b64encode(f.read()).decode()
        s.defs.append(f'<image id="ev{i}" href="data:image/png;base64,{b64}" x="{-w * escala / 2:.1f}" '
                      f'y="{-362 * escala:.1f}" width="{w * escala:.1f}" height="{h * escala:.1f}"/>')

    def x(slot):
        return x_ini + slot * espaco

    rep = f'dur="{passo}s" repeatCount="indefinite"'
    balanco = (f'<animateTransform attributeName="transform" type="translate" '
               f'values="0 0;0 -2.4;0 0;0 -2.4;0 0" keyTimes="0;.25;.5;.75;1" {rep}/>')
    partes = [f'<line x1="{x(-0.9):.1f}" y1="{base + 5}" x2="{x(6.1):.1f}" y2="{base + 5}" '
              f'stroke="{VERDE}" stroke-width="2.5" stroke-linecap="round"/>',
              f'<line x1="{x(-0.9):.1f}" y1="{base + 5}" x2="{x(6.1):.1f}" y2="{base + 5}" stroke="#ffffff" '
              f'stroke-width="2.5" stroke-linecap="round" pathLength="100" stroke-dasharray="10 90" opacity=".7">'
              f'<animate attributeName="stroke-dashoffset" values="10;-100" dur="3.6s" repeatCount="indefinite"/></line>']

    def andarilho(de, para, atual, proxima, op_atual, op_proxima):
        camadas = ''
        if atual is not None:
            camadas += (f'<use href="#ev{atual}" fill="#fff"><animate attributeName="opacity" values="{op_atual}" '
                        f'keyTimes="0;.47;.53;1" {rep}/></use>')
        if proxima is not None:
            camadas += (f'<use href="#ev{proxima}"><animate attributeName="opacity" values="{op_proxima}" '
                        f'keyTimes="0;.47;.53;1" {rep}/></use>')
        return (f'<g><animateTransform attributeName="transform" type="translate" '
                f'values="{x(de):.1f} {base};{x(para):.1f} {base}" {rep}/><g>{balanco}{camadas}</g></g>')

    # Quem entra pela esquerda (macaco surgindo).
    partes.append(andarilho(-1, 0, None, 0, '', '0;.35;1;1'))
    # Os cinco do meio: andam uma posição e viram o próximo estágio.
    for k in range(5):
        partes.append(andarilho(k, k + 1, k, k + 1, '1;1;0;0', '0;0;1;1'))
    # O da selfie sai pela direita.
    partes.append(andarilho(5, 6, 5, None, '1;.8;0;0', ''))
    return ''.join(partes)


def secao(id_, titulo, sub, modo):
    W, H = 1200, 96
    claro = modo == 'claro'
    cor_t = '#0b1214' if claro else TEXTO
    cor_s = '#5b6b68' if claro else CINZA
    cor_l = '#d3dbd9' if claro else '#1d272b'
    cor_c = '#0d9488' if claro else VERDE
    s = Svg(W, H, titulo)
    larg_t = medir(titulo, 'outfit', 700, 34)
    xl = 8 + larg_t + 28
    s.add(s.texto(6, 56, titulo, ('outfit', 700), 34, cor_t),
          s.texto(W - 6, 56, sub, ('grotesk', 400), 17, cor_s, ancora='end'))
    xr = W - 6 - medir(sub, 'grotesk', 400, 17) - 28
    s.add(f'<line x1="{xl:.1f}" y1="45" x2="{xr:.1f}" y2="45" stroke="{cor_l}" stroke-width="1.5"/>',
          f'<line x1="{xl:.1f}" y1="45" x2="{xr:.1f}" y2="45" stroke="{cor_c}" stroke-width="2" '
          f'stroke-linecap="round" pathLength="100" stroke-dasharray="14 86">'
          f'<animate attributeName="stroke-dashoffset" values="14;-100" dur="4.5s" repeatCount="indefinite"/></line>')
    s.salvar(f'secao-{id_}-{modo}.svg')


def cartao_produto(p, k):
    W, H = 600, 246
    s = Svg(W, H, f'{p["nome"]}: {p["texto"]}')
    rnd = random.Random(100 + k)
    s.defs.append('<clipPath id="cantos"><rect x="0" y="0" width="62" height="62" rx="15"/></clipPath>')
    s.defs.append(f'<clipPath id="moldura"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22"/></clipPath>')
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{CARTAO}" stroke="{BORDA}" stroke-width="1.5"/>',
          f'<g clip-path="url(#moldura)">{poeira(rnd, 26, 380, 10, W - 10, 120)}</g>',
          cometa(1, 1, W - 2, H - 2, 22, 11, k * 1.9))
    s.add(f'<g class="sobe" style="animation-delay:{.1 + k * .08:.2f}s">',
          f'<g transform="translate(36 34)"><image href="{logo_b64(p["logo"], 124)}" width="62" height="62" '
          f'clip-path="url(#cantos)"/></g>',
          s.texto(118, 64, p['nome'], ('outfit', 700), 31, TEXTO),
          s.texto(119, 92, p['nicho'], ('grotesk', 400), 17, CINZA))
    for i, linha in enumerate(quebrar(p['texto'], 'grotesk', 400, 20, W - 72)[:3]):
        s.add(s.texto(36, 146 + i * 29, linha, ('grotesk', 400), 20, TEXTO_2))
    s.add(f'<rect x="36" y="208" width="14" height="2" fill="{VERDE}"/>',
          s.texto(58, 214, 'Em produção', ('grotesk', 500), 15, VERDE),
          s.texto(W - 36, 214, p['site'] + '  ↗', ('grotesk', 400), 15, CINZA, ancora='end'),
          '</g>')
    s.salvar(f'produto-{p["id"]}.svg')


def linha_pessoal(p, k):
    W, H = 1200, 128
    s = Svg(W, H, f'{p["nome"]}: {p["texto"]}')
    rnd = random.Random(300 + k)
    s.defs.append(f'<clipPath id="moldura"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20"/></clipPath>')
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{CARTAO}" stroke="{BORDA}" stroke-width="1.5"/>',
          f'<g clip-path="url(#moldura)">{poeira(rnd, 22, 820, 8, W - 8, H - 8)}</g>',
          cometa(1, 1, W - 2, H - 2, 20, 13, k * 3.1, tam=60))
    s.add(f'<g class="sobe" style="animation-delay:{.1 + k * .1:.2f}s">',
          s.texto(40, 58, p['nome'], ('outfit', 700), 30, TEXTO),
          s.texto(41, 94, p['texto'], ('grotesk', 400), 19, TEXTO_2),
          s.texto(W - 40, 56, p['site'] + '  ↗', ('grotesk', 400), 16, CINZA, ancora='end'),
          s.texto(W - 40, 92, p['tipo'], ('grotesk', 500), 15, VERDE, ancora='end'),
          '</g>')
    s.salvar(f'pessoal-{p["id"]}.svg')


def icone(nome, x, y, cor):
    tr = f'transform="translate({x} {y})" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if nome == 'linkedin':
        return (f'<g {tr}><rect x="1" y="1" width="22" height="22" rx="5"/><path d="M7 10v7M7 7v.01M11 17v-7M11 13a3 3 0 0 1 6 0v4"/></g>')
    if nome == 'globo':
        return (f'<g {tr}><circle cx="12" cy="12" r="10.5"/><path d="M1.5 12h21M12 1.5c3 3 4.2 6.6 4.2 10.5S15 19.5 12 22.5'
                f'C9 19.5 7.8 15.9 7.8 12S9 4.5 12 1.5"/></g>')
    if nome == 'email':
        return f'<g {tr}><rect x="1" y="4" width="22" height="16" rx="3"/><path d="m2 6 10 7 10-7"/></g>'
    return f'<g {tr}><path d="M5 19 19 5M8 5h11v11"/></g>'


def botao(c, k):
    W, H = 290, 72
    s = Svg(W, H, c['rotulo'])
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{CARTAO}" stroke="{BORDA}" stroke-width="1.5"/>',
          cometa(1, 1, W - 2, H - 2, 16, 7, k * 1.6, tam=110),
          icone(c['icone'], 28, 24, VERDE),
          s.texto(70, 44, c['rotulo'], ('outfit', 500), 22, TEXTO),
          s.texto(W - 26, 44, '↗', ('grotesk', 400), 18, CINZA, ancora='end'))
    s.salvar(f'botao-{c["id"]}.svg')


TRAJETORIA = [
    dict(quando='Grupo Bauminas  ·  portaria', titulo='Atendimento',
         texto='Comecei na portaria, como terceirizado. Um ano recebendo gente o dia todo me ensinou a ouvir, '
               'atender bem e resolver na hora.'),
    dict(quando='SENAI + Grupo Bauminas', titulo='Indústria',
         texto='Aprendizagem industrial no SENAI e a operação por dentro: PCP, PCM, qualidade e expedição. '
               'Liderei equipe, planejei a operação, conduzi DDS e apresentei resultados para a gestão.'),
    dict(quando='Vip Tecnologia  ·  até 2026', titulo='Infraestrutura',
         texto='Redes, infraestrutura, suporte de TI, manutenção de micros e eletrônica. Aprendi como a '
               'tecnologia funciona por baixo.'),
    dict(quando='Digivolution  ·  hoje', titulo='Fundador',
         texto='Junto tudo isso para construir sistemas que resolvem a operação de verdade, do balcão de '
               'atendimento ao chão de fábrica.'),
]


def trajetoria():
    """Da portaria ao sistema: quatro etapas e uma esteira onde as caixas viram pontos de luz."""
    W, H = 1200, 530
    s = Svg(W, H, 'De onde eu venho: portaria e indústria no Grupo Bauminas, SENAI, infraestrutura na Vip '
                  'Tecnologia e hoje fundador da Digivolution')
    rnd = random.Random(500)
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{CARTAO}" stroke="{BORDA}" stroke-width="1.5"/>',
          cometa(1, 1, W - 2, H - 2, 22, 16, 2.0, tam=60))

    celulas = [(48, 0), (652, 0), (48, 1), (652, 1)]
    for k, ((x, linha), item) in enumerate(zip(celulas, TRAJETORIA)):
        y0 = 62 + linha * 214
        s.add(f'<g class="sobe" style="animation-delay:{.1 + k * .12:.2f}s">',
              f'<rect x="{x}" y="{y0 - 7}" width="22" height="2" fill="{VERDE}"/>',
              s.texto(x + 34, y0, item['quando'], ('grotesk', 500), 16, CINZA),
              s.texto(x - 2, y0 + 44, item['titulo'], ('outfit', 700), 34, TEXTO))
        for i, l in enumerate(quebrar(item['texto'], 'grotesk', 400, 19, 500)[:4]):
            s.add(s.texto(x, y0 + 82 + i * 27, l, ('grotesk', 400), 19, TEXTO_2))
        s.add('</g>')
    # Setas da sequência: 1 → 2 na linha de cima, 3 → 4 na de baixo, e a virada entre as linhas.
    for linha in (0, 1):
        yc = 106 + linha * 214
        s.add(f'<line x1="600" y1="{yc - 50}" x2="600" y2="{yc + 90}" stroke="{BORDA}" stroke-width="1.5"/>',
              f'<rect x="586" y="{yc - 14}" width="28" height="28" rx="8" fill="{CARTAO}"/>',
              s.texto(600, yc + 7, '→', ('grotesk', 500), 22, VERDE, ancora='middle'))
    s.add(f'<line x1="48" y1="250" x2="{W - 48}" y2="250" stroke="{BORDA}" stroke-width="1.5"/>')

    # Esteira: trilho com roletes andando e caixas que viram luz no fim.
    y_trilho, x_ini, x_fim = 492, 48, 860
    s.add(f'<line x1="{x_ini}" y1="{y_trilho}" x2="{x_fim}" y2="{y_trilho}" stroke="#22302f" stroke-width="2"/>',
          f'<line x1="{x_ini}" y1="{y_trilho + 7}" x2="{x_fim}" y2="{y_trilho + 7}" stroke="{VERDE}" stroke-opacity=".55" '
          f'stroke-width="3" stroke-dasharray="3 27"><animate attributeName="stroke-dashoffset" values="30;0" dur="1s" '
          f'repeatCount="indefinite"/></line>')
    caixas, volta = 7, 10.5
    for k in range(caixas):
        atraso = volta * k / caixas
        larg, alt = (26, 20) if k % 3 else (32, 24)
        s.add(f'<g opacity="0">'
              f'<animateTransform attributeName="transform" type="translate" values="{x_ini} 0;{x_fim - 20} 0" '
              f'dur="{volta}s" begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.06;.86;1" dur="{volta}s" '
              f'begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
              f'<rect x="0" y="{y_trilho - alt - 3}" width="{larg}" height="{alt}" rx="3" fill="#0f1a1a" '
              f'stroke="{VERDE}" stroke-opacity=".8" stroke-width="1.5"/>'
              f'<line x1="{larg / 2}" y1="{y_trilho - alt - 3}" x2="{larg / 2}" y2="{y_trilho - alt + 5}" '
              f'stroke="{VERDE}" stroke-opacity=".6" stroke-width="1.2"/></g>')
    for k in range(26):
        x = rnd.uniform(880, 1150)
        y0 = rnd.uniform(y_trilho - 30, y_trilho + 10)
        sobe = rnd.uniform(22, 48)
        dur = rnd.uniform(3.2, 5.5)
        ini = -rnd.uniform(0, dur)
        s.add(f'<circle cx="{x:.1f}" cy="{y0:.1f}" r="{rnd.uniform(1.2, 2.2):.2f}" '
              f'fill="{VERDE_CLARO if rnd.random() < .8 else "#ffffff"}" opacity="0">'
              f'<animate attributeName="cy" values="{y0:.1f};{y0 - sobe:.1f}" dur="{dur:.2f}s" '
              f'begin="{ini:.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;.9;0" dur="{dur:.2f}s" '
              f'begin="{ini:.2f}s" repeatCount="indefinite"/></circle>')
    s.salvar('trajetoria.svg')


def chamada():
    W, H = 1200, 250
    s = Svg(W, H, 'Tem um processo travando a sua empresa? Me chama.')
    s.defs.append(f'<clipPath id="moldura"><rect width="{W}" height="{H}" rx="26"/></clipPath>')
    s.add(f'<g clip-path="url(#moldura)"><rect width="{W}" height="{H}" fill="{FUNDO}"/>')
    # Onda de pontos de luz na base.
    for i in range(70):
        x = 20 + i * (W - 40) / 69
        fase = i * .35
        ys = [f'{205 + 16 * math.sin(fase + q * 2 * math.pi / 16):.1f}' for q in range(17)]
        op = .25 + .6 * (0.5 + 0.5 * math.sin(i * .5))
        s.add(f'<circle cx="{x:.1f}" cy="{ys[0]}" r="1.8" fill="{VERDE_CLARO}" opacity="{op:.2f}">'
              f'<animate attributeName="cy" values="{";".join(ys)}" dur="6s" repeatCount="indefinite"/></circle>')
    s.add('</g>', f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="none" stroke="{BORDA}"/>')
    s.add('<g class="sobe" style="animation-delay:.1s">',
          s.texto(W / 2, 92, 'Tem um processo travando a sua empresa?', ('outfit', 700), 42, TEXTO, ancora='middle'),
          s.texto(W / 2, 134, 'Me chama. A gente transforma em sistema.', ('grotesk', 400), 22, TEXTO_2, ancora='middle'),
          '</g>')
    s.salvar('chamada.svg')


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    cabecalho()
    for modo in ('escuro', 'claro'):
        secao('produtos', 'O que eu toco hoje', 'produtos da Digivolution, todos no ar', modo)
        secao('pessoais', 'Laboratório', 'projetos pessoais', modo)
        secao('trajetoria', 'De onde eu venho', 'da portaria ao planejamento, do cabo ao sistema', modo)
    trajetoria()
    for k, p in enumerate(PRODUTOS):
        cartao_produto(p, k)
    for k, p in enumerate(PESSOAIS):
        linha_pessoal(p, k)
    for k, c in enumerate(CONTATOS):
        botao(c, k)
    chamada()
