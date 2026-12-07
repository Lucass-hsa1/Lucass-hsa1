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
from PIL import Image, ImageChops, ImageDraw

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
    'Faço sistemas para pequenas e médias empresas.',
    'Comecei no chão de fábrica. Hoje faço software.',
    'São seis sistemas no ar, todos da Digivolution.',
]

PRODUTOS = [
    dict(id='probarber', nome='ProBarber Manager', nicho='Barbearias', logo='probarber.png',
         texto='Agenda, comanda, caixa e comissões da barbearia. O cliente marca horário com a IA no WhatsApp.',
         site='probarbermanager.com.br'),
    dict(id='chatz', nome='chatz', nicho='Atendimento', logo='chatz.png',
         texto='Todas as conversas da empresa numa tela só: WhatsApp, Instagram, Telegram, e-mail e site.',
         site='ochatz.com.br'),
    dict(id='catalogo', nome='Catálogo Plus', nicho='Lojas e distribuidores', logo='catalogo.png',
         texto='Catálogo online com carrinho. O cliente abre o link, monta o pedido e envia, '
               'sem precisar instalar nada.',
         site='seucatalogoplus.com.br'),
    dict(id='automax', nome='AUTOMAX + OTTO', nicho='Automação', logo='automax.png',
         texto='Automações sob medida e o OTTO, uma IA que recebe os pedidos pelo WhatsApp.',
         site='oautomax.com.br'),
    dict(id='goleads', nome='GoLeads', nicho='Prospecção', logo='goleads.png',
         texto='Encontra empresas por nicho e região e já manda a primeira mensagem pelo WhatsApp.',
         site='ogoleads.com.br'),
    dict(id='healthy', nome='Healthy Ecom', nicho='E-commerce', logo='healthy.png',
         texto='A loja virtual e os marketplaces no mesmo painel, com estoque, pedidos, notas fiscais '
               'e financeiro.',
         site='healthy-ecom.digivols.com.br'),
]

PESSOAIS = [
    dict(id='gambito', nome='Gambito Eterno', tipo='jogo',
         texto='Um xadrez com cartas e peças diferentes, no estilo roguelike, com um desafio novo todo dia.',
         site='jogo-xadrez.digivols.com.br'),
    dict(id='investidor', nome='Investidor', tipo='finanças',
         texto='Assistente que acompanha a bolsa brasileira e a americana comparando a análise de vários modelos de IA.',
         site='lucasaraujo-dev.com/investidor'),
    dict(id='innobyte', nome='InnoByte Shop', tipo='loja',
         texto='Minha loja de produtos de tecnologia, com gestão própria e catálogo puxado direto dos fornecedores.',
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
        _inst[chave].recalcTimestamp = False   # sem data de gravação: o mesmo texto gera o mesmo SVG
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
    f = TTFont(buf, recalcTimestamp=False)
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


# ─── Logo andando ────────────────────────────────────────────────────────────
#
# As seis silhuetas da logo andam de verdade. Nos bípedes o tronco da logo fica e as pernas
# (e o braço solto) viram membros articulados: quadril, joelho e tornozelo, ombro e cotovelo,
# cada junta com o seu ângulo animado. No macaco as próprias patas da logo são recortadas e
# giram no quadril e no ombro, como recorte de papel. Coordenadas no recorte 3x da logo.

PASSO_CHAO = 358     # linha do chão no recorte 3x
AMOSTRAS = 32        # quadros-chave por ciclo de passada
PASSADA = 1.1        # segundos por ciclo (dois passos)

# Ciclo de uma perna em 8 fases: (coxa à frente°, flexão do joelho°, pé: ponta para baixo +°).
# contato · carga · apoio · impulso · perna atrás · sobe · cruza · estica
CICLO_PERNA = [(24, 4, -14), (14, 16, 0), (2, 8, 0), (-12, 4, 6), (-22, 10, 26), (-12, 44, 22), (8, 60, 6),
               (22, 24, -10)]


def _suave(chaves, fase):
    """Catmull-Rom periódico: AMOSTRAS valores a partir das chaves, começando em `fase`."""
    k, out = len(chaves), []
    for j in range(AMOSTRAS):
        u = (j / AMOSTRAS + fase) % 1 * k
        i, t = int(u), u - int(u)
        p0, p1, p2, p3 = (chaves[(i + d) % k] for d in (-1, 0, 1, 2))
        out.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                         + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def _girar(x, y, graus):
    a = math.radians(graus)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def _anima(tipo, valores, inicio):
    v = ';'.join(valores + valores[:1])
    return (f'<animateTransform attributeName="transform" type="{tipo}" values="{v}" dur="{PASSADA}s" '
            f'begin="{inicio}" repeatCount="indefinite"/>')


def _gira(angulos, inicio):
    return _anima('rotate', [f'{a:.1f}' for a in angulos], inicio)


def _capsula(L, w0, w1):
    r0, r1 = w0 / 2, w1 / 2
    return (f'M{-r0:.1f} 0A{r0:.1f} {r0:.1f} 0 0 1 {r0:.1f} 0L{r1:.1f} {L:.1f}'
            f'A{r1:.1f} {r1:.1f} 0 0 1 {-r1:.1f} {L:.1f}Z')


def _pe(F, r):
    pts = [(-r * .95, -r * .7), (r * .5, -r * .95), (F * .78, -r * .45), (F, r * .1), (F * .97, r * .8),
           (-r * 1.1, r * .8)]
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'


def _png(alpha):
    buf = io.BytesIO()
    Image.merge('LA', (Image.new('L', alpha.size, 255), alpha)).save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def _poligonos(tam, polis, recorte_y=None):
    m = Image.new('L', tam, 0)
    d = ImageDraw.Draw(m)
    for p in polis:
        d.polygon(p, fill=255)
    if recorte_y is not None:
        d.rectangle([0, 0, tam[0], recorte_y - 1], fill=0)
    return m


class _Membro:
    """Dois segmentos (coxa e canela, ou braço e antebraço) e, nas pernas, o pé."""

    def __init__(self, raiz, L1, L2, larg, a1, a2, a3=None, F=0, longe=False):
        self.raiz, self.L1, self.L2, self.larg = raiz, L1, L2, larg
        self.a1, self.a2, self.a3, self.F, self.longe = a1, a2, a3, F, longe

    def ponto_baixo(self, j):
        """Altura do ponto mais baixo da sola na amostra j (relativa ao quadril)."""
        a1, a2, r = self.a1[j], self.a2[j], self.larg[2] / 2
        y = _girar(0, self.L1, a1)[1] + _girar(0, self.L2, a1 + a2)[1]
        return max(y + _girar(px, r * .8, a1 + a2 + self.a3[j])[1] for px in (-r * 1.1, self.F * .97))

    def svg(self, cor, inicio):
        w0, w1, w2 = self.larg
        ponta = ''
        if self.a3 is not None:
            ponta = (f'<g transform="translate(0 {self.L2:.1f})"><g>{_gira(self.a3, inicio)}'
                     f'<path d="{_pe(self.F, w2 / 2)}" fill="{cor}" stroke="{cor}" stroke-width="3" '
                     f'stroke-linejoin="round"/></g></g>')
        return (f'<g transform="translate({self.raiz[0]} {self.raiz[1]})"><g>{_gira(self.a1, inicio)}'
                f'<path d="{_capsula(self.L1, w0, w1)}" fill="{cor}"/>'
                f'<g transform="translate(0 {self.L1:.1f})"><g>{_gira(self.a2, inicio)}'
                f'<path d="{_capsula(self.L2, w1, w2)}" fill="{cor}"/>{ponta}</g></g></g></g>')


def _perna(raiz, Lt, larg, fase, base, amp):
    coxa, joelho, pe = (_suave([c[n] for c in CICLO_PERNA], fase) for n in range(3))
    a1 = [-(base[0] + amp * x) for x in coxa]           # SVG gira no sentido horário: à frente é negativo
    a2 = [base[1] + amp * x for x in joelho]
    a3 = [p - (q + r) for p, q, r in zip(pe, a1, a2)]   # o pé guarda o ângulo absoluto (fica plano no chão)
    return _Membro(raiz, Lt * .5, Lt * .5, larg, a1, a2, a3, F=Lt * .36, longe=fase == .5)


def _braco(raiz, L, fase, base, amp):
    frente = [base - amp * x for x in _suave([c[0] for c in CICLO_PERNA], fase)]   # oposto à perna do lado
    a1 = [-x for x in frente]
    a2 = [-(10 + 18 * max(0, x - base + 8) / 28) for x in frente]
    return _Membro(raiz, L[0], L[1], (24, 19, 16), a1, a2, longe=fase == .5)


def bipede(i, quadril, pelve=None, apagar=(), ombro=None, braco=None, base=(0, 0), base_braco=0, amp_braco=.8,
           so_braco_de_tras=False, larg=(42, 28, 21)):
    """Tronco da logo + pernas articuladas a partir de `quadril`; `pelve` arredonda a bacia."""
    alpha = Image.open(os.path.join(AQUI, 'logo-evolucao', f'fig{i}.png')).convert('RGBA').getchannel('A')
    w, h = alpha.size
    hx, hy = quadril
    d = ImageDraw.Draw(alpha)
    d.rectangle([0, int(hy + (pelve[1] * .35 if pelve else 0)), w, h], fill=0)
    for p in apagar:
        d.polygon(p, fill=0)
    Lt = (PASSO_CHAO - hy - larg[2] * .4) / .985
    membros = [_perna(quadril, Lt, larg, f, base, 1.0) for f in (0, .5)]
    if ombro:
        membros += [_braco(ombro, braco, f, base_braco, amp_braco) for f in ((.5,) if so_braco_de_tras else (0, .5))]
    extra = f'<ellipse cx="{hx}" cy="{hy}" rx="{pelve[0]}" ry="{pelve[1]}" fill="#fff"/>' if pelve else ''
    pernas = membros[:2]
    sobe = [PASSO_CHAO - max(m.raiz[1] + m.ponto_baixo(j) for m in pernas) for j in range(AMOSTRAS)]
    return dict(w=w, tronco=_png(alpha), extra=extra, membros=membros, recortes=[], sobe=sobe)


def quadrupede(i, patas, balanco=2.5):
    """patas: (polígono, pivô, y do corte, amplitude°, fase, de trás?)."""
    alpha = Image.open(os.path.join(AQUI, 'logo-evolucao', f'fig{i}.png')).convert('RGBA').getchannel('A')
    w, h = alpha.size
    tronco = alpha.copy()
    recortes = []
    for poli, piv, corte, amp, fase, longe in patas:
        tronco = ImageChops.multiply(tronco, ImageChops.invert(_poligonos(alpha.size, [poli], corte)))
        pata = ImageChops.multiply(alpha, _poligonos(alpha.size, [poli], piv[1] - 4))   # sobra encaixada no tronco
        x0, y0, x1, y1 = pata.getbbox()
        recortes.append(dict(png=_png(pata.crop((x0, y0, x1, y1))), x=x0 - piv[0], y=y0 - piv[1], w=x1 - x0,
                             h=y1 - y0, piv=piv, longe=longe,
                             ang=[amp * math.sin(2 * math.pi * (j / AMOSTRAS + fase)) for j in range(AMOSTRAS)]))
    sobe = [-balanco * (.5 - .5 * math.cos(4 * math.pi * j / AMOSTRAS)) for j in range(AMOSTRAS)]
    return dict(w=w, tronco=_png(tronco), extra='', membros=[], recortes=recortes, sobe=sobe)


def andarilhos():
    return [
        quadrupede(0, [
            ([(0, 288), (63, 288), (63, 362), (0, 362)], (44, 288), 298, 11, 0, True),
            ([(64, 284), (116, 284), (116, 362), (64, 362)], (78, 284), 298, 11, .5, False),
            ([(108, 278), (158, 278), (171, 330), (176, 362), (108, 362)], (136, 268), 290, 9, .25, False),
            ([(158, 278), (200, 278), (200, 332), (171, 332)], (168, 270), 290, 9, .75, True),
        ]),
        bipede(1, (45, 266), pelve=(33, 20), apagar=[[(79, 204), (125, 204), (125, 250), (70, 250), (67, 224)]],
               ombro=(60, 190), braco=(32, 30), base=(10, 10), base_braco=22, amp_braco=.7),
        bipede(2, (67, 258), pelve=(31, 19), apagar=[[(88, 186), (132, 186), (132, 250), (86, 250)]],
               ombro=(72, 160), braco=(47, 44), base=(4, 6), base_braco=12),
        bipede(3, (70, 262), pelve=(25.5, 16)),
        bipede(4, (60, 242), pelve=(30, 19), apagar=[[(76, 156), (125, 156), (125, 208), (76, 208)]],
               ombro=(56, 112), braco=(50, 48), base_braco=4),
        bipede(5, (68, 236), apagar=[[(0, 190), (26, 190), (30, 196), (32, 242), (0, 242)]],
               ombro=(22, 112), braco=(56, 52), base_braco=-4, so_braco_de_tras=True),
    ]


def andarilho(f, fase, cor_frente='#ffffff', cor_tras='#a9b8b5'):
    inicio = f'{-fase * PASSADA:.3f}s'

    def pata(r):
        return (f'<g transform="translate({r["piv"][0]} {r["piv"][1]})"><g>{_gira(r["ang"], inicio)}'
                f'<image href="data:image/png;base64,{r["png"]}" x="{r["x"]}" y="{r["y"]}" width="{r["w"]}" '
                f'height="{r["h"]}"/></g></g>')

    return ''.join([f'<g>{_anima("translate", [f"0 {y:.2f}" for y in f["sobe"]], inicio)}',
                    *[m.svg(cor_tras, inicio) for m in f['membros'] if m.longe],
                    *[pata(r) for r in f['recortes'] if r['longe']],
                    f'<image href="data:image/png;base64,{f["tronco"]}" width="{f["w"]}" height="393"/>',
                    f['extra'],
                    *[pata(r) for r in f['recortes'] if not r['longe']],
                    *[m.svg(cor_frente, inicio) for m in f['membros'] if not m.longe],
                    '</g>'])


def marcha(s, x_ini, base, espaco=54, altura=78):
    """A logo da Digivolution andando: seis silhuetas, cada uma no seu passo, sobre um chão que corre."""
    escala = altura / 362
    # Velocidade do chão = a do pé de apoio da figura do meio, para o pé não "patinar".
    vel = 2 * 116 * math.sin(math.radians(23)) * 2 * escala / PASSADA
    x_fim = x_ini + 5 * espaco
    s.defs.append(f'<linearGradient id="chao" gradientUnits="userSpaceOnUse" x1="{x_ini - 40}" y1="0" '
                  f'x2="{x_fim + 40}" y2="0"><stop offset="0" stop-color="{VERDE}" stop-opacity="0"/>'
                  f'<stop offset=".15" stop-color="{VERDE}"/><stop offset=".85" stop-color="{VERDE}"/>'
                  f'<stop offset="1" stop-color="{VERDE}" stop-opacity="0"/></linearGradient>')
    periodo = 18
    partes = [f'<line x1="{x_ini - 40}" y1="{base + 1.5}" x2="{x_fim + 40}" y2="{base + 1.5}" stroke="url(#chao)" '
              f'stroke-width="1.5" opacity=".55"/>',
              f'<line x1="{x_ini - 40}" y1="{base + 5}" x2="{x_fim + 40}" y2="{base + 5}" stroke="url(#chao)" '
              f'stroke-width="2" stroke-dasharray="4 {periodo - 4}" opacity=".8">'
              f'<animate attributeName="stroke-dashoffset" values="0;{periodo}" dur="{periodo / vel:.3f}s" '
              f'repeatCount="indefinite"/></line>']
    for k, f in enumerate(andarilhos()):
        x = x_ini + k * espaco - f['w'] * escala / 2
        partes.append(f'<g transform="translate({x:.1f} {base - PASSO_CHAO * escala:.1f}) scale({escala:.4f})">'
                      f'{andarilho(f, fase=(k * .37) % 1)}</g>')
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
    linhas = quebrar(p['texto'], 'grotesk', 400, 20, W - 72)
    assert len(linhas) <= 2, f'{p["id"]}: texto passa de duas linhas e encosta no rodapé'
    for i, linha in enumerate(linhas):
        s.add(s.texto(36, 146 + i * 29, linha, ('grotesk', 400), 20, TEXTO_2))
    s.add(f'<rect x="36" y="208" width="14" height="2" fill="{VERDE}"/>',
          s.texto(58, 214, 'No ar', ('grotesk', 500), 15, VERDE),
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
    dict(quando='SENAI', titulo='Aprendiz',
         texto='Curso de aprendizagem industrial. Foi o meu primeiro contato com a indústria.'),
    dict(quando='Grupo Bauminas  ·  terceirizado', titulo='Portaria',
         texto='Um ano na portaria, lidando com o público o dia inteiro. Foi onde eu mais aprendi sobre atendimento.'),
    dict(quando='Grupo Bauminas  ·  contratado', titulo='Operação',
         texto='Passei por PCP, PCM, qualidade e expedição. Liderava equipe, planejava a operação, conduzia o DDS '
               'e apresentava os resultados nas reuniões.'),
    dict(quando='Vip Tecnologia', titulo='Suporte e redes',
         texto='Redes, infraestrutura, suporte técnico, manutenção de computadores e eletrônica, até maio de 2026.'),
    dict(quando='Digivolution  ·  hoje', titulo='Fundador',
         texto='Criei a Digivolution e desenvolvo os sistemas da empresa, da primeira conversa com o cliente '
               'até a manutenção.'),
]


def trajetoria():
    """Linha do tempo em cinco etapas e, embaixo, uma esteira onde as caixas viram pontos de luz."""
    W, H, topo, passo = 1200, 640, 58, 102
    s = Svg(W, H, 'De onde eu venho: SENAI, portaria e operação no Grupo Bauminas, suporte e redes na Vip '
                  'Tecnologia e hoje fundador da Digivolution')
    rnd = random.Random(500)
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{CARTAO}" stroke="{BORDA}" stroke-width="1.5"/>',
          cometa(1, 1, W - 2, H - 2, 22, 16, 2.0, tam=60))

    xp, xt, xd = 62, 96, 420          # ponto da linha do tempo, título, texto
    ys = [topo + k * passo for k in range(len(TRAJETORIA))]
    s.add(f'<line x1="{xp}" y1="{ys[0] + 22}" x2="{xp}" y2="{ys[-1] + 22}" stroke="{BORDA}" stroke-width="2"/>',
          f'<line x1="{xp}" y1="{ys[0] + 22}" x2="{xp}" y2="{ys[-1] + 22}" stroke="{VERDE}" stroke-width="2" '
          f'stroke-linecap="round" pathLength="100" stroke-dasharray="18 82">'
          f'<animate attributeName="stroke-dashoffset" values="18;-100" dur="5s" repeatCount="indefinite"/></line>')
    for k, (y0, item) in enumerate(zip(ys, TRAJETORIA)):
        ultimo = k == len(TRAJETORIA) - 1
        if k:
            s.add(f'<line x1="{xt}" y1="{y0 - 22}" x2="{W - 48}" y2="{y0 - 22}" stroke="{BORDA}" stroke-width="1"/>')
        if ultimo:
            s.add(f'<circle cx="{xp}" cy="{y0 + 22}" r="7" fill="none" stroke="{VERDE}" stroke-width="2">'
                  f'<animate attributeName="r" values="7;16" dur="2.2s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values=".9;0" dur="2.2s" repeatCount="indefinite"/></circle>',
                  f'<circle cx="{xp}" cy="{y0 + 22}" r="7" fill="{VERDE}"/>')
        else:
            s.add(f'<circle cx="{xp}" cy="{y0 + 22}" r="6" fill="{CARTAO}" stroke="{VERDE}" stroke-width="2"/>')
        s.add(f'<g class="sobe" style="animation-delay:{.1 + k * .1:.2f}s">',
              s.texto(xt, y0 + 6, item['quando'], ('grotesk', 500), 15, CINZA),
              s.texto(xt - 1, y0 + 40, item['titulo'], ('outfit', 700), 28, TEXTO))
        linhas = quebrar(item['texto'], 'grotesk', 400, 19, W - 48 - xd)
        assert len(linhas) <= 2, item['titulo']
        for i, l in enumerate(linhas):
            s.add(s.texto(xd, y0 + 14 + i * 28, l, ('grotesk', 400), 19, TEXTO_2))
        s.add('</g>')

    # Esteira: trilho com roletes andando e caixas que viram luz no fim.
    y_trilho, x_ini, x_fim = 600, 48, 860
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
    s = Svg(W, H, 'Precisa de um sistema para a sua empresa? Me chama no LinkedIn ou por e-mail.')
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
          s.texto(W / 2, 92, 'Precisa de um sistema para a sua empresa?', ('outfit', 700), 42, TEXTO, ancora='middle'),
          s.texto(W / 2, 134, 'Me chama no LinkedIn ou por e-mail. Os links estão aqui embaixo.', ('grotesk', 400), 22, TEXTO_2, ancora='middle'),
          '</g>')
    s.salvar('chamada.svg')


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    cabecalho()
    for modo in ('escuro', 'claro'):
        secao('produtos', 'O que eu toco hoje', 'os sistemas da Digivolution', modo)
        secao('pessoais', 'Projetos pessoais', 'o que eu faço por conta própria', modo)
        secao('trajetoria', 'De onde eu venho', 'antes da Digivolution', modo)
    trajetoria()
    for k, p in enumerate(PRODUTOS):
        cartao_produto(p, k)
    for k, p in enumerate(PESSOAIS):
        linha_pessoal(p, k)
    for k, c in enumerate(CONTATOS):
        botao(c, k)
    chamada()
