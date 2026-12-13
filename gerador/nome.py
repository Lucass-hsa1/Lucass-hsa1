"""O nome grande do topo ("Lucas" / "Araújo") no estilo arcade 8 bits. Ocupa a coluna da esquerda, entre o
"25 anos · Minas Gerais" e a frase que se escreve sozinha. Os outros estilos testados (blocos, CRT, LED, glitch,
neon) ficaram de fora a pedido do Lucas."""
from base import F, medir

ESQ, LARG = 67, 500          # x da coluna e largura máxima do nome
TOPO, BAIXO = 194, 412       # faixa vertical livre


def mover(valores, ciclo, tempos, discreto=False, splines=None, inicio=0.0):
    """animateTransform translate em laço; valores = [(dx, dy), ...]."""
    v = ';'.join(f'{x:.1f} {y:.1f}' for x, y in valores)
    kt = ';'.join(f'{min(1, max(0, t / ciclo)):.4f}' for t in tempos)
    modo = ' calcMode="discrete"' if discreto else (f' calcMode="spline" keySplines="{";".join(splines)}"' if splines else '')
    ini = f' begin="{inicio:.2f}s"' if inicio else ''
    return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{kt}"{modo} '
            f'dur="{ciclo}s"{ini} repeatCount="indefinite"/>')


def letras(s, x, y, texto, fonte, tam, esp=0.0):
    """[(letra, x)] com o avanço real de cada letra."""
    out = []
    for ch in texto:
        out.append((ch, x))
        x += medir(ch, fonte, tam, esp)
    return out


# ─── Arcade: Press Start 2P com extrusão em degraus e a onda de pulo ───────

def pixel_acento(x, y, px, cor):
    """Acento agudo de 2 pixels em degrau, 1 pixel acima da letra (a letra tem 7 de altura)."""
    return (f'<path d="M{x + 3 * px:.1f} {y - 9 * px:.1f}h{2 * px:.1f}v{px:.1f}h{-2 * px:.1f}z'
            f'M{x + 4 * px:.1f} {y - 10 * px:.1f}h{2 * px:.1f}v{px:.1f}h{-2 * px:.1f}z" fill="{cor}"/>')


def arcade(s, t):
    f = F('pressstart')
    # em pixels da fonte: 7 da letra + 2 de sombra + 1 + 2 do acento + 1 + 7 + 2
    px = min(LARG / 48, (BAIXO - TOPO) / 22)
    tam = px * 8
    y1 = TOPO + 7 * px
    y2 = y1 + 13 * px
    o = [s.texto(ESQ + LARG - 10, 172, '1UP', f, 13, t['destaque'], ancora='end',
                 extra='class="pisca" style="animation-duration:1.1s"')]
    camadas = {
        'LUCAS': (y1, t['texto'], ['#59606f', '#3d4250', '#292d37', '#1d2028']),
        'ARAÚJO': (y2, t['destaque'], ['#c2701a', '#8f4f0f', '#5e330a', '#3b2108']),
    }
    k = 0
    for palavra, (y, cor, sombras) in camadas.items():
        for ch, x in letras(s, ESQ, y, palavra.replace('Ú', 'U'), f, tam):
            acento = palavra == 'ARAÚJO' and x == letras(s, ESQ, y, 'ARAU', f, tam)[3][1]
            t0 = .25 + k * .1
            onda = 3.2 + k * .07
            g = [f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t0:.2f}s" fill="freeze"/><g>',
                 mover([(0, 0), (0, -px), (0, -px), (0, 0), (0, 0)], 4.2, [0, .08, .16, .24, 4.2],
                       discreto=True, inicio=onda)]
            for j, c in reversed(list(enumerate(sombras))):        # do fundo pra frente
                d = (j + 1) * px * .5
                g.append(s.texto(x + d, y + d, ch, f, tam, c))
                if acento and j == 0:   # o acento ganha só a primeira sombra, senão encosta na letra
                    g.append(pixel_acento(x + d, y + d, px, c))
            g.append(s.texto(x, y, ch, f, tam, cor))
            if acento:
                g.append(pixel_acento(x, y, px, cor))
            o.append(''.join(g) + '</g></g>')
            k += 1
    return ''.join(o)
