"""Peças comuns das artes do README: fontes embutidas, montador de SVG e enfeites animados.

Cada arte é um SVG fechado em si (fontes recortadas, fotos e logos em base64), porque o GitHub mostra
o SVG como imagem e imagem não busca nada de fora.
"""
import base64
import io
import json
import math
import os
import re

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SAIDA = os.path.join(RAIZ, 'assets')

ARQUIVOS = {
    'fraunces': 'Fraunces.woff2',
    'fraunces-it': 'Fraunces-Italic.woff2',
    'figtree': 'Figtree.woff2',
    'archivo': 'Archivo.woff2',
    'mono': 'JetBrainsMono.woff2',
    'bricolage': 'BricolageGrotesque.woff2',
    'outfit': 'Outfit.ttf',
    'grotesk': 'SpaceGrotesk.ttf',
    'pressstart': 'PressStart2P.woff2',   # só o nome do topo, no GitHub
}


def F(nome, **eixos):
    """Uma fonte num ponto fixo dos eixos, ex.: F('fraunces', wght=600, opsz=144)."""
    return nome, tuple(sorted(eixos.items()))


# ─── Fontes ──────────────────────────────────────────────────────────────────

_inst = {}


def _instancia(fonte):
    if fonte not in _inst:
        nome, eixos = fonte
        f = TTFont(os.path.join(AQUI, 'fontes', ARQUIVOS[nome]), recalcTimestamp=False)
        if 'fvar' in f:   # fonte estática (ex.: Instrument Serif) já vem num ponto só
            pinos = {a.axisTag: a.defaultValue for a in f['fvar'].axes}
            pinos.update(dict(eixos))
            f = instancer.instantiateVariableFont(f, pinos)
        f.recalcTimestamp = False   # sem data de gravação: o mesmo texto gera o mesmo SVG
        _inst[fonte] = f
    return _inst[fonte]


def medir(texto, fonte, tam, espaco=0.0):
    """Largura do texto em px. `espaco` em em, como o letter-spacing do CSS."""
    f = _instancia(fonte)
    cmap, hmtx, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    larg = sum(hmtx[cmap.get(ord(ch), '.notdef')][0] for ch in texto)
    return larg * tam / upm + espaco * tam * len(texto)


def quebrar(texto, fonte, tam, largura, espaco=0.0):
    linhas, atual = [], ''
    for palavra in texto.split():
        teste = (atual + ' ' + palavra).strip()
        if medir(teste, fonte, tam, espaco) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _font_face(familia, fonte, chars):
    buf = io.BytesIO()
    _instancia(fonte).save(buf)
    buf.seek(0)
    f = TTFont(buf, recalcTimestamp=False)
    faltando = {c for c in chars if ord(c) not in f.getBestCmap() and c not in ' \n'}
    assert not faltando, f'{fonte[0]} não tem {faltando}'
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
    return f"@font-face{{font-family:'{familia}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def imagem_b64(caminho, largura=None, formato='WEBP', qualidade=82):
    im = Image.open(caminho)
    if largura and im.size[0] > largura:
        im = im.resize((largura, round(im.size[1] * largura / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    if formato == 'PNG':
        im.save(buf, 'PNG', optimize=True)
    else:
        im.save(buf, 'WEBP', quality=qualidade, method=6)
    return f'data:image/{formato.lower()};base64,' + base64.b64encode(buf.getvalue()).decode(), im.size


# ─── Montador de SVG ─────────────────────────────────────────────────────────

CSS_BASE = """
.sobe{animation:sobe .9s cubic-bezier(.2,.7,.2,1) both}
@keyframes sobe{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.aparece{animation:aparece .8s ease both}
@keyframes aparece{from{opacity:0}to{opacity:1}}
.cursor{animation:cursor 1s steps(1) infinite}
@keyframes cursor{50%{opacity:0}}
.pisca{animation:pisca 1.2s ease-in-out infinite}
@keyframes pisca{0%,100%{opacity:1}50%{opacity:.15}}
.gira{transform-box:fill-box;transform-origin:center;animation:gira 6s linear infinite}
@keyframes gira{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Svg:
    def __init__(self, w, h, titulo, fundo=None, raio=26, borda=None):
        self.w, self.h, self.titulo = w, h, titulo
        self.defs, self.corpo, self.css = [], [], [CSS_BASE]
        self.familias, self.usado = {}, {}
        self.ids = 0
        if fundo:
            self.defs.append(f'<clipPath id="moldura"><rect width="{w}" height="{h}" rx="{raio}"/></clipPath>')
            self.corpo.append(f'<rect width="{w}" height="{h}" rx="{raio}" fill="{fundo}"/>')
        self.borda = (raio, borda) if borda else None

    def ajustar_altura(self):
        """Refaz a moldura depois de mudar `h` (artes com altura que depende do texto)."""
        for lista in (self.defs, self.corpo):
            lista[0] = re.sub(r'(<rect width="[^"]+" height=")[^"]+', rf'\g<1>{self.h}', lista[0], count=1)

    def novo_id(self, prefixo='i'):
        self.ids += 1
        return f'{prefixo}{self.ids}'

    def _familia(self, fonte):
        if fonte not in self.familias:
            self.familias[fonte] = f'F{len(self.familias)}'
        return self.familias[fonte]

    def texto(self, x, y, s, fonte, tam, cor, ancora='start', espaco=0.0, extra=''):
        fam = self._familia(fonte)
        self.usado.setdefault(fonte, set()).update(s)
        ls = f' letter-spacing="{espaco * tam:.2f}"' if espaco else ''
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{tam}" fill="{cor}" '
                f'text-anchor="{ancora}"{ls}{" " + extra if extra else ""}>{esc(s)}</text>')

    def linha(self, x, y, partes, tam, ancora='start', espaco=0.0):
        """Uma linha com trechos em fontes/cores diferentes: partes = [(texto, fonte, cor[, dx]), ...]."""
        partes = [p if len(p) == 4 else (*p, 0) for p in partes]   # 4º item: ajuste fino de x (kerning)
        largs = [medir(t, f, tam, espaco) + dx for t, f, _, dx in partes]
        total = sum(largs)
        x0 = x - (total / 2 if ancora == 'middle' else total if ancora == 'end' else 0)
        out = []
        for (t, f, c, dx), l in zip(partes, largs):
            out.append(self.texto(x0 + dx, y, t, f, tam, c, espaco=espaco))
            x0 += l
        return ''.join(out)

    def paragrafo(self, x, y, texto, fonte, tam, cor, largura, entrelinha=1.5, ancora='start', max_linhas=None):
        linhas = quebrar(texto, fonte, tam, largura)
        if max_linhas:
            assert len(linhas) <= max_linhas, f'texto passou de {max_linhas} linhas: {texto[:40]}…'
        return ''.join(self.texto(x, y + i * tam * entrelinha, l, fonte, tam, cor, ancora)
                       for i, l in enumerate(linhas)), len(linhas)

    def add(self, *partes):
        self.corpo.extend(partes)

    def render(self):
        faces = [_font_face(self.familias[k], k, v) for k, v in self.usado.items()]
        borda = ''
        if self.borda:
            r, c = self.borda
            borda = (f'<rect x=".75" y=".75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="{r}" fill="none" '
                     f'stroke="{c}" stroke-width="1.5"/>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{esc(self.titulo)}"><title>{esc(self.titulo)}</title>'
                f'<style>{"".join(faces)}{"".join(self.css)}</style>'
                f'<defs>{"".join(self.defs)}</defs><g clip-path="url(#moldura)">{"".join(self.corpo)}</g>'
                f'{borda}</svg>')

    def salvar(self, nome):
        caminho = os.path.join(SAIDA, nome)
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(self.render())
        print(f'{nome:28s} {os.path.getsize(caminho) // 1024:4d} KB')


# ─── Enfeites ────────────────────────────────────────────────────────────────

def seta(x, y, cor, tam=12, largura=1.8):
    """Seta ↗ desenhada (as fontes recortadas não têm o caractere)."""
    t = tam
    return (f'<path d="M{x:.1f} {y:.1f}l{t:.1f} {-t:.1f}M{x + t * .3:.1f} {y - t:.1f}h{t * .7:.1f}v{t * .7:.1f}" '
            f'fill="none" stroke="{cor}" stroke-width="{largura}" stroke-linecap="round" stroke-linejoin="round"/>')


def cometa(x, y, w, h, rx, dur, atraso, cor, tam=80, opacidade=.9):
    """Luz que percorre a borda de um cartão."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="{cor}" '
            f'stroke-width="1.6" stroke-linecap="round" pathLength="1000" stroke-dasharray="{tam} {1000 - tam}" '
            f'opacity="{opacidade}"><animate attributeName="stroke-dashoffset" values="1000;0" dur="{dur}s" '
            f'begin="{-atraso}s" repeatCount="indefinite"/></rect>')


def faiscas(rnd, n, x0, y0, x1, y1, cor, dur=(9, 16)):
    """Riscos curtos de luz que derivam devagar, como no topo do site."""
    out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        ang = rnd.uniform(0, math.pi)
        L = rnd.uniform(4, 13)
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        d = rnd.uniform(*dur)
        sobe = rnd.uniform(18, 46)
        op = rnd.uniform(.25, .7)
        out.append(f'<line x1="{x - dx:.1f}" y1="{y - dy:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" stroke="{cor}" '
                   f'stroke-width="1.1" stroke-linecap="round" opacity="0">'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;{rnd.uniform(-12, 12):.1f} {-sobe:.1f}" '
                   f'dur="{d:.1f}s" begin="{-rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;{op:.2f};0" dur="{d:.1f}s" '
                   f'begin="{-rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></line>')
    return ''.join(out)


_ASSINATURA = None


def assinatura(s, x, y, altura, cor, peso='forte', ciclo=10.0, escrita=2.2, atraso=0.0, largura_pena=None):
    """A assinatura do Lucas se escrevendo: a linha do meio do traço serve de máscara e anda com o tempo.
    Escreve, fica um tempo, some e escreve de novo (`ciclo` segundos)."""
    global _ASSINATURA
    if _ASSINATURA is None:
        with open(os.path.join(AQUI, 'assinatura.json'), encoding='utf-8') as f:
            _ASSINATURA = json.load(f)
    a = _ASSINATURA
    _, _, vw, vh = map(float, a['viewBox'].split())
    esc_ = altura / vh
    mid = s.novo_id('ass')
    pena = largura_pena or (26 if peso == 'forte' else 16)
    k1 = escrita / ciclo
    k_some = max(k1 + .05, 1 - 1.2 / ciclo)
    s.defs.append(
        f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="{vw + 40}" height="{vh + 40}">'
        f'<path d="{a["centro"]}" pathLength="1" fill="none" stroke="#fff" stroke-width="{pena}" '
        f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 2" stroke-dashoffset="1.05">'
        f'<animate attributeName="stroke-dashoffset" values="1.05;1.05;0;0;1.05" '
        f'keyTimes="0;{atraso / ciclo:.4f};{(atraso + escrita) / ciclo:.4f};{k_some + .06:.4f};1" '
        f'dur="{ciclo}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="0 0 1 1;.45 .05 .35 1;0 0 1 1;0 0 1 1"/></path></mask>')
    some = (f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{k_some:.4f};{k_some + .05:.4f};.995;1" '
            f'dur="{ciclo}s" repeatCount="indefinite"/>')
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({esc_:.4f})">{some}'
            f'<path d="{a[peso]}" fill="{cor}" mask="url(#{mid})"/></g>'), vw * esc_
