"""A logo da Digivolution andando (as seis silhuetas da marcha da evolução, com pernas articuladas)."""
import base64
import io
import math
import os

from PIL import Image, ImageChops, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))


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


def marcha(s, x_ini, base, espaco=54, altura=78, cor='#2dd4bf'):
    """A logo da Digivolution andando: seis silhuetas, cada uma no seu passo, sobre um chão que corre."""
    escala = altura / 362
    # Velocidade do chão = a do pé de apoio da figura do meio, para o pé não "patinar".
    vel = 2 * 116 * math.sin(math.radians(23)) * 2 * escala / PASSADA
    x_fim = x_ini + 5 * espaco
    s.defs.append(f'<linearGradient id="chao" gradientUnits="userSpaceOnUse" x1="{x_ini - 40}" y1="0" '
                  f'x2="{x_fim + 40}" y2="0"><stop offset="0" stop-color="{cor}" stop-opacity="0"/>'
                  f'<stop offset=".15" stop-color="{cor}"/><stop offset=".85" stop-color="{cor}"/>'
                  f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>')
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
