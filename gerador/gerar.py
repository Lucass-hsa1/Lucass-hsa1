#!/usr/bin/env python3
"""Gera as artes animadas do README (assets/*.svg).

O perfil conta a trajetória em capítulos, como o portfólio (lucasaraujo-dev.com): cada etapa tem o seu visual,
com as mesmas cores e fontes do site. Tudo fica embutido em cada SVG (ver base.py).

    python3 -I gerador/gerar.py
"""
import datetime
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I não põe a pasta do script no caminho

from andar import marcha  # noqa: E402
from nome import arcade  # noqa: E402
from base import AQUI, SAIDA, F, Svg, assinatura, cometa, faiscas, imagem_b64, medir, quebrar, seta  # noqa: E402

# ─── Temas (iguais aos [data-tema] do site) ─────────────────────────────────

LUCAS = dict(fundo='#0e1117', cartao='#141821', cartao2='#1a1f2a', borda='#232936', borda2='#323a4c',
             texto='#efe9dd', texto2='#c9c2b4', cinza='#8b8f98', destaque='#f2a33a', destaque2='#f7bd68')
INDUSTRIA = dict(fundo='#efebe3', cartao='#e8e3d8', cartao2='#ded8ca', borda='#d3ccbe', borda2='#b9b09f',
                 texto='#1a1814', texto2='#48443c', cinza='#7a7469', destaque='#ff5a1f', destaque2='#ff7a45')
TI = dict(fundo='#090c0b', cartao='#0e1311', cartao2='#141b18', borda='#1d2723', borda2='#2b3a33',
          texto='#d8e6dc', texto2='#a6bbad', cinza='#6b8174', destaque='#3ddc84', destaque2='#7cf0ae')
DIGI = dict(fundo='#070a0c', cartao='#0a0e10', cartao2='#0d1315', borda='#172024', borda2='#22302f',
            texto='#eef4f2', texto2='#c3d1ce', cinza='#7d9692', destaque='#2dd4bf', destaque2='#5eead4')
FACULDADE = dict(fundo='#f3f4ef', cartao='#eaece5', cartao2='#e0e3db', borda='#cfd3dc', borda2='#aab1c0',
                 texto='#14213d', texto2='#3c4760', cinza='#737c91', destaque='#2f4bff', destaque2='#5a70ff')

# Fontes de cada tema
SERIF = F('fraunces', wght=600, opsz=72)       # em 144 o "e" fecha e parece "c" quando o GitHub reduz a arte
SERIF_IT = F('fraunces-it', wght=600, opsz=72)
SERIF_PEQ = F('fraunces', wght=600, opsz=36)
SERIF_PEQ_IT = F('fraunces-it', wght=600, opsz=36)
SANS = F('figtree', wght=400)
SANS_MED = F('figtree', wght=500)
SANS_FORTE = F('figtree', wght=600)
MONO = F('mono', wght=400)
MONO_MED = F('mono', wght=500)
MONO_TIT = F('mono', wght=650)
PLACA = F('archivo', wght=820, wdth=118)
ARCHIVO = F('archivo', wght=400, wdth=100)
ARCHIVO_MED = F('archivo', wght=600, wdth=100)
OUTFIT = F('outfit', wght=600)
GROTESK = F('grotesk', wght=400)
GROTESK_MED = F('grotesk', wght=500)
BRICOLAGE = F('bricolage', wght=720)

SITE = 'https://lucasaraujo-dev.com'
IMAGENS = os.path.join(AQUI, 'imagens')   # foto e prints copiados do site (public/img, public/sistemas)

# ─── Conteúdo (os mesmos fatos do site, lib/content.ts) ──────────────────────

RESUMO = ('Trabalhei cinco anos na indústria, passei pela TI e hoje faço sistemas. Fundei a Digivolution, estou '
          'cursando Engenharia da Computação e, fora do trabalho, jogo RPG e cuido do meu homelab.')

AREAS = [
    ('PCP', 'Planejamento e controle da produção'),
    ('PCM', 'Planejamento e controle da manutenção'),
    ('Qualidade', 'Controle de qualidade'),
    ('Expedição', 'Carregamento e saída do produto'),
]
ROTINA = ['Liderava equipe', 'Planejava a operação', 'Conduzia o DDS', 'Apresentava os resultados nas reuniões']

FUNCOES_TI = ['redes e cabeamento', 'infraestrutura', 'suporte técnico', 'manutenção de computadores', 'eletrônica']

SISTEMAS = [
    ('probarber', 'ProBarber Manager', 'Barbearias', 'probarbermanager.com.br'),
    ('chatz', 'chatz', 'Atendimento', 'ochatz.com.br'),
    ('catalogo', 'Catálogo Plus', 'Lojas e distribuidores', 'seucatalogoplus.com.br'),
    ('automax', 'AUTOMAX + OTTO', 'Automação', 'oautomax.com.br'),
    ('goleads', 'GoLeads', 'Prospecção', 'ogoleads.com.br'),
    ('healthy', 'Healthy Ecom', 'E-commerce', 'healthy-ecom.digivols.com.br'),
]

PESSOAIS = [
    dict(id='gambito', nome='Gambito Eterno', tipo='Jogo', site='jogo-xadrez.digivols.com.br',
         texto='Um xadrez com cartas e peças diferentes, no estilo roguelike, com um desafio novo todo dia.'),
    dict(id='innobyte', nome='InnoByte Shop', tipo='Loja', site='innobyteshop.com.br',
         texto='Minha loja de produtos de tecnologia, com gestão própria e catálogo puxado direto dos fornecedores.'),
    dict(id='investidor', nome='Investidor', tipo='Uso pessoal', site=None,
         texto='Assistente que acompanha a bolsa brasileira e a americana comparando a análise de vários modelos '
               'de IA. Fica fechado, só eu uso.'),
]

CONTATOS = [
    dict(id='linkedin', rotulo='LinkedIn', icone='linkedin'),
    dict(id='portfolio', rotulo='Portfólio', icone='globo'),
    dict(id='email', rotulo='E-mail', icone='email'),
    dict(id='digivolution', rotulo='Digivolution', icone='seta'),
]

X0, X1 = 72, 1128   # margens de todas as artes (1200 de largura)


def anim(atributo, valores, ciclo, tempos=None, discreto=False, inicio=0.0, extra=''):
    """<animate> em laço. `tempos` em segundos dentro do ciclo (vira keyTimes)."""
    v = ';'.join(str(x) for x in valores)
    kt = ''
    if tempos is not None:
        kt = ' keyTimes="' + ';'.join(f'{min(1, max(0, t / ciclo)):.4f}' for t in tempos) + '"'
    modo = ' calcMode="discrete"' if discreto else ''
    ini = f' begin="{-inicio:.2f}s"' if inicio else ''
    return (f'<animate attributeName="{atributo}" values="{v}"{kt}{modo} dur="{ciclo}s"{ini} '
            f'repeatCount="indefinite"{extra}/>')


def parafusos(x, y, w, h, cor, r=3.2, d=9):
    out = []
    for cx, cy in ((x + d, y + d), (x + w - d, y + d), (x + d, y + h - d), (x + w - d, y + h - d)):
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{cor}"/>'
                   f'<path d="M{cx - r * .6:.1f} {cy:.1f}h{r * 1.2:.1f}" stroke="#00000055" stroke-width="1"/>')
    return ''.join(out)


# ─── 1. Topo: a trajetória como um git log ───────────────────────────────────

FRASES = [
    'Comecei na indústria. Hoje faço sistemas.',
    'Fundei a Digivolution e cuido de cada etapa.',
    'Uso IA pra programar e dentro dos produtos.',
    'Estou cursando Engenharia da Computação.',
]

# (cor, trilho, mensagem, detalhe, etiqueta) do mais novo pro mais antigo, como no git log
LOG = [
    (DIGI['destaque'], 0, 'fundador da Digivolution', None, 'HEAD -> hoje'),
    (FACULDADE['destaque2'], 1, 'Engenharia da Computação', None, 'cursando'),
    (TI['destaque'], 0, 'suporte e redes na Vip Tecnologia', '2024 – 2026', None),
    (INDUSTRIA['destaque'], 0, 'analista de operação no Grupo Bauminas', '2020 – 2024', None),
    (INDUSTRIA['destaque'], 0, 'portaria no Grupo Bauminas', 'terceirizado', None),
    (INDUSTRIA['destaque'], 0, 'aprendizagem industrial no SENAI', 'o começo', None),
]


def git_log(s, x, y, w, h, t, ciclo=15):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
         f'stroke-width="1.2"/>', f'<path d="M{x} {y + 38}h{w}" stroke="{t["borda"]}"/>']
    o += [f'<circle cx="{x + 20 + i * 15}" cy="{y + 19}" r="4.5" fill="{t["borda2"]}"/>' for i in range(3)]
    o.append(s.texto(x + w / 2, y + 24, '~/vida', MONO, 12.5, t['cinza'], ancora='middle'))
    o.append(s.linha(x + 22, y + 72, [('$ ', MONO_MED, t['destaque']), ('git log --graph --oneline', MONO, t['texto'])], 14))
    passo = (h - 150) / (len(LOG) - 1)
    lx = [x + 34, x + 62]
    ys = [y + 108 + i * passo for i in range(len(LOG))]
    n = len(LOG)
    # instante em que cada commit aparece: do mais antigo (embaixo) pro mais novo
    quando = {i: .6 + (n - 1 - i) * .55 for i in range(n)}
    fim = ciclo - .8
    # trilho principal, desenhando de baixo pra cima
    principal = [i for i in range(n) if LOG[i][1] == 0]
    y_top, y_bot = ys[principal[0]], ys[principal[-1]] + 26
    o.append(f'<path d="M{lx[0]} {y_bot:.1f}V{y_top:.1f}" stroke="{t["borda2"]}" stroke-width="2.5" '
             f'stroke-linecap="round"/>')
    o.append(f'<path d="M{lx[0]} {y_bot:.1f}V{y_top:.1f}" stroke="{t["texto2"]}" stroke-width="2.5" '
             f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
             + anim('stroke-dashoffset', [1, 1, 0, 0, 1], ciclo, [0, .3, quando[0], fim, ciclo]) + '</path>')
    # trilho da faculdade: paralelo, some pra baixo (corre junto, sem ponto de partida inventado)
    yf = ys[1]
    s.defs.append(f'<linearGradient id="paralelo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" '
                  f'stop-color="{FACULDADE["destaque2"]}"/><stop offset="1" stop-color="{FACULDADE["destaque2"]}" '
                  f'stop-opacity="0"/></linearGradient>')
    o.append(f'<rect x="{lx[1] - 1.25}" y="{yf:.1f}" width="2.5" height="{passo * 2.4:.1f}" fill="url(#paralelo)" '
             f'opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, quando[1] - .3, quando[1], fim, ciclo])
             + '</rect>')
    for i, (cor, trilho, msg, det, tag) in enumerate(LOG):
        cx, cy = lx[trilho], ys[i]
        t0 = quando[i]
        tx = x + 88
        partes = []
        if tag:
            tw = medir(tag, MONO, 12) + 16
            partes.append(f'<rect x="{tx}" y="{cy - 12}" width="{tw:.1f}" height="22" rx="11" fill="none" '
                          f'stroke="{cor}" stroke-width="1.2"/>' + s.texto(tx + 8, cy + 3.5, tag, MONO, 12, cor))
            tx += tw + 10
        partes.append(s.texto(tx, cy + 5, msg, MONO, 14, t['texto']))
        if det:
            partes.append(s.texto(x + w - 22, cy + 5, det, MONO, 12.5, t['cinza'], ancora='end'))
        o.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, t0, t0 + .25, fim, ciclo])
                 + f'<animateTransform attributeName="transform" type="translate" values="-10 0;-10 0;0 0;0 0" '
                   f'keyTimes="0;{t0 / ciclo:.4f};{(t0 + .35) / ciclo:.4f};1" dur="{ciclo}s" repeatCount="indefinite"/>'
                 + ''.join(partes) + '</g>')
        o.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="7" fill="{t["cartao"]}" stroke="{cor}" stroke-width="2.6" '
                 f'opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, t0, t0 + .1, fim, ciclo]) + '</circle>')
        if i == 0:   # HEAD pulsando
            o.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="7" fill="none" stroke="{cor}" stroke-width="2">'
                     f'<animate attributeName="r" values="7;17" dur="1.8s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".9;0" dur="1.8s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{cx}" cy="{cy:.1f}" r="3.2" fill="{cor}"/>')
    return ''.join(o)


def topo():
    t = LUCAS
    W, H = 1200, 600
    s = Svg(W, H, 'Lucas Araújo, 25 anos, Minas Gerais. Comecei na indústria e hoje faço sistemas: SENAI, portaria e '
                  'analista de operação no Grupo Bauminas, suporte e redes na Vip Tecnologia e hoje fundador da Digivolution, '
                  'cursando Engenharia da Computação.', fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(11), 60, 0, 0, W, H, t['destaque']))
    ass, larg = assinatura(s, X0 - 4, 40, 64, t['destaque'], ciclo=11, atraso=.3)
    s.add(ass, s.texto(X0 + larg + 18, 84, 'lucasaraujo-dev.com', MONO, 15, t['cinza']))
    s.add('<g class="sobe" style="animation-delay:.15s">',
          s.texto(X0, 172, '25 anos · Minas Gerais, Brasil', MONO, 14, t['cinza']),
          '</g>', arcade(s, t))

    # frases que se escrevem e se apagam
    tam, y = 22, 448
    passo = 4.6
    ciclo = passo * len(FRASES)
    s.add('<g class="sobe" style="animation-delay:.4s">')
    for i, frase in enumerate(FRASES):
        lw = medir(frase, SANS, tam) + 3
        kt = [0, .055, .17, .22, 1]
        ini = .6 + i * passo
        cid = s.novo_id('fr')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{X0}" y="{y - 26}" width="0" height="36">'
                      f'<animate attributeName="width" values="0;{lw:.1f};{lw:.1f};0;0" keyTimes="{";".join(map(str, kt))}" '
                      f'dur="{ciclo}s" begin="{ini}s" repeatCount="indefinite"/></rect></clipPath>')
        s.add(f'<g clip-path="url(#{cid})">', s.texto(X0, y, frase, SANS, tam, t['texto2']), '</g>',
              f'<g opacity="0"><animate attributeName="opacity" values="1;0" keyTimes="0;.31" calcMode="discrete" '
              f'dur="{ciclo}s" begin="{ini}s" repeatCount="indefinite"/>'
              f'<rect x="{X0}" y="{y - 19}" width="2.4" height="25" fill="{t["destaque"]}" class="cursor">'
              f'<animate attributeName="x" values="{X0};{X0 + lw:.1f};{X0 + lw:.1f};{X0};{X0}" '
              f'keyTimes="{";".join(map(str, kt))}" dur="{ciclo}s" begin="{ini}s" repeatCount="indefinite"/></rect></g>')
    s.add('</g>')

    # legenda das cores
    x = X0
    s.add('<g class="aparece" style="animation-delay:.8s">')
    for rot, c in (('indústria', INDUSTRIA['destaque']), ('TI', TI['destaque']), ('Digivolution', DIGI['destaque']),
                   ('faculdade', FACULDADE['destaque2'])):
        s.add(f'<circle cx="{x + 5}" cy="{512}" r="5" fill="{c}"/>', s.texto(x + 16, 517, rot, MONO, 13, t['cinza']))
        x += 16 + medir(rot, MONO, 13) + 26
    s.add(s.texto(X0, 548, 'cada etapa tem a sua cor, é só descer', MONO, 13, t['borda2']), '</g>')
    s.add('<g class="aparece" style="animation-delay:.3s">', git_log(s, 600, 52, 528, 496, t), '</g>')
    s.salvar('topo.svg')


# ─── 2. Indústria: os crachás e o quadro andon ──────────────────────────────

CRACHAS = [
    ('SENAI', 'APRENDIZ', 'aprendizagem industrial', False),
    ('GRUPO BAUMINAS', 'PORTARIA', 'terceirizado · 1 ano', True),
    ('GRUPO BAUMINAS', 'ANALISTA DE\nOPERAÇÃO', 'contratado · 2020 – 2024', True),
]


def capacete(x, y, cor):
    return (f'<path d="M{x - 20} {y + 6}h40M{x - 17} {y + 6}a17 17 0 0 1 34 0" fill="{cor}" stroke="{cor}" '
            f'stroke-width="3" stroke-linejoin="round"/><path d="M{x - 4} {y - 11}v-4h8v4" fill="none" stroke="{cor}" '
            f'stroke-width="2.2"/><path d="M{x - 22} {y + 7}h44" stroke="{cor}" stroke-width="4" stroke-linecap="round"/>')


def cracha(s, gx, gy, k, empresa, cargo, linha, laranja, t):
    """Crachá pendurado no cordão, balançando a partir do gancho (gx, gy)."""
    w, h = 238, 300
    queda = 70
    bx, by = gx - w / 2, gy + queda
    rnd = random.Random(60 + k)
    ang = 2.4 + k * .4
    dur = 3.6 + k * .55
    o = [f'<g><animateTransform attributeName="transform" type="rotate" '
         f'values="{-ang} {gx} {gy};{ang} {gx} {gy};{-ang} {gx} {gy}" dur="{dur:.2f}s" begin="{-k * 1.3:.1f}s" '
         f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>',
         f'<path d="M{gx - 26} {gy}L{gx - 7} {by - 8}M{gx + 26} {gy}L{gx + 7} {by - 8}" stroke="{t["destaque"]}" '
         f'stroke-width="9" stroke-linecap="round"/>',
         f'<rect x="{gx - 10}" y="{by - 14}" width="20" height="16" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
         f'stroke-width="1.4"/>',
         f'<rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16" fill="#fbfaf6" stroke="{t["texto"]}" stroke-width="2"/>']
    faixa = t['destaque'] if laranja else t['texto']
    cid = s.novo_id('cr')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16"/></clipPath>')
    o.append(f'<g clip-path="url(#{cid})"><rect x="{bx}" y="{by}" width="{w}" height="64" fill="{faixa}"/></g>')
    o.append(f'<rect x="{gx - 22}" y="{by + 12}" width="44" height="9" rx="4.5" fill="#fbfaf6" stroke="{t["texto"]}" '
             f'stroke-width="1.2"/>')
    o.append(s.texto(gx, by + 50, empresa, PLACA, 15 if len(empresa) > 6 else 19, '#ffffff', ancora='middle', espaco=.02))
    o.append(f'<rect x="{bx + 22}" y="{by + 84}" width="66" height="76" rx="8" fill="{t["cartao"]}" '
             f'stroke="{t["borda2"]}"/>' + capacete(bx + 55, by + 124, t['texto2']))
    o.append(s.texto(bx + 102, by + 104, 'NOME', MONO, 10.5, t['cinza']))
    o.append(s.texto(bx + 102, by + 124, 'Lucas', ARCHIVO_MED, 17, t['texto']))
    o.append(s.texto(bx + 102, by + 145, 'Araújo', ARCHIVO_MED, 17, t['texto']))
    if '\n' in cargo:   # cargo em duas linhas: a primeira menor, por cima
        antes, cargo = cargo.split('\n')
        o.append(s.texto(bx + 22, by + 181, antes, PLACA, 15, t['texto2'], espaco=.02))
        o.append(s.texto(bx + 22, by + 208, cargo, PLACA, 25, t['texto'], espaco=-.01))
        o.append(s.texto(bx + 22, by + 230, linha, ARCHIVO, 14, t['cinza']))
    else:
        o.append(s.texto(bx + 22, by + 198, cargo, PLACA, 27 if len(cargo) < 9 else 25, t['texto'], espaco=-.01))
        o.append(s.texto(bx + 22, by + 222, linha, ARCHIVO, 14, t['cinza']))
    # código de barras
    x = bx + 22
    while x < bx + w - 26:
        lw = rnd.choice((1.2, 1.2, 2.2, 3.4))
        o.append(f'<rect x="{x:.1f}" y="{by + 244}" width="{lw}" height="34" fill="{t["texto"]}"/>')
        x += lw + rnd.choice((1.6, 2.4, 3.2))
    o.append('</g>')
    return ''.join(o)


def torre(x, y, k, t):
    """Torre de luz do andon: verde quase sempre, âmbar de vez em quando."""
    cores = ['#e5484d', '#ffb020', '#30c86b']
    ciclo = 6 + k * 1.3
    o = [f'<rect x="{x - 3}" y="{y + 84}" width="6" height="26" fill="#55504a"/>',
         f'<rect x="{x - 16}" y="{y + 108}" width="32" height="7" rx="2" fill="#55504a"/>']
    for i, c in enumerate(cores):
        yy = y + i * 28
        ligada = {0: [0, 0, 0, 0], 1: [0, 1, 0, 0], 2: [1, 0, 1, 1]}[i]
        tempos = [0, ciclo * (.55 + k * .05), ciclo * (.7 + k * .05), ciclo]
        o.append(f'<rect x="{x - 14}" y="{yy}" width="28" height="26" rx="5" fill="{c}" opacity=".18"/>')
        o.append(f'<rect x="{x - 14}" y="{yy}" width="28" height="26" rx="5" fill="{c}" opacity="0">'
                 + anim('opacity', ligada, ciclo, tempos, discreto=True) + '</rect>')
    return ''.join(o)


def industria():
    t = INDUSTRIA
    W, H = 1200, 1072
    s = Svg(W, H, 'Cinco anos de chão de fábrica: SENAI, portaria no Grupo Bauminas como terceirizado e analista de operação como '
                  'contratado, de 2020 a 2024, passando por PCP, PCM, qualidade e expedição. Muito do jeito que eu penso '
                  'um sistema hoje veio dessa época.', fundo=t['fundo'], borda=t['borda2'])
    s.defs.append(f'<pattern id="papel" width="22" height="22" patternUnits="userSpaceOnUse">'
                  f'<circle cx="2" cy="2" r=".9" fill="{t["borda2"]}" opacity=".55"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#papel)"/>')
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'SENAI · Grupo Bauminas', MONO, 14, t['cinza']),
          s.texto(X0 - 3, 170, 'Cinco anos de', PLACA, 70, t['texto'], espaco=-.02),
          s.linha(X0 - 3, 244, [('chão de fábrica', PLACA, t['destaque']), ('.', PLACA, t['texto'])], 70, espaco=-.02),
          '</g>')
    corpo, _ = s.paragrafo(X0, 296, 'Fiz o SENAI, entrei no Grupo Bauminas pela portaria e depois fui contratado como '
                                    'analista de operação. Muito do jeito que eu penso um sistema hoje veio dessa época.',
                           ARCHIVO, 19, t['texto2'], 780, 1.5, max_linhas=2)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')

    # trilho com ganchos e os três crachás
    yt = 372
    s.add(f'<rect x="{X0}" y="{yt - 7}" width="{X1 - X0}" height="14" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
          f'stroke-width="1.6"/>', parafusos(X0, yt - 7, X1 - X0, 14, t['texto'], 2.4, 7))
    for k, (emp, cargo, linha, lar) in enumerate(CRACHAS):
        gx = 600 + (k - 1) * 340
        s.add(f'<circle cx="{gx}" cy="{yt}" r="5" fill="{t["fundo"]}" stroke="{t["texto"]}" stroke-width="2"/>',
              f'<g class="sobe" style="animation-delay:{.3 + k * .12:.2f}s">',
              cracha(s, gx, yt, k, emp, cargo, linha, lar, t), '</g>')

    # quadro andon com as quatro áreas
    y = 800
    s.add(f'<rect x="{X0}" y="{y}" width="{X1 - X0}" height="196" rx="10" fill="{t["texto"]}"/>',
          s.texto(X0 + 24, y + 30, 'QUADRO ANDON · ÁREAS POR ONDE EU PASSEI', MONO, 12, '#a9a297'))
    for i in range(3):
        s.add(f'<circle cx="{X1 - 30 - i * 16}" cy="{y + 25}" r="4" fill="{["#30c86b", "#ffb020", "#e5484d"][i]}" '
              f'opacity=".8"/>')
    cw = (X1 - X0 - 48) / 4
    for k, (sigla, nome) in enumerate(AREAS):
        x = X0 + 24 + k * cw
        s.add(f'<rect x="{x:.1f}" y="{y + 48}" width="{cw - 14:.1f}" height="128" rx="8" fill="#26231e" '
              f'stroke="#3a362f"/>', torre(x + 34, y + 60, k, t),
              s.texto(x + 72, y + 92, sigla, PLACA, 22, '#ffffff', espaco=-.01))
        for i, l in enumerate(quebrar(nome, ARCHIVO, 13, cw - 100)):
            s.add(s.texto(x + 72, y + 116 + i * 18, l, ARCHIVO, 13, '#b9b2a6'))
    # rotina
    y2 = y + 196 + 30
    x = X0
    for i, item in enumerate(ROTINA):
        lw = medir(item, ARCHIVO_MED, 15) + 50
        s.add(f'<rect x="{x:.1f}" y="{y2 - 21}" width="{lw:.1f}" height="30" rx="15" fill="{t["cartao"]}" '
              f'stroke="{t["texto"]}" stroke-width="1.5"/>',
              f'<path d="M{x + 14:.1f} {y2 - 6}l4 4 8 -9" fill="none" stroke="{t["destaque"]}" stroke-width="2.4" '
              f'stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
              + anim('stroke-dashoffset', [1, 1, 0, 0, 1], 9, [0, .5 + i * .6, .8 + i * .6, 8.5, 9]) + '</path>',
              s.texto(x + 34, y2 - 1, item, ARCHIVO_MED, 15, t['texto']))
        x += lw + 12
    assert x < X1 + 12, x
    s.salvar('industria.svg')


# ─── 3. TI: mapa da rede ─────────────────────────────────────────────────────

def icone_rede(tipo, x, y, t):
    c, d = t['texto2'], t['destaque']
    tr = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if tipo == 'roteador':
        return (f'<g {tr}><rect x="{x - 30}" y="{y - 10}" width="60" height="22" rx="5" fill="{t["cartao2"]}"/>'
                f'<path d="M{x - 18} {y - 10}l-6 -18M{x + 18} {y - 10}l6 -18"/></g>'
                + ''.join(f'<circle cx="{x - 16 + i * 10}" cy="{y + 1}" r="2" fill="{d}" class="pisca" '
                          f'style="animation-duration:{.6 + i * .25:.2f}s"/>' for i in range(4)))
    if tipo == 'switch':
        return (f'<g {tr}><rect x="{x - 44}" y="{y - 14}" width="88" height="28" rx="5" fill="{t["cartao2"]}"/></g>'
                + ''.join(f'<rect x="{x - 36 + i * 9}" y="{y - 5}" width="6" height="8" rx="1" fill="{t["fundo"]}" '
                          f'stroke="{t["borda2"]}"/><rect x="{x - 36 + i * 9}" y="{y - 10}" width="6" height="2" '
                          f'fill="{d if i % 3 else "#ffb020"}" class="pisca" style="animation-duration:'
                          f'{.4 + (i * 37 % 10) / 9:.2f}s"/>' for i in range(9)))
    if tipo == 'pc':
        return (f'<g {tr}><rect x="{x - 24}" y="{y - 20}" width="48" height="32" rx="4" fill="{t["cartao2"]}"/>'
                f'<path d="M{x - 10} {y + 20}h20M{x} {y + 12}v8"/></g>'
                f'<path d="M{x - 15} {y - 6}h18M{x - 15} {y + 1}h26" stroke="{d}" stroke-width="2" stroke-linecap="round" '
                f'opacity=".8"/>')
    if tipo == 'manutencao':
        return (f'<g {tr}><rect x="{x - 22}" y="{y - 24}" width="34" height="46" rx="4" fill="{t["cartao2"]}"/>'
                f'<path d="M{x - 14} {y - 14}h18M{x - 14} {y - 7}h18"/>'
                f'<path d="M{x + 22} {y + 2}l-12 12a3 3 0 0 0 4 4l12-12a6 6 0 0 0 7-8l-4 4-3-1-1-3 4-4a6 6 0 0 0-8 7z" '
                f'fill="{t["fundo"]}" stroke="{d}"/></g>')
    if tipo == 'chip':
        pinos = ''.join(f'<path d="M{x - 12 + i * 8} {y - 22}v-6M{x - 12 + i * 8} {y + 22}v6M{x - 22} {y - 12 + i * 8}h-6'
                        f'M{x + 22} {y - 12 + i * 8}h6"/>' for i in range(4))
        return (f'<g {tr}><rect x="{x - 22}" y="{y - 22}" width="44" height="44" rx="5" fill="{t["cartao2"]}"/>{pinos}'
                f'</g><rect x="{x - 9}" y="{y - 9}" width="18" height="18" rx="2" fill="{d}" opacity=".85">'
                f'<animate attributeName="opacity" values=".35;.9;.35" dur="2.4s" repeatCount="indefinite"/></rect>')
    return ''


def ti():
    t = TI
    W, H = 1200, 640
    s = Svg(W, H, 'TI: suporte e redes na Vip Tecnologia, de 2024 a 2026. Redes e cabeamento, infraestrutura, '
                  'suporte técnico, manutenção de computadores e eletrônica.', fundo=t['fundo'], borda=t['borda2'])
    s.defs.append(f'<pattern id="pontos" width="20" height="20" patternUnits="userSpaceOnUse">'
                  f'<circle cx="1" cy="1" r="1" fill="{t["borda2"]}"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#pontos)" opacity=".8"/>')
    s.add('<g class="sobe" style="animation-delay:.1s">',
          s.texto(X0, 92, 'Vip Tecnologia · 2024 a 2026', MONO, 14, t['cinza']),
          s.texto(X0 - 2, 160, 'Rede, suporte', MONO_TIT, 46, t['texto'], espaco=-.045),
          s.linha(X0 - 2, 214, [('e ', MONO_TIT, t['texto']), ('infraestrutura', MONO_TIT, t['destaque']),
                                ('.', MONO_TIT, t['texto'])], 46, espaco=-.045), '</g>')
    corpo, _ = s.paragrafo(X0, 262, 'Antes de fazer sistema, eu cuidava do que precisa estar de pé pra qualquer sistema '
                                    'rodar.', MONO, 15, t['texto2'], 440, 1.6, max_linhas=3)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')
    # boot no estilo systemd, em laço
    ciclo = 12
    y = 372
    cw = medir('m', MONO, 15)
    s.add(f'<rect x="{X0}" y="{y - 30}" width="452" height="{len(FUNCOES_TI) * 34 + 36}" rx="10" fill="{t["cartao"]}" '
          f'stroke="{t["borda2"]}" stroke-width="1.2"/>')
    for i, f in enumerate(FUNCOES_TI):
        yy = y + i * 34
        t0 = .6 + i * .5
        s.add(f'<g opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, t0, ciclo - .6], discreto=True),
              s.texto(X0 + 20, yy, '[', MONO, 15, t['cinza']), s.texto(X0 + 20 + 3.5 * cw, yy, 'OK', MONO_MED, 15,
                                                                       t['destaque'], ancora='middle'),
              s.texto(X0 + 20 + 6 * cw, yy, ']', MONO, 15, t['cinza']),
              s.texto(X0 + 20 + 8 * cw, yy, f, MONO, 15, t['texto']), '</g>')
        s.add(f'<g opacity="0">' + anim('opacity', [0, 1, 0, 0], ciclo, [0, t0 - .45, t0, ciclo], discreto=True),
              s.texto(X0 + 20, yy, '[', MONO, 15, t['cinza']), s.texto(X0 + 20 + 3.5 * cw, yy, '....', MONO, 15, '#ffb020',
                                                                       ancora='middle'),
              s.texto(X0 + 20 + 6 * cw, yy, ']', MONO, 15, t['cinza']),
              s.texto(X0 + 20 + 8 * cw, yy, f, MONO, 15, t['cinza']), '</g>')

    # mapa da rede
    nos = {
        'nuvem': (850, 96), 'roteador': (850, 196), 'switch': (850, 310),
        'pc': (660, 470), 'manutencao': (850, 490), 'chip': (1040, 470),
    }
    rotulos = {'roteador': 'redes', 'switch': 'infraestrutura', 'pc': 'suporte técnico',
               'manutencao': 'manutenção', 'chip': 'eletrônica'}
    ligacoes = [('nuvem', 'roteador'), ('roteador', 'switch'), ('switch', 'pc'), ('switch', 'manutencao'),
                ('switch', 'chip')]
    s.add('<g class="aparece" style="animation-delay:.3s">')
    for k, (a, b) in enumerate(ligacoes):
        (x1, y1), (x2, y2) = nos[a], nos[b]
        y1 += 16 if a != 'nuvem' else 20
        y2 -= 26
        meio = (y1 + y2) / 2
        d = f'M{x1} {y1}C{x1} {meio:.0f} {x2} {meio:.0f} {x2} {y2}'
        pid = f'lig{k}'
        s.add(f'<path id="{pid}" d="{d}" fill="none" stroke="{t["borda2"]}" stroke-width="2.2"/>',
              f'<path d="{d}" fill="none" stroke="{t["destaque"]}" stroke-width="2.2" opacity=".35" '
              f'stroke-dasharray="2 8"><animate attributeName="stroke-dashoffset" values="10;0" dur=".7s" '
              f'repeatCount="indefinite"/></path>')
        for j in range(2):
            s.add(f'<circle r="3.4" fill="{t["destaque2"] if j == 0 else t["texto"]}">'
                  f'<animateMotion dur="{1.6 + k * .2:.1f}s" begin="{-(k * .37 + j * .9):.2f}s" repeatCount="indefinite" '
                  f'keyPoints="{"0;1" if j == 0 else "1;0"}" keyTimes="0;1" calcMode="linear"><mpath href="#{pid}"/>'
                  f'</animateMotion></circle>')
    s.add(s.texto(nos['switch'][0] + 112, (nos['switch'][1] + nos['chip'][1]) / 2 - 4, 'cabeamento', MONO, 12.5,
                  t['cinza']))
    cx, cy = nos['nuvem']
    s.add(f'<path d="M{cx - 34} {cy + 18}a16 16 0 0 1 2 -31a22 22 0 0 1 41 -6a17 17 0 0 1 25 23a13 13 0 0 1 -6 14z" '
          f'fill="{t["cartao2"]}" stroke="{t["texto2"]}" stroke-width="2" stroke-linejoin="round"/>',
          s.texto(cx + 2, cy + 8, 'internet', MONO, 11.5, t['cinza'], ancora='middle'))
    for nome, (x, y) in nos.items():
        if nome == 'nuvem':
            continue
        s.add(f'<circle cx="{x}" cy="{y}" r="44" fill="{t["destaque"]}" opacity=".06"/>',
              icone_rede(nome, x, y, t),
              s.texto(x, y + 46, rotulos[nome], MONO, 12.5, t['texto2'], ancora='middle')
              if nome in ('pc', 'manutencao', 'chip') else
              s.texto(x + (56 if nome == 'switch' else 44), y + 5, rotulos[nome], MONO, 12.5, t['texto2']))
    s.add('</g>')
    s.salvar('ti.svg')


# ─── 4. Digivolution: a cidade das contribuições ────────────────────────────

def cidade(s, ox, oy, t, ax=11.4, ay=2.5, bx=5.2, by=5.6, alt_max=88):
    """Contribuições do último ano em barras 3D (uma por dia). Semana a semana elas acendem da esquerda pra direita."""
    with open(os.path.join(AQUI, 'contribuicoes.json'), encoding='utf-8') as f:
        dados = json.load(f)
    primeiro = datetime.date.fromisoformat(dados['dias'][0][0])
    desloc = (primeiro.weekday() + 1) % 7   # domingo = 0, como no GitHub
    maximo = max(n for _, n in dados['dias'])
    P = lambda sem, dia: (ox + sem * ax - dia * bx, oy + sem * ay + dia * by)   # noqa: E731
    pol = lambda pts: ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)              # noqa: E731
    semanas = {}
    recorde = None
    for i, (data, n) in enumerate(dados['dias']):
        sem, dia = divmod(i + desloc, 7)
        semanas.setdefault(sem, []).append((dia, n))
        if n == maximo:
            recorde = (sem, dia)
    ciclo = 14
    o = []
    for sem in sorted(semanas):
        barras = []
        for dia, n in sorted(semanas[sem]):
            k = math.sqrt(n / maximo) if n else 0
            alt = 1.5 + k * alt_max
            a, b, c, d = P(sem + .12, dia + .12), P(sem + .88, dia + .12), P(sem + .88, dia + .88), P(sem + .12, dia + .88)
            up = lambda p: (p[0], p[1] - alt)   # noqa: E731
            if n:
                topo, frente, lado = t['destaque2'], t['destaque'], '#139383'
                op = .45 + .55 * k
            else:
                topo, frente, lado, op = t['borda2'], t['borda'], t['borda'], 1
            barras.append(f'<g opacity="{op:.2f}"><polygon points="{pol([b, c, up(c), up(b)])}" fill="{lado}"/>'
                          f'<polygon points="{pol([d, c, up(c), up(d)])}" fill="{frente}"/>'
                          f'<polygon points="{pol([up(a), up(b), up(c), up(d)])}" fill="{topo}"/></g>')
        t0 = .3 + sem * .07
        o.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, t0, t0 + .3, ciclo - .8, ciclo])
                 + ''.join(barras) + '</g>')
    # marca do dia com mais contribuições
    sem, dia = recorde
    x, y = P(sem + .5, dia + .5)
    topo_y = y - 1.5 - alt_max
    o.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, .3 + sem * .07 + .4, .3 + sem * .07 + .7,
                                                                           ciclo - .8, ciclo])
             + f'<path d="M{x:.1f} {topo_y - 6:.1f}V{topo_y - 30:.1f}" stroke="{t["texto2"]}" stroke-width="1"/>'
             + f'<circle cx="{x:.1f}" cy="{topo_y - 6:.1f}" r="2.5" fill="{t["texto"]}"/>'
             + s.texto(x - 6, topo_y - 36, f'{maximo} num dia só', MONO, 12, t['texto2'], ancora='end') + '</g>')
    return ''.join(o), dados


def digivolution():
    t = DIGI
    W, H = 1200, 960
    s = Svg(W, H, 'Hoje, fundador da Digivolution: sistemas para pequenas e médias empresas, com IA no desenvolvimento e '
                  'no atendimento. 8.505 contribuições no GitHub no último ano. ProBarber Manager, chatz, Catálogo Plus, '
                  'AUTOMAX + OTTO, GoLeads e Healthy Ecom.', fundo=t['fundo'], borda=t['borda'])
    rnd = random.Random(7)
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        dur = round(rnd.uniform(3.4, 7.1), 1)
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.6, 1.4):.2f}" fill="{t["destaque2"]}">'
              + anim('opacity', [.1, .8, .1], dur, inicio=rnd.uniform(0, dur)) + '</circle>')
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'Hoje', MONO, 14, t['cinza']),
          s.texto(X0 - 3, 160, 'Fundador da', OUTFIT, 60, t['texto'], espaco=-.035),
          s.texto(X0 - 3, 224, 'Digivolution.', OUTFIT, 60, t['destaque'], espaco=-.035), '</g>')
    corpo, n1 = s.paragrafo(X0, 274, 'A gente faz sistemas para pequenas e médias empresas, e eu fico em todas as '
                                     'etapas, desde a primeira conversa com o cliente até depois que o sistema está '
                                     'rodando.', GROTESK, 18, t['texto2'], 560, 1.55, max_linhas=3)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')
    s.add('<g class="aparece">', marcha(s, 890 - 2.5 * 50, 150, espaco=50, altura=74, cor=t['destaque']), '</g>')
    corpo, _ = s.paragrafo(700, 218, 'Uso IA no dia a dia, tanto pra programar quanto dentro dos produtos, no '
                                     'atendimento. É isso que me permite cuidar de vários sistemas ao mesmo tempo.',
                           GROTESK, 16, t['cinza'], 420, 1.55, max_linhas=4)
    s.add('<g class="sobe" style="animation-delay:.3s">', corpo, '</g>')

    # cidade das contribuições + número
    yc = 400
    s.add(f'<rect x="{X0}" y="{yc}" width="{X1 - X0}" height="330" rx="18" fill="{t["cartao"]}" stroke="{t["borda"]}" '
          f'stroke-width="1.3"/>')
    barras, dados = cidade(s, 448, yc + 116, t)
    s.add(f'<g class="aparece" style="animation-delay:.2s">{barras}</g>')
    tot = f'{dados["total"]:,}'.replace(',', '.')
    a, m, d = dados['ate'].split('-')
    s.add('<g class="sobe" style="animation-delay:.3s">',
          s.texto(X0 + 32, yc + 62, 'meu último ano no GitHub', MONO, 13, t['cinza']),
          s.texto(X0 + 30, yc + 128, tot, OUTFIT, 64, t['destaque'], espaco=-.03),
          s.texto(X0 + 32, yc + 158, 'contribuições', GROTESK_MED, 18, t['texto']),
          s.texto(X0 + 32, yc + 182, f'até {int(d)}/{int(m)}/{a}', GROTESK, 14, t['cinza']), '</g>')
    pilha = ['TypeScript', 'Next.js', 'Prisma', 'PostgreSQL', 'IA', 'servidores próprios']
    x, y = X0 + 32, yc + 236
    for i, p in enumerate(pilha):
        pw = medir(p, MONO, 12.5) + 22
        if x + pw > X0 + 290:
            x, y = X0 + 32, y + 34
        s.add(f'<rect x="{x:.1f}" y="{y - 17}" width="{pw:.1f}" height="25" rx="12.5" fill="none" stroke="{t["borda2"]}"/>',
              s.texto(x + 11, y, p, MONO, 12.5, t['texto2']))
        x += pw + 8

    # sistemas no ar
    y0 = yc + 330 + 34
    s.add(s.texto(X0, y0, 'no ar, feitos e mantidos por mim', MONO, 13, t['cinza']))
    gap, h = 16, 64
    w = (X1 - X0 - 2 * gap) / 3
    for k, (id_, nome, nicho, site) in enumerate(SISTEMAS):
        x = X0 + (k % 3) * (w + gap)
        y = y0 + 18 + (k // 3) * (h + 12)
        logo, _ = imagem_b64(os.path.join(AQUI, 'logos', f'{id_}.png'), 80, 'PNG')
        cid = s.novo_id('lg')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{x + 14:.1f}" y="{y + 14}" width="36" height="36" rx="9"/></clipPath>')
        s.add(f'<g class="sobe" style="animation-delay:{.2 + k * .06:.2f}s">',
              f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="12" fill="{t["cartao"]}" stroke="{t["borda"]}"/>',
              f'<image href="{logo}" x="{x + 14:.1f}" y="{y + 14}" width="36" height="36" clip-path="url(#{cid})"/>',
              s.texto(x + 62, y + 30, nome, OUTFIT, 17.5, t['texto'], espaco=-.01),
              s.texto(x + 62, y + 50, nicho, MONO, 11.5, t['cinza']),
              f'<circle cx="{x + w - 22:.1f}" cy="{y + h / 2}" r="4" fill="{t["destaque"]}"/>'
              f'<circle cx="{x + w - 22:.1f}" cy="{y + h / 2}" r="4" fill="none" stroke="{t["destaque"]}">'
              f'<animate attributeName="r" values="4;11" dur="2s" begin="{-k * .3:.1f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values=".9;0" dur="2s" begin="{-k * .3:.1f}s" repeatCount="indefinite"/>'
              f'</circle>', '</g>')
    assert y + h + 24 < H, y
    s.salvar('digivolution.svg')


# ─── 5. Faculdade: contador de 4 bits ────────────────────────────────────────

SEGMENTOS = {   # 7 segmentos: quais acendem em cada dígito hexadecimal
    0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc', 8: 'abcdefg',
    9: 'abcdfg', 10: 'abcefg', 11: 'cdefg', 12: 'adef', 13: 'bcdeg', 14: 'adefg', 15: 'aefg',
}


def display(x, y, h, cor, apagado, ciclo, passo):
    """Dígito de 7 segmentos (0 a F) mudando a cada `passo`."""
    w = h * .55
    e = h * .11
    segs = {
        'a': (x + e, y, w - 2 * e, e), 'd': (x + e, y + h - e, w - 2 * e, e), 'g': (x + e, y + h / 2 - e / 2, w - 2 * e, e),
        'f': (x, y + e, e, h / 2 - 1.5 * e), 'b': (x + w - e, y + e, e, h / 2 - 1.5 * e),
        'e': (x, y + h / 2 + e / 2, e, h / 2 - 1.5 * e), 'c': (x + w - e, y + h / 2 + e / 2, e, h / 2 - 1.5 * e),
    }
    tempos = [i * passo for i in range(16)] + [ciclo]
    o = []
    for nome, (sx, sy, sw, sh) in segs.items():
        o.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{e / 2:.1f}" fill="{apagado}"/>')
        vals = [1 if nome in SEGMENTOS[v] else 0 for v in range(16)]
        o.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{e / 2:.1f}" fill="{cor}">'
                 + anim('opacity', vals + vals[:1], ciclo, tempos, discreto=True) + '</rect>')
    return ''.join(o)


def faculdade():
    t = FACULDADE
    W, H = 1200, 684
    s = Svg(W, H, 'Faculdade: estou cursando Engenharia da Computação, em paralelo com a Digivolution. Na arte, um '
                  'contador de 4 bits contando de 0 a 15 em binário.', fundo=t['fundo'], borda=t['borda2'])
    s.defs.append(f'<pattern id="mm" width="12" height="12" patternUnits="userSpaceOnUse">'
                  f'<path d="M12 0H0V12" fill="none" stroke="{t["borda"]}" stroke-width=".5"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#mm)" opacity=".6"/>')
    m = 30
    s.add(f'<rect x="{m}" y="{m}" width="{W - 2 * m}" height="{H - 2 * m}" fill="none" stroke="{t["texto"]}" '
          f'stroke-width="1.6"/>')
    for cx, cy, sx, sy in ((14, 14, 1, 1), (W - 14, 14, -1, 1), (14, H - 14, 1, -1), (W - 14, H - 14, -1, -1)):
        s.add(f'<path d="M{cx} {cy + sy * 22}V{cy}H{cx + sx * 22}" fill="none" stroke="{t["destaque"]}" stroke-width="2"/>')
    x = 92
    s.add('<g class="sobe" style="animation-delay:.15s">', s.texto(x, 128, 'Em paralelo com o trabalho', MONO, 14, t['cinza']),
          s.texto(x - 3, 200, 'Engenharia', BRICOLAGE, 70, t['destaque'], espaco=-.04),
          s.linha(x - 3, 268, [('da Computação', BRICOLAGE, t['destaque']), ('.', BRICOLAGE, t['texto'])], 70, espaco=-.04),
          '</g>')
    s.add(s.texto(x, 318, 'Curso junto com o trabalho na Digivolution.', SANS, 19, t['texto2']))

    passo, ciclo = .75, .75 * 16
    tempos = [i * passo for i in range(16)] + [ciclo]
    # diagrama de tempo: CLK e Q0..Q3
    dx, dy, larg = x, 380, 560
    col = larg / 16
    rotulos = ['CLK', 'Q0', 'Q1', 'Q2', 'Q3']
    s.add(f'<rect x="{dx - 8}" y="{dy - 26}" width="{larg + 76}" height="{len(rotulos) * 46 + 22}" fill="#ffffff" '
          f'stroke="{t["texto"]}" stroke-width="1.4"/>')
    for r, rot in enumerate(rotulos):
        yb = dy + r * 46 + 12
        s.add(s.texto(dx + 4, yb - 2, rot, MONO_MED, 12.5, t['texto2']))
        pts = []
        for i in range(16):
            x0 = dx + 52 + i * col
            if r == 0:
                pts += [(x0, yb), (x0, yb - 20), (x0 + col / 2, yb - 20), (x0 + col / 2, yb)]
            else:
                v = (i >> (r - 1)) & 1
                pts += [(x0, yb - 20 * v), (x0 + col, yb - 20 * v)]
        dpath = 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)
        s.add(f'<path d="{dpath}" fill="none" stroke="{t["destaque"] if r else t["texto"]}" stroke-width="1.8" '
              f'stroke-linejoin="round"/>')
    cursor_x = [f'{dx + 52 + i * col:.1f}' for i in range(16)]
    s.add(f'<rect x="{cursor_x[0]}" y="{dy - 22}" width="{col:.1f}" height="{len(rotulos) * 46 + 14}" '
          f'fill="{t["destaque"]}" opacity=".1">' + anim('x', cursor_x + cursor_x[:1], ciclo, tempos, discreto=True)
          + '</rect>')

    # o contador: quatro flip-flops, LEDs e o display
    bx, by = 744, 96
    s.add(f'<rect x="{bx}" y="{by}" width="{X1 - bx + 18}" height="250" fill="#ffffff" stroke="{t["texto"]}" '
          f'stroke-width="1.4"/>', s.texto(bx + 16, by + 26, 'contador de 4 bits', MONO, 12.5, t['cinza']))
    pesos = [8, 4, 2, 1]
    for j, p in enumerate(pesos):
        fx = bx + 30 + j * 76
        bit = 3 - j
        vals = [(v >> bit) & 1 for v in range(16)]
        s.add(f'<rect x="{fx}" y="{by + 120}" width="54" height="60" rx="4" fill="{t["cartao"]}" stroke="{t["texto"]}" '
              f'stroke-width="1.6"/>', s.texto(fx + 27, by + 146, 'FF', MONO_MED, 13, t['texto'], ancora='middle'),
              s.texto(fx + 27, by + 166, f'Q{bit}', MONO, 11.5, t['cinza'], ancora='middle'),
              f'<path d="M{fx + 27} {by + 120}v-26" stroke="{t["texto"]}" stroke-width="1.4"/>',
              f'<circle cx="{fx + 27}" cy="{by + 80}" r="13" fill="{t["cartao2"]}" stroke="{t["texto"]}" stroke-width="1.4"/>',
              f'<circle cx="{fx + 27}" cy="{by + 80}" r="13" fill="{t["destaque"]}">'
              + anim('opacity', vals + vals[:1], ciclo, tempos, discreto=True) + '</circle>',
              s.texto(fx + 27, by + 52, str(p), MONO, 12, t['cinza'], ancora='middle'))
        if j < 3:
            s.add(f'<path d="M{fx + 54} {by + 150}h22" stroke="{t["texto"]}" stroke-width="1.4"/>')
        for v in (0, 1):
            vis = [1 if x_ == v else 0 for x_ in vals]
            s.add(f'<g>{anim("opacity", vis + vis[:1], ciclo, tempos, discreto=True)}'
                  + s.texto(fx + 27, by + 212, str(v), MONO_MED, 20, t['destaque'] if v else t['cinza'], ancora='middle')
                  + '</g>')
    s.add(display(bx + 334, by + 70, 110, t['destaque'], t['cartao2'], ciclo, passo))
    for v in range(16):
        vis = [1 if i == v else 0 for i in range(16)]
        s.add(f'<g>{anim("opacity", vis + vis[:1], ciclo, tempos, discreto=True)}'
              + s.texto(bx + 364, by + 220, f'= {v}', MONO_MED, 15, t['texto2'], ancora='middle') + '</g>')
    s.add(s.texto(dx + larg + 60, dy + len(rotulos) * 46 + 18, 'um pulso de clock por vez', MONO, 12, t['cinza'],
                  ancora='end'))
    s.salvar('faculdade.svg')


# ─── 6. Projetos: cartões de repositório ────────────────────────────────────

def arte_gambito(s, x, y, w, h, t):
    lado = 26
    n = 5
    ox, oy = x + w / 2 - n * lado / 2, y + h / 2 - n * lado / 2
    o = []
    for i in range(n):
        for j in range(n):
            o.append(f'<rect x="{ox + i * lado}" y="{oy + j * lado}" width="{lado}" height="{lado}" '
                     f'fill="{t["borda2"] if (i + j) % 2 else t["cartao"]}"/>')
    o.append(f'<rect x="{ox}" y="{oy}" width="{n * lado}" height="{n * lado}" fill="none" stroke="{t["borda2"]}"/>')
    casas = [(0, 4), (1, 2), (3, 1), (4, 3), (2, 4), (0, 4)]   # pulos de cavalo
    ciclo = 1.2 * (len(casas) - 1)
    xs = ';'.join(f'{ox + c * lado + lado / 2:.1f}' for c, _ in casas)
    ys = ';'.join(f'{oy + l * lado + lado / 2:.1f}' for _, l in casas)
    kt = ';'.join(f'{i / (len(casas) - 1):.3f}' for i in range(len(casas)))
    peca = (f'<g transform="scale(1.15)"><circle cx="0" cy="-6" r="4.6" fill="{t["destaque"]}"/>'
            f'<path d="M-3.6 -2h7.2l2.2 7.5h-11.6z" fill="{t["destaque"]}"/><rect x="-8" y="5" width="16" height="4.5" '
            f'rx="1.5" fill="{t["destaque"]}"/></g>')
    o.append(f'<g><animateMotion values="{";".join(f"{a},{b}" for a, b in zip(xs.split(";"), ys.split(";")))}" '
             f'keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite" calcMode="spline" '
             f'keySplines="{";".join([".5 0 .3 1"] * (len(casas) - 1))}"/>{peca}</g>')
    # uma carta flutuando
    o.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3s" '
             f'repeatCount="indefinite"/><rect x="{ox + n * lado + 16}" y="{oy + 10}" width="44" height="62" rx="6" '
             f'fill="{t["cartao2"]}" stroke="{t["destaque"]}" stroke-width="1.5" transform="rotate(8 {ox + n * lado + 38} '
             f'{oy + 41})"/><path d="M{ox + n * lado + 38} {oy + 30}l8 11-8 11-8-11z" fill="{t["destaque"]}" '
             f'transform="rotate(8 {ox + n * lado + 38} {oy + 41})"/></g>')
    return ''.join(o)


def arte_loja(s, x, y, w, h, t):
    o = []
    cid = s.novo_id('loja')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x + 16}" y="{y}" width="{w - 32}" height="{h}"/></clipPath>')
    tile = 74
    n = 8
    tiras = []
    for i in range(n):
        tx = x + 16 + i * (tile + 12)
        tiras.append(f'<rect x="{tx}" y="{y + 26}" width="{tile}" height="{tile + 22}" rx="8" fill="{t["cartao2"]}" '
                     f'stroke="{t["borda2"]}"/><rect x="{tx + 14}" y="{y + 38}" width="{tile - 28}" height="{tile - 30}" '
                     f'rx="6" fill="{t["borda2"]}" opacity=".7"/><rect x="{tx + 10}" y="{y + tile + 22}" width="{tile - 30}" '
                     f'height="5" rx="2.5" fill="{t["cinza"]}" opacity=".6"/><rect x="{tx + 10}" y="{y + tile + 32}" '
                     f'width="{tile / 2.6:.0f}" height="5" rx="2.5" fill="{t["destaque"]}"/>')
    passo = (tile + 12) * 4
    o.append(f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" '
             f'values="0 0;{-passo} 0" dur="9s" repeatCount="indefinite"/>{"".join(tiras)}</g></g>')
    return ''.join(o)


def arte_velas(s, x, y, w, h, t):
    dados = [(40, 52, 30, 60), (52, 46, 40, 58), (46, 58, 42, 64), (58, 55, 50, 66), (55, 66, 52, 72), (66, 62, 58, 70),
             (62, 74, 60, 80), (74, 70, 66, 78), (70, 82, 68, 88), (82, 79, 74, 86), (79, 90, 76, 96)]
    gx, gy, gw, gh = x + 24, y + 14, w - 48, h - 28
    o = []
    ciclo = 8
    passo = gw / len(dados)
    Y = lambda v: gy + gh - (v - 25) / 80 * gh   # noqa: E731
    for i, (a, f, mn, mx) in enumerate(dados):
        cx = gx + passo * (i + .5)
        cor = t['destaque'] if f >= a else t['cinza']
        t0 = .3 + i * .18
        o.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, t0, t0 + .2, ciclo - .6, ciclo])
                 + f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{Y(mx):.1f}" y2="{Y(mn):.1f}" stroke="{cor}" stroke-width="1.4"/>'
                 + f'<rect x="{cx - 5:.1f}" y="{Y(max(a, f)):.1f}" width="10" height="{max(2.5, abs(Y(a) - Y(f))):.1f}" '
                   f'rx="1" fill="{cor}"/></g>')
    return ''.join(o)


def projetos():
    t = LUCAS
    W, H = 1200, 640
    s = Svg(W, H, 'Projetos pessoais: Gambito Eterno, um xadrez com cartas no estilo roguelike; InnoByte Shop, minha '
                  'loja de tecnologia; e Investidor, um assistente da bolsa com vários modelos de IA, de uso só meu.',
            fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(23), 30, 0, 0, W, H, t['destaque']))
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'Por conta própria', MONO, 14, t['cinza']),
          s.linha(X0 - 3, 160, [('Projetos ', SERIF, t['texto']), ('pessoais', SERIF_IT, t['destaque'])], 62,
                  espaco=-.025), '</g>')
    corpo, _ = s.paragrafo(700, 120, 'Coisas que eu faço fora da Digivolution, pra testar uma ideia nova ou porque eu '
                                     'mesmo queria usar.', SANS, 17, t['texto2'], 420, 1.5, max_linhas=3)
    s.add('<g class="sobe" style="animation-delay:.15s">', corpo, '</g>')
    gap, y, h = 24, 204, 392
    w = (X1 - X0 - 2 * gap) / 3
    artes = {'gambito': arte_gambito, 'innobyte': arte_loja, 'investidor': arte_velas}
    for k, p in enumerate(PESSOAIS):
        x = X0 + k * (w + gap)
        ah = 168
        cid = s.novo_id('pj')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="16"/></clipPath>')
        partes = [f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="16" fill="{t["cartao"]}" '
                  f'stroke="{t["borda"]}" stroke-width="1.3"/>',
                  f'<g clip-path="url(#{cid})"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{ah}" fill="{t["cartao2"]}"/>'
                  + artes[p['id']](s, x, y, w, ah, t) + '</g>',
                  f'<path d="M{x:.1f} {y + ah}h{w:.1f}" stroke="{t["borda"]}"/>',
                  cometa(round(x, 1), y, round(w, 1), h, 16, 10, k * 2.2, t['destaque'], tam=60, opacidade=.8)]
        # cabeçalho de repositório
        yy = y + ah + 40
        partes.append(f'<g transform="translate({x + 24:.1f} {yy - 15})" fill="none" stroke="{t["cinza"]}" '
                      f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2 14V2.5A1.5 1.5 0 0 1 '
                      f'3.5 1H14v12H3.5A1.5 1.5 0 0 0 2 14.5 1.5 1.5 0 0 0 3.5 16H14"/></g>')
        partes.append(s.texto(x + 50, yy, p['nome'], SANS_FORTE, 20, t['texto']))
        tw = medir(p['tipo'], MONO, 11.5) + 18
        partes.append(f'<rect x="{x + w - 24 - tw:.1f}" y="{yy - 16}" width="{tw:.1f}" height="22" rx="11" fill="none" '
                      f'stroke="{t["destaque"]}"/>' + s.texto(x + w - 24 - tw / 2, yy - 1, p['tipo'], MONO, 11.5,
                                                              t['destaque'], ancora='middle'))
        texto = p['texto'].replace(' Fica fechado, só eu uso.', '')   # o rodapé do cartão já diz
        corpo, _ = s.paragrafo(x + 24, yy + 34, texto, SANS, 15, t['texto2'], w - 48, 1.5, max_linhas=4)
        partes.append(corpo)
        if p['site']:
            partes += [s.texto(x + 24, y + h - 24, p['site'], MONO, 12.5, t['cinza']),
                       seta(x + 32 + medir(p['site'], MONO, 12.5), y + h - 24, t['destaque'], 7, 1.4)]
        else:
            partes += [f'<path d="M{x + 24:.1f} {y + h - 24}h9v-7h-9z M{x + 25.5:.1f} {y + h - 31}v-2.5a3 3 0 0 1 6 0v2.5" '
                       f'fill="none" stroke="{t["cinza"]}" stroke-width="1.3"/>',
                       s.texto(x + 42, y + h - 24, 'só eu uso, sem acesso público', MONO, 12.5, t['cinza'])]
        s.add(f'<g class="sobe" style="animation-delay:{.2 + k * .12:.2f}s">', *partes, '</g>')
    s.salvar('projetos.svg')


# ─── 7. Fora do trabalho: o inventário ──────────────────────────────────────

ICONES = {
    'jogo': '<path d="M6 11h4M8 9v4M15 12h.01M18 10h.01"/><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16'
            'a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.41.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 '
            '3-3c0-1.55-.6-6.58-.69-7.26A4 4 0 0 0 17.32 5z"/>',
    'espada': '<path d="M14.5 17.5 3 6V3h3l11.5 11.5M13 19l6-6M16 16l4 4M19 21l2-2"/>',
    'tv': '<rect width="20" height="15" x="2" y="7" rx="2"/><path d="M17 2l-5 5-5-5"/>',
    'manga': '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    'foguete': '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/>'
               '<path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>'
               '<path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    'filme': '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9'
             'M12.4 3.4l3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    'olho': '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    'disco': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="2"/><path d="M12 6a6 6 0 0 0-6 6"/>',
    'musica': '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    'fone': '<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 '
            '1-2-2v-3a2 2 0 0 1 2-2h3"/>',
    'livro': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    'mic': '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3"/>',
    'servidor': '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/>'
                '<path d="M6 6h.01M6 18h.01"/>',
}

INVENTARIO = [
    ('RPG', 'Jogos', 'jogo'), ('soulslike', 'Jogos', 'espada'), ('anime', 'Anime e mangá', 'tv'),
    ('mangá', 'Anime e mangá', 'manga'), ('ficção científica', 'Filmes', 'foguete'), ('filmes da A24', 'Filmes', 'filme'),
    ('thriller', 'Filmes', 'olho'), ('rock', 'Música', 'disco'), ('MPB', 'Música', 'musica'),
    ('trilha de jogo', 'Música', 'fone'), ('livros', 'Leitura', 'livro'), ('podcast de negócios', 'Leitura', 'mic'),
    ('homelab', 'Homelab', 'servidor'),
]


def fora():
    t = LUCAS
    W, H = 1200, 470
    s = Svg(W, H, 'Fora do trabalho, o meu inventário: RPG, soulslike, anime, mangá, ficção científica, filmes da A24, '
                  'thriller, rock, MPB, trilha de jogo, livros, podcast de negócios e homelab.',
            fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(41), 30, 0, 0, W, H, t['destaque']))
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'Fora do trabalho', MONO, 14, t['cinza']),
          s.linha(X0 - 3, 160, [('Meu ', SERIF, t['texto']), ('inventário', SERIF_IT, t['destaque'])], 62, espaco=-.025),
          '</g>')
    cols, lado, gap = 7, 76, 10
    ox, oy = X0, 206
    passo = 1.5
    ciclo = passo * len(INVENTARIO)
    tempos = [i * passo for i in range(len(INVENTARIO))] + [ciclo]
    pos = []
    for i in range(cols * 2):
        x = ox + (i % cols) * (lado + gap)
        y = oy + (i // cols) * (lado + gap)
        pos.append((x, y))
        s.add(f'<rect x="{x}" y="{y}" width="{lado}" height="{lado}" rx="10" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
              f'stroke-width="1.3"/><rect x="{x + 3}" y="{y + 3}" width="{lado - 6}" height="{lado - 6}" rx="8" '
              f'fill="none" stroke="{t["borda"]}"/>')
        if i < len(INVENTARIO):
            _, _, ic = INVENTARIO[i]
            s.add(f'<g transform="translate({x + lado / 2 - 15} {y + lado / 2 - 15}) scale(1.25)" fill="none" '
                  f'stroke="{t["destaque"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
                  f'{ICONES[ic]}</g>')
    xs = [f'{x - 4}' for x, _ in pos[:len(INVENTARIO)]]
    ys = [f'{y - 4}' for _, y in pos[:len(INVENTARIO)]]
    s.add(f'<rect x="{xs[0]}" y="{ys[0]}" width="{lado + 8}" height="{lado + 8}" rx="13" fill="none" '
          f'stroke="{t["destaque2"]}" stroke-width="2.6">'
          + anim('x', xs + xs[:1], ciclo, tempos, discreto=True) + anim('y', ys + ys[:1], ciclo, tempos, discreto=True)
          + '</rect>')
    # painel do item selecionado
    px, py, pw, ph = 720, 206, X1 - 720, 162
    s.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
          f'stroke-width="1.3"/>')
    for i, (nome, cat, ic) in enumerate(INVENTARIO):
        vis = [1 if k == i else 0 for k in range(len(INVENTARIO))]
        s.add(f'<g opacity="{vis[0]}">' + anim('opacity', vis + vis[:1], ciclo, tempos, discreto=True),
              s.texto(px + 26, py + 40, cat.upper(), MONO, 12, t['cinza'], espaco=.08),
              s.texto(px + 24, py + 92, nome, SERIF_PEQ_IT, 34 if medir(nome, SERIF_PEQ_IT, 34) < pw - 60 else 28,
                      t['destaque']),
              s.texto(px + 26, py + 134, f'item {i + 1} de {len(INVENTARIO)}', MONO, 12.5, t['cinza']), '</g>')
    s.add(s.texto(px + pw - 22, py + 134, 'Fora do trabalho', MONO, 12.5, t['cinza'], ancora='end'))
    s.add(s.texto(X0, 418, 'Um item por vez: o que eu jogo, assisto, escuto e leio.', SANS, 17, t['texto2']))
    s.salvar('fora.svg')


# ─── 8. Contato ──────────────────────────────────────────────────────────────

def contato():
    t = LUCAS
    W, H = 1200, 560
    s = Svg(W, H, 'Me chama pra conversar: lucas@digivols.com.br, ou no LinkedIn. Eu mesmo respondo.',
            fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(31), 50, 0, 0, W, H, t['destaque']))
    s.defs.append(f'<radialGradient id="brilho" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{t["destaque"]}" '
                  f'stop-opacity=".12"/><stop offset="1" stop-color="{t["destaque"]}" stop-opacity="0"/></radialGradient>')
    s.add(f'<ellipse cx="600" cy="150" rx="360" ry="150" fill="url(#brilho)"/>')
    ass, larg = assinatura(s, 0, 0, 1, t['destaque'])   # só pra medir a proporção
    s.defs.pop()
    alt = 200
    ass, larg = assinatura(s, 600 - (alt * larg) / 2, 40, alt, t['destaque'], peso='fina', ciclo=11, escrita=2.8,
                           atraso=.5)
    s.add(ass)
    s.add('<g class="sobe" style="animation-delay:.2s">',
          s.linha(600, 330, [('Me chama pra ', SERIF, t['texto']), ('conversar', SERIF_IT, t['destaque']),
                             ('.', SERIF, t['texto'])], 58, ancora='middle', espaco=-.025), '</g>')
    s.add(s.texto(600, 374, 'Sobre trabalho, sobre um sistema ou pra uma partida. Eu mesmo respondo.', SANS, 18,
                  t['texto2'], ancora='middle'))
    email = 'lucas@digivols.com.br'
    fe = F('fraunces', wght=500, opsz=72)
    lw = medir(email, fe, 34)
    s.add(s.texto(600, 434, email, fe, 34, t['destaque'], ancora='middle'),
          f'<rect x="{600 - lw / 2:.1f}" y="446" width="{lw:.1f}" height="1.4" fill="{t["destaque"]}" opacity=".55"/>')
    cores = [LUCAS['destaque'], INDUSTRIA['destaque'], TI['destaque'], DIGI['destaque'], FACULDADE['destaque'],
             LUCAS['destaque']]
    sw = (X1 - X0) / len(cores)
    for k, c in enumerate(cores):
        s.add(f'<rect x="{X0 + k * sw:.1f}" y="500" width="{sw:.1f}" height="5" fill="{c}" opacity=".9"/>')
    s.add(f'<rect x="{X0}" y="497" width="70" height="11" rx="5.5" fill="#ffffff" opacity=".5">'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;{X1 - X0 - 70} 0;0 0" dur="9s" '
          f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></rect>')
    s.salvar('contato.svg')


def icone(nome, x, y, cor):
    tr = (f'transform="translate({x} {y})" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" '
          f'stroke-linejoin="round"')
    if nome == 'linkedin':
        return f'<g {tr}><rect x="1" y="1" width="22" height="22" rx="5"/><path d="M7 10v7M7 7v.01M11 17v-7M11 13a3 3 0 0 1 6 0v4"/></g>'
    if nome == 'globo':
        return (f'<g {tr}><circle cx="12" cy="12" r="10.5"/><path d="M1.5 12h21M12 1.5c3 3 4.2 6.6 4.2 10.5S15 19.5 12 22.5'
                f'C9 19.5 7.8 15.9 7.8 12S9 4.5 12 1.5"/></g>')
    if nome == 'email':
        return f'<g {tr}><rect x="1" y="4" width="22" height="16" rx="3"/><path d="m2 6 10 7 10-7"/></g>'
    return f'<g {tr}><path d="M5 19 19 5M8 5h11v11"/></g>'


def botao(c, k):
    t = LUCAS
    W, H = 290, 72
    s = Svg(W, H, c['rotulo'], fundo=t['cartao'], raio=16, borda=t['borda'])
    s.add(cometa(1, 1, W - 2, H - 2, 16, 7, k * 1.6, t['destaque'], tam=110),
          icone(c['icone'], 28, 24, t['destaque']),
          s.texto(70, 44, c['rotulo'], SANS_FORTE, 21, t['texto']),
          seta(W - 40, 43, t['cinza'], 10, 1.7))
    s.salvar(f'botao-{c["id"]}.svg')


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    so = set(sys.argv[1:])
    pecas = dict(topo=topo, industria=industria, ti=ti, digivolution=digivolution, faculdade=faculdade,
                 projetos=projetos, fora=fora, contato=contato)
    for nome, f in pecas.items():
        if not so or nome in so:
            f()
    if not so or 'botoes' in so:
        for k, c in enumerate(CONTATOS):
            botao(c, k)
