#!/usr/bin/env python3
"""Gera as artes animadas do README (assets/*.svg).

O perfil conta a trajetória em capítulos, como o portfólio (lucasaraujo-dev.com): cada etapa tem o seu visual,
com as mesmas cores e fontes do site. Tudo fica embutido em cada SVG (ver base.py).

    python3 -I gerador/gerar.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I não põe a pasta do script no caminho

from andar import PASSADA, PASSO_CHAO, andarilho, andarilhos, marcha  # noqa: E402
from base import (AQUI, SAIDA, F, Svg, assinatura, cometa, faiscas, imagem_b64, medir, quebrar,  # noqa: E402
                  seta)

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

CAPITULOS = [
    ('industria', 'Indústria', 'SENAI e Grupo Bauminas', INDUSTRIA, PLACA),
    ('ti', 'TI', 'Vip Tecnologia', TI, MONO_TIT),
    ('digivolution', 'Digivolution', 'Hoje, fundador', DIGI, OUTFIT),
    ('faculdade', 'Faculdade', 'Engenharia da Computação', FACULDADE, BRICOLAGE),
    ('projetos', 'Projetos', 'Por conta própria', LUCAS, SERIF_PEQ),
    ('fora', 'Fora do trabalho', 'Jogos, anime, música', LUCAS, SERIF_PEQ),
]

ETAPAS_INDUSTRIA = [
    ('SENAI', 'Aprendiz', 'Aprendiz', 'Curso de aprendizagem industrial. Foi o meu primeiro contato com a indústria.'),
    ('Grupo Bauminas', 'Portaria', '1 ano',
     'Terceirizado, lidando com o público o dia inteiro. Foi onde eu mais aprendi sobre atendimento.'),
    ('Grupo Bauminas', 'Operação', '2020 – 2024',
     'Contratado. Passei por planejamento, manutenção, qualidade e expedição.'),
]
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

GOSTOS = [
    ('Jogos', 'RPG, soulslike', 'jogo'),
    ('Anime e mangá', 'anime, mangá', 'tv'),
    ('Filmes', 'ficção científica, filmes da A24, thriller', 'filme'),
    ('Música', 'rock, MPB, trilha de jogo', 'musica'),
    ('Leitura', 'livros, podcast de negócios', 'livro'),
    ('Homelab', '', 'servidor'),
]
FAIXA_GOSTOS = ['RPG', 'soulslike', 'anime', 'mangá', 'ficção científica', 'filmes da A24', 'thriller', 'homelab',
                'rock', 'MPB', 'trilha de jogo', 'podcast de negócios', 'livros']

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


# ─── 1. Topo ─────────────────────────────────────────────────────────────────

def chip(s, k, x, y, w, h, cap):
    id_, rotulo, quando, t, fonte = cap
    claro = t['fundo'] in (INDUSTRIA['fundo'], FACULDADE['fundo'])
    cid = s.novo_id('chip')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/></clipPath>')
    out = [f'<g class="sobe" style="animation-delay:{1.0 + k * .09:.2f}s">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{t["fundo"]}" '
           f'stroke="{t["borda2"] if not claro else t["borda2"]}" stroke-width="1.2"/>',
           s.texto(x + 15, y + 32, rotulo, fonte, 17 if fonte != PLACA else 15.5, t['texto'],
                   espaco=-.02 if fonte in (PLACA, OUTFIT, BRICOLAGE) else 0)]
    for i, l in enumerate(quebrar(quando, MONO, 11.5, w - 30)):
        out.append(s.texto(x + 15, y + 54 + i * 15, l, MONO, 11.5, t['cinza']))
    d = t['destaque']
    if id_ == 'industria':   # fita zebrada correndo
        out.append(f'<g clip-path="url(#{cid})"><g>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;-16 0" dur="1.2s" '
                   f'repeatCount="indefinite"/>'
                   + ''.join(f'<path d="M{x + i * 16:.1f} {y + h}l8 -8h8l-8 8z" fill="{d if i % 2 else t["texto"]}"/>'
                             for i in range(-1, int(w / 16) + 3)) + '</g></g>')
    elif id_ == 'ti':        # dois LEDs
        out.append(f'<circle cx="{x + w - 30}" cy="{y + 22}" r="3.6" fill="{d}" class="pisca" '
                   f'style="animation-duration:1.1s"/><circle cx="{x + w - 17}" cy="{y + 22}" r="3.6" fill="#ffb020" '
                   f'class="pisca" style="animation-duration:.7s;animation-delay:-.3s"/>')
    elif id_ == 'digivolution':   # o homem da logo andando
        f = andarilhos()[5]
        esc_ = 38 / 362
        s.defs.append(f'<filter id="tinta" x="0" y="0" width="1" height="1"><feFlood flood-color="{d}"/>'
                      f'<feComposite operator="in" in2="SourceAlpha"/></filter>')
        out.append(f'<g transform="translate({x + w - 30:.1f} {y + h - 9 - PASSO_CHAO * esc_:.1f}) scale({esc_:.4f})" '
                   f'filter="url(#tinta)">{andarilho(f, 0)}</g>')
    elif id_ == 'faculdade':  # cota de desenho técnico
        out.append(f'<path d="M{x + 15} {y + h - 13}h{w - 30}M{x + 15} {y + h - 18}v10M{x + w - 15} {y + h - 18}v10" '
                   f'stroke="{d}" stroke-width="1.2" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
                   + anim('stroke-dashoffset', [1, 0, 0, 1], 6, [0, 1.2, 5.4, 6]) + '</path>')
    else:                     # sublinhado âmbar
        out.append(f'<rect x="{x + 15}" y="{y + h - 14}" width="40" height="1.5" fill="{d}">'
                   + anim('width', [8, 40, 8], 3.2 + k * .4) + '</rect>')
    out.append('</g>')
    return ''.join(out)


def topo():
    t = LUCAS
    W, H = 1200, 690
    s = Svg(W, H, 'Lucas Araújo. ' + RESUMO, fundo=t['fundo'], borda=t['borda'])
    rnd = random.Random(11)
    s.add(faiscas(rnd, 70, 0, 0, W, H, t['destaque']))

    # assinatura + endereço do site
    ass, larg = assinatura(s, X0 - 4, 34, 64, t['destaque'], ciclo=11, atraso=.3)
    s.add(ass, s.texto(X0 + larg + 18, 78, 'lucasaraujo-dev.com', MONO, 15, t['cinza']))

    s.add('<g class="sobe" style="animation-delay:.15s">',
          s.texto(X0, 164, 'Minas Gerais, Brasil', MONO, 14, t['cinza']), '</g>')
    s.add('<g class="sobe" style="animation-delay:.3s">',
          s.texto(X0 - 4, 250, 'Oi, eu sou', SERIF, 92, t['texto'], espaco=-.025),
          s.linha(X0 - 4, 344, [('o ', SERIF, t['texto']), ('Lucas', SERIF_IT, t['destaque']),
                                ('.', SERIF, t['texto'])], 92, espaco=-.025), '</g>')
    corpo, _ = s.paragrafo(X0, 400, RESUMO, SANS, 19.5, t['texto2'], 560, 1.55, max_linhas=4)
    s.add('<g class="sobe" style="animation-delay:.5s">', corpo, '</g>')

    # retrato no anel
    cx, cy, r = 905, 268, 176
    foto, _ = imagem_b64(os.path.join(IMAGENS, 'lucas-recorte.webp'), 460)
    s.defs.append(f'<clipPath id="rosto"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
                  f'<radialGradient id="luz" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{t["destaque"]}" '
                  f'stop-opacity=".1"/><stop offset="1" stop-color="{t["destaque"]}" stop-opacity="0"/></radialGradient>')
    s.add('<g class="aparece" style="animation-delay:.2s">',
          f'<circle cx="{cx}" cy="{cy}" r="{r + 70}" fill="url(#luz)"/>',
          f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="none" stroke="{t["borda2"]}" stroke-width="1.5" '
          f'stroke-dasharray="1.5 7" stroke-linecap="round"/>',
          f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["cartao"]}"/>',
          f'<image href="{foto}" x="{cx - 200}" y="{cy - 196}" width="400" height="400" clip-path="url(#rosto)"/>',
          f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["borda"]}" stroke-width="1.5"/>',
          f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" '
          f'dur="16s" repeatCount="indefinite"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r + 36}" fill="none" stroke="{t["destaque"]}" stroke-width="3" '
          f'stroke-linecap="round" pathLength="100" stroke-dasharray="16 84"/>'
          f'<circle cx="{cx + r + 36}" cy="{cy}" r="4" fill="{t["destaque2"]}"/></g>',
          f'<g><animateTransform attributeName="transform" type="rotate" values="360 {cx} {cy};0 {cx} {cy}" '
          f'dur="27s" repeatCount="indefinite"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="none" stroke="{t["destaque"]}" stroke-width="1.2" '
          f'stroke-opacity=".6" pathLength="100" stroke-dasharray="5 95"/></g>', '</g>')

    # índice de capítulos, cada um no visual da etapa
    y = 568
    s.add('<g class="aparece" style="animation-delay:.9s">',
          s.texto(X0, y - 16, 'Cada etapa da minha vida tem o seu visual. É só descer.', MONO, 13, t['cinza']), '</g>')
    gap = 12
    w = (X1 - X0 - gap * 5) / 6
    for k, cap in enumerate(CAPITULOS):
        s.add(chip(s, k, X0 + k * (w + gap), y, w, 92, cap))
    s.salvar('topo.svg')


# ─── 2. Indústria ────────────────────────────────────────────────────────────

def carimbo(s, x, y, texto, cor, atraso, ciclo=12):
    """Carimbo que bate no cartão, fica e some (em laço)."""
    tam = 13
    larg = medir(texto.upper(), ARCHIVO_MED, tam, .06) + 18
    t0 = atraso
    return (f'<g transform="translate({x - larg / 2:.1f} {y + 12.5}) rotate(-8)"><g opacity="0">'
            + anim('opacity', [0, 0, .92, .92, 0, 0], ciclo, [0, t0, t0 + .12, ciclo - 1.4, ciclo - .9, ciclo])
            + f'<animateTransform attributeName="transform" type="scale" values="1.9;1.9;1;1" '
              f'keyTimes="0;{t0 / ciclo:.4f};{(t0 + .14) / ciclo:.4f};1" dur="{ciclo}s" repeatCount="indefinite"/>'
            + f'<rect x="{-larg / 2:.1f}" y="-12.5" width="{larg:.1f}" height="25" rx="3" fill="none" stroke="{cor}" '
              f'stroke-width="2"/>'
            + f'<rect x="{-larg / 2 + 3:.1f}" y="-9.5" width="{larg - 6:.1f}" height="19" rx="2" fill="none" '
              f'stroke="{cor}" stroke-width=".8"/>'
            + s.texto(0, 4.5, texto.upper(), ARCHIVO_MED, tam, cor, ancora='middle', espaco=.06)
            + '</g></g>')


def engrenagem(cx, cy, r, dentes, cor, dur, sentido=1, furo=None):
    pts = []
    passo = 2 * math.pi / dentes
    ext = r + 4.5
    for i in range(dentes):
        a = i * passo
        for ang, rr in ((a - passo * .28, r), (a - passo * .17, ext), (a + passo * .17, ext), (a + passo * .28, r)):
            pts.append(f'{cx + rr * math.cos(ang):.1f},{cy + rr * math.sin(ang):.1f}')
    ida, volta = ('0', '360') if sentido > 0 else ('360', '0')
    return (f'<g><animateTransform attributeName="transform" type="rotate" values="{ida} {cx} {cy};{volta} {cx} {cy}" '
            f'dur="{dur}s" repeatCount="indefinite"/><polygon points="{" ".join(pts)}" fill="{cor}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{furo or r * .38:.1f}" fill="#efebe3"/></g>')


def painel_area(s, x, y, w, h, k, sigla, nome, t):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{t["cartao"]}" stroke="{t["texto"]}" '
           f'stroke-width="2"/>', parafusos(x, y, w, h, t['borda2'], 2.6, 7),
           s.texto(x + 18, y + 32, sigla, PLACA, 20, t['texto'], espaco=-.02),
           s.texto(x + 18, y + 50, nome, ARCHIVO, 12.5, t['cinza']),
           f'<circle cx="{x + w - 20}" cy="{y + 22}" r="3.4" fill="{t["destaque"]}" class="pisca" '
           f'style="animation-duration:{1.1 + k * .3:.1f}s"/>']
    ax, ay, aw, ah = x + 16, y + 62, w - 32, h - 76
    out.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="2" fill="{t["fundo"]}" '
               f'stroke="{t["borda"]}"/>')
    d, tx = t['destaque'], t['texto']
    if sigla == 'PCP':      # Gantt: barras crescem, a linha de hoje anda
        barras = [(.04, .3), (.18, .26), (.34, .38), (.1, .22), (.5, .3)]
        for i, (bx, bw) in enumerate(barras):
            yy = ay + 9 + i * (ah - 14) / 5
            out.append(f'<line x1="{ax + 6}" x2="{ax + aw - 6}" y1="{yy + 3.5:.1f}" y2="{yy + 3.5:.1f}" '
                       f'stroke="{t["borda"]}" stroke-width=".8"/>')
            L = bw * (aw - 12)
            out.append(f'<rect x="{ax + 6 + bx * (aw - 12):.1f}" y="{yy:.1f}" width="0" height="7" rx="1.5" '
                       f'fill="{d if i == 2 else tx}">'
                       + anim('width', [0, 0, f'{L:.1f}', f'{L:.1f}', 0], 7, [0, .3 + i * .25, 1.2 + i * .25, 6.4, 7])
                       + '</rect>')
        out.append(f'<line x1="{ax + 6}" x2="{ax + 6}" y1="{ay + 4}" y2="{ay + ah - 4}" stroke="{d}" stroke-width="1.2" '
                   f'stroke-dasharray="3 3"><animateTransform attributeName="transform" type="translate" '
                   f'values="0 0;{aw - 12} 0" dur="7s" repeatCount="indefinite"/></line>')
    elif sigla == 'PCM':    # engrenagens
        cy = ay + ah / 2
        gx, gy = ax + aw / 2 - 18, cy + 4
        out.append(engrenagem(gx, gy, 19, 12, tx, 7))
        out.append(engrenagem(gx + 30.5, gy - 16, 11, 7, d, 7 * 7 / 12, -1, 4))
    elif sigla == 'Qualidade':   # carta de controle se desenhando
        lims = [ay + 10, ay + ah / 2, ay + ah - 10]
        for i, yy in enumerate(lims):
            out.append(f'<line x1="{ax + 6}" x2="{ax + aw - 6}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{d if i != 1 else t["borda2"]}" '
                       f'stroke-width=".9" stroke-dasharray="{"4 3" if i != 1 else "0"}" opacity=".8"/>')
        rnd = random.Random(4)
        pts = [(ax + 10 + i * (aw - 20) / 13, ay + ah / 2 + rnd.uniform(-1, 1) * (ah / 2 - 16)) for i in range(14)]
        pts[9] = (pts[9][0], ay + 12)   # um ponto encostando no limite
        dpath = 'M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in pts)
        out.append(f'<path d="{dpath}" fill="none" stroke="{tx}" stroke-width="1.4" stroke-linejoin="round" '
                   f'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
                   + anim('stroke-dashoffset', [1, 0, 0, 1], 7, [0, 2.4, 6.4, 7]) + '</path>')
        px, py = pts[9]
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{d}" opacity="0">'
                   + anim('opacity', [0, 0, 1, 1, 0], 7, [0, 1.6, 1.7, 6.4, 7]) + '</circle>')
    else:                   # expedição: caixas empilhando no palete
        base = ay + ah - 10
        px0 = ax + aw / 2 - 33
        out.append(f'<rect x="{px0 - 4}" y="{base}" width="74" height="5" fill="{tx}"/>'
                   f'<rect x="{px0}" y="{base + 5}" width="6" height="3" fill="{tx}"/>'
                   f'<rect x="{px0 + 30}" y="{base + 5}" width="6" height="3" fill="{tx}"/>'
                   f'<rect x="{px0 + 60}" y="{base + 5}" width="6" height="3" fill="{tx}"/>')
        caixas = [(0, 0), (22, 0), (44, 0), (11, 1), (33, 1), (22, 2)]
        for i, (cx_, nivel) in enumerate(caixas):
            yy = base - 16 - nivel * 16
            t0 = .4 + i * .55
            out.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], 7, [0, t0, t0 + .05, 6.4, 7])
                       + f'<animateTransform attributeName="transform" type="translate" values="0 -26;0 -26;0 0;0 0" '
                         f'keyTimes="0;{t0 / 7:.4f};{(t0 + .3) / 7:.4f};1" dur="7s" repeatCount="indefinite"/>'
                       + f'<rect x="{px0 + cx_:.1f}" y="{yy:.1f}" width="21" height="15.5" rx="1" fill="#d8c39c" '
                         f'stroke="{tx}" stroke-width="1.1"/><rect x="{px0 + cx_ + 9:.1f}" y="{yy:.1f}" width="3" '
                         f'height="15.5" fill="{d}"/></g>')
    return ''.join(out)


def esteira(s, x0, x1, y, t, caixas=6, volta=16):
    d, tx = t['destaque'], t['texto']
    out = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="5" rx="2" fill="{tx}"/>',
           f'<line x1="{x0 + 4}" x2="{x1 - 4}" y1="{y + 2.5}" y2="{y + 2.5}" stroke="{t["borda2"]}" stroke-width="1.4" '
           f'stroke-dasharray="6 10"><animate attributeName="stroke-dashoffset" values="16;0" dur=".42s" '
           f'repeatCount="indefinite"/></line>']
    n = int((x1 - x0) / 37)
    for i in range(n + 1):
        cx = x0 + 8 + i * (x1 - x0 - 16) / n
        out.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx:.1f} {y + 16};'
                   f'360 {cx:.1f} {y + 16}" dur="1.5s" repeatCount="indefinite"/>'
                   f'<circle cx="{cx:.1f}" cy="{y + 16}" r="8" fill="{t["fundo"]}" stroke="{tx}" stroke-width="1.6"/>'
                   f'<path d="M{cx - 5.5:.1f} {y + 16}h11M{cx:.1f} {y + 10.5}v11" stroke="{tx}" stroke-width="1.4"/></g>')
    cid = s.novo_id('est')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x0}" y="{y - 60}" width="{x1 - x0}" height="66"/></clipPath>')
    out.append(f'<g clip-path="url(#{cid})">')
    for k in range(caixas):
        atraso = volta * k / caixas
        L = 34 if k % 2 else 30
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{x0 - 40} 0;{x1 + 4} 0" '
                   f'dur="{volta}s" begin="{-atraso:.2f}s" repeatCount="indefinite"/>'
                   f'<rect x="0" y="{y - L + 2}" width="{L}" height="{L - 2}" rx="1.5" fill="{t["cartao2"]}" '
                   f'stroke="{tx}" stroke-width="1.6"/>'
                   f'<rect x="{L / 2 - 3:.1f}" y="{y - L + 2}" width="6" height="{L - 2}" fill="{d}"/>'
                   f'<path d="M{L * .22:.1f} {y - L * .35:.1f}v-8m-3 3 3-3 3 3" fill="none" stroke="{tx}" '
                   f'stroke-width="1.2"/></g>')
    out.append('</g>')
    return ''.join(out)


def industria():
    t = INDUSTRIA
    W, H = 1200, 1064
    s = Svg(W, H, 'Indústria: cinco anos. Comecei no curso de aprendizagem industrial do SENAI, entrei no Grupo '
                  'Bauminas pela portaria e depois fui contratado para a operação, passando por PCP, PCM, qualidade '
                  'e expedição.', fundo=t['fundo'], borda=t['borda2'])
    # pontilhado de papel
    s.defs.append(f'<pattern id="papel" width="22" height="22" patternUnits="userSpaceOnUse">'
                  f'<circle cx="2" cy="2" r=".9" fill="{t["borda2"]}" opacity=".55"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#papel)"/>')
    s.add(f'<path d="M0 0h{W}v10H0z" fill="{t["texto"]}"/>' + ''.join(
        f'<path d="M{i * 26} 10l13 -10h13l-13 10z" fill="{t["destaque"]}"/>' for i in range(W // 26 + 1)))

    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'SENAI · Grupo Bauminas', MONO, 14, t['cinza']),
          s.texto(X0 - 3, 178, 'Cinco anos', PLACA, 78, t['texto'], espaco=-.02),
          s.linha(X0 - 3, 258, [('de ', PLACA, t['texto']), ('indústria', PLACA, t['destaque']),
                                 ('.', PLACA, t['texto'])], 78, espaco=-.02), '</g>')
    corpo, _ = s.paragrafo(X0, 306, 'Comecei no curso de aprendizagem industrial do SENAI, entrei no Grupo Bauminas '
                                    'pela portaria e depois fui contratado para a operação.',
                           ARCHIVO, 19, t['texto2'], 640, 1.5, max_linhas=2)
    s.add('<g class="sobe" style="animation-delay:.25s">', corpo, '</g>')

    # três etapas, cada uma com o seu carimbo
    gap, y, h = 24, 378, 178
    w = (X1 - X0 - 2 * gap) / 3
    for k, (onde, titulo, selo, texto) in enumerate(ETAPAS_INDUSTRIA):
        x = X0 + k * (w + gap)
        corpo, _ = s.paragrafo(x + 22, y + 108, texto, ARCHIVO, 16, t['texto2'], w - 44, 1.45, max_linhas=3)
        s.add(f'<g class="sobe" style="animation-delay:{.35 + k * .12:.2f}s">',
              f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="4" fill="{t["cartao"]}" stroke="{t["texto"]}" '
              f'stroke-width="2"/>', parafusos(x, y, w, h, t['borda2']),
              s.texto(x + 22, y + 36, onde, MONO, 12.5, t['cinza']),
              s.texto(x + 21, y + 76, titulo, PLACA, 31, t['texto'], espaco=-.02), corpo,
              carimbo(s, x + w - 20, y + 20, selo, t['destaque'], 1.2 + k * .45), '</g>')

    s.add(esteira(s, X0, X1, 640, t))

    # dentro da fábrica
    y = 716
    s.add('<g class="sobe" style="animation-delay:.2s">',
          s.texto(X0 - 2, y + 30, 'Dentro da', PLACA, 36, t['texto'], espaco=-.02),
          s.texto(X0 - 2, y + 70, 'fábrica', PLACA, 36, t['texto'], espaco=-.02), '</g>')
    corpo, n = s.paragrafo(X0, y + 108, 'Na operação passei por quatro áreas. Além do trabalho de cada uma, eu:',
                           ARCHIVO, 16.5, t['texto2'], 360, 1.45, max_linhas=2)
    s.add(corpo)
    ciclo = 9
    for i, item in enumerate(ROTINA):
        yy = y + 108 + n * 24 + 26 + i * 38
        t0 = .5 + i * .6
        s.add(f'<rect x="{X0}" y="{yy - 15}" width="18" height="18" rx="2" fill="{t["cartao"]}" stroke="{t["texto"]}" '
              f'stroke-width="1.8"/>',
              f'<path d="M{X0 + 4} {yy - 6}l4 4.5 7.5 -9" fill="none" stroke="{t["destaque"]}" stroke-width="2.6" '
              f'stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
              + anim('stroke-dashoffset', [1, 1, 0, 0, 1], ciclo, [0, t0, t0 + .3, ciclo - .5, ciclo]) + '</path>',
              s.texto(X0 + 32, yy, item, ARCHIVO, 17, t['texto']))

    xa, gap = 488, 18
    wa = (X1 - xa - gap) / 2
    ha = 146
    for k, (sigla, nome) in enumerate(AREAS):
        x = xa + (k % 2) * (wa + gap)
        yy = y + (k // 2) * (ha + gap)
        s.add(f'<g class="sobe" style="animation-delay:{.3 + k * .1:.2f}s">',
              painel_area(s, x, yy, wa, ha, k, sigla, nome, t), '</g>')
    s.salvar('industria.svg')


# ─── 3. TI ───────────────────────────────────────────────────────────────────

CORES_CABO = ['#4a7bd0', '#d6b13a', '#8a9aa0', '#c8553d', '#3ddc84', '#4a7bd0', '#d6b13a', '#8a9aa0', '#c8553d']
LIGACOES = [(1, 0), (3, 2), (6, 3), (8, 5), (11, 6), (14, 8), (17, 9), (20, 10), (22, 11)]


def _sorteio(i):
    x = math.sin(i * 12.9898 + 4.1414) * 43758.5453
    return x - math.floor(x)


def rack(s, t):
    """Rack com patch panel, switch, roteador e servidor (o mesmo desenho do site, viewBox 520x392)."""
    c, c2, b2, fu, d, am = t['cartao'], t['cartao2'], t['borda2'], t['fundo'], t['destaque'], '#ffb020'
    patch = lambda p: 62 + p * 17   # noqa: E731
    sw = lambda q: 112 + q * 26     # noqa: E731
    o = []
    for x in (16, 486):
        o.append(f'<rect x="{x}" y="8" width="18" height="376" rx="2" fill="{c2}" stroke="{b2}"/>')
        o += [f'<rect x="{x + 6}" y="{16 + i * 14.8:.1f}" width="6" height="5" rx="1" fill="{fu}"/>' for i in range(25)]
    o.append(f'<rect x="34" y="24" width="452" height="40" rx="3" fill="{c}" stroke="{b2}"/>')
    o += [f'<rect x="{patch(p)}" y="39" width="12" height="10" rx="1.5" fill="{fu}" stroke="{b2}" stroke-width=".8"/>'
          for p in range(24)]
    o.append(f'<rect x="34" y="74" width="452" height="40" rx="3" fill="{c}" stroke="{b2}"/>')
    o += [f'<path d="M{70 + i * 76} 80v28h26v-28" fill="none" stroke="{b2}" stroke-width="3"/>' for i in range(6)]
    o.append(f'<rect x="34" y="124" width="452" height="52" rx="3" fill="{c}" stroke="{b2}"/>'
             f'<circle cx="48" cy="160" r="2.6" fill="{d}"/>')
    o.append(s.texto(44, 146, 'SW-01', MONO, 9, t['cinza']))
    for i in range(24):
        col, lin = i % 12, i // 12
        x, y = sw(col), (154 if lin else 136)
        o.append(f'<rect x="{x}" y="{y}" width="20" height="13" rx="1.5" fill="{fu}" stroke="{b2}" stroke-width=".8"/>')
        if any(q == col for _, q in LIGACOES) or _sorteio(i) > .45:
            yl = y + 14.5 if lin else y - 4
            o.append(f'<rect x="{x + 2}" y="{yl}" width="5" height="2.2" fill="{d}"/>'
                     f'<rect x="{x + 13}" y="{yl}" width="5" height="2.2" fill="{am}" class="pisca" '
                     f'style="animation-duration:{.35 + _sorteio(i + 50) * 1.1:.2f}s;'
                     f'animation-delay:{-_sorteio(i + 99) * 2:.2f}s"/>')
    o += [f'<rect x="{430 + (i % 2) * 24}" y="{136 if i < 2 else 154}" width="18" height="12" rx="1" fill="{fu}" '
          f'stroke="{b2}" stroke-width=".8"/>' for i in range(4)]
    o.append(f'<rect x="34" y="186" width="452" height="38" rx="3" fill="{c}" stroke="{b2}"/>')
    o += [f'<rect x="{60 + i * 13.6:.1f}" y="196" width="6" height="18" rx="3" fill="{fu}"/>' for i in range(30)]
    o.append(f'<rect x="34" y="234" width="452" height="40" rx="3" fill="{c}" stroke="{b2}"/>'
             f'<rect x="46" y="244" width="128" height="20" rx="2" fill="{fu}" stroke="{t["borda"]}"/>')
    o.append(f'<g>{anim("opacity", [1, .55, 1], 2.4)}' + s.texto(54, 258, 'WAN 1 online', MONO, 10, d) + '</g>')
    o += [f'<rect x="{360 + i * 30}" y="246" width="22" height="16" rx="1.5" fill="{fu}" stroke="{b2}" '
          f'stroke-width=".8"/>' for i in range(4)]
    for i in range(5):
        cls = (f' class="pisca" style="animation-duration:{.5 + _sorteio(i + 7) * 1.2:.2f}s"' if i % 2 else '')
        o.append(f'<circle cx="{200 + i * 16}" cy="254" r="2.4" fill="{am if i % 2 else d}"{cls}/>')
    o.append(f'<rect x="34" y="284" width="452" height="92" rx="3" fill="{c}" stroke="{b2}"/>')
    for i in range(8):
        x, y = 48 + (i % 4) * 104, (296 if i < 4 else 334)
        o.append(f'<rect x="{x}" y="{y}" width="92" height="30" rx="2" fill="{c2}" stroke="{b2}" stroke-width=".8"/>'
                 f'<rect x="{x + 8}" y="{y + 12}" width="54" height="5" rx="1" fill="{fu}"/>'
                 f'<circle cx="{x + 80}" cy="{y + 15}" r="2.3" fill="{d}" class="pisca" '
                 f'style="animation-duration:{.6 + _sorteio(i + 31) * 1.6:.2f}s;animation-delay:{-_sorteio(i + 3):.2f}s"/>')
    for i, (p, q) in enumerate(LIGACOES):
        x1, x2 = patch(p) + 6, sw(q) + 10
        o.append(f'<path id="cabo{i}" d="M{x1} 48 C{x1} 102, {x2} 92, {x2} 140" pathLength="1" fill="none" '
                 f'stroke="{CORES_CABO[i]}" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="1" '
                 f'stroke-dashoffset="1">'
                 + anim('stroke-dashoffset', [1, 1, 0, 0, 1], 14, [0, .3 + i * .12, .9 + i * .12, 13.3, 14]) + '</path>')
    for i, c_ in enumerate((0, 3, 5, 7)):
        o.append(f'<circle r="2.6" fill="{t["texto"]}"><animateMotion dur="{1.4 + i * .35:.2f}s" '
                 f'begin="{-i * .5:.1f}s" repeatCount="indefinite" keyPoints="{"1;0" if i % 2 else "0;1"}" '
                 f'keyTimes="0;1" calcMode="linear"><mpath href="#cabo{c_}"/></animateMotion></circle>')
    return ''.join(o)


def terminal(s, x, y, w, h, t, linhas, prompt, titulo, ciclo):
    tam, lh = 14.5, 22
    cw = medir('m', MONO, tam)
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
         f'stroke-width="1.2"/>', f'<path d="M{x} {y + 34}h{w}" stroke="{t["borda"]}"/>']
    o += [f'<circle cx="{x + 18 + i * 15}" cy="{y + 17}" r="4.5" fill="{t["borda2"]}"/>' for i in range(3)]
    o.append(s.texto(x + w / 2, y + 22, titulo, MONO, 12, t['cinza'], ancora='middle'))
    tempo, yy = 1.0, y + 64
    fim = ciclo - 1.0
    for i, (tipo, txt) in enumerate(linhas):
        base = x + 18
        if tipo == 'comando':
            pw = medir(prompt + ' ', MONO, tam)
            n = len(txt)
            passo = .07
            cid = s.novo_id('dig')
            larg = [0] + [k * cw for k in range(1, n + 1)]
            tempos = [0, tempo] + [tempo + .25 + k * passo for k in range(1, n + 1)] + [fim, ciclo]
            valores = [0, 0] + [f'{v:.1f}' for v in larg[1:]] + [f'{larg[-1]:.1f}', 0]
            s.defs.append(f'<clipPath id="{cid}"><rect x="{base + pw:.1f}" y="{yy - 17}" width="0" height="24">'
                          + anim('width', valores, ciclo, tempos, discreto=True) + '</rect></clipPath>')
            o.append(f'<g opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, tempo, fim], discreto=True)
                     + s.texto(base, yy, prompt, MONO_MED, tam, t['destaque']) + '</g>')
            o.append(f'<g clip-path="url(#{cid})">' + s.texto(base + pw, yy, txt, MONO, tam, t['texto']) + '</g>')
            fim_dig = tempo + .25 + n * passo
            cx = [f'{base + pw + v:.1f}' for v in larg]
            o.append(f'<rect x="{cx[0]}" y="{yy - 13}" width="{cw * .9:.1f}" height="16" fill="{t["destaque"]}" '
                     f'opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, tempo, fim_dig + .35], discreto=True)
                     + anim('x', [cx[0], cx[0]] + cx[1:] + [cx[-1]], ciclo,
                            [0, tempo] + [tempo + .25 + k * passo for k in range(1, n + 1)] + [ciclo], discreto=True)
                     + '</rect>')
            tempo = fim_dig + .45
        else:
            o.append(f'<g opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, tempo, fim], discreto=True)
                     + s.texto(base, yy, txt, MONO, tam, t['texto2']) + '</g>')
            tempo += .14
        yy += lh
    # prompt final com cursor piscando
    o.append(f'<g opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, tempo, fim], discreto=True)
             + s.texto(x + 18, yy, prompt, MONO_MED, tam, t['destaque'])
             + f'<rect x="{x + 18 + medir(prompt + " ", MONO, tam):.1f}" y="{yy - 13}" width="{cw * .9:.1f}" height="16" '
               f'fill="{t["destaque"]}" class="cursor"/></g>')
    assert tempo < fim - 2, 'o terminal não cabe no ciclo'
    assert yy < y + h - 8, 'linhas passam do terminal'
    return ''.join(o)


def ti():
    t = TI
    W, H = 1200, 700
    s = Svg(W, H, 'TI: suporte e redes na Vip Tecnologia, de 2024 a 2026. Redes e cabeamento, infraestrutura, '
                  'suporte técnico, manutenção de computadores e eletrônica.', fundo=t['fundo'], borda=t['borda2'])
    s.defs.append(f'<pattern id="grade" width="24" height="24" patternUnits="userSpaceOnUse">'
                  f'<path d="M24 0H0V24" fill="none" stroke="{t["borda"]}" stroke-width=".6"/></pattern>'
                  f'<linearGradient id="varre" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["destaque"]}" '
                  f'stop-opacity="0"/><stop offset=".85" stop-color="{t["destaque"]}" stop-opacity=".06"/>'
                  f'<stop offset="1" stop-color="{t["destaque"]}" stop-opacity="0"/></linearGradient>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#grade)" opacity=".7"/>',
          f'<rect x="0" y="-120" width="{W}" height="120" fill="url(#varre)">'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {H + 120}" dur="7s" '
          f'repeatCount="indefinite"/></rect>')
    s.add('<g class="sobe" style="animation-delay:.1s">',
          s.texto(X0, 92, 'Vip Tecnologia · 2024 a 2026', MONO, 14, t['cinza']),
          s.texto(X0 - 2, 162, 'Suporte e', MONO_TIT, 54, t['texto'], espaco=-.045),
          s.linha(X0 - 2, 224, [('redes na ', MONO_TIT, t['texto']), ('Vip', MONO_TIT, t['destaque'])], 54, espaco=-.045),
          s.texto(X0 - 2, 286, 'Tecnologia', MONO_TIT, 54, t['destaque'], espaco=-.045),
          f'<rect x="{X0 + medir("Tecnologia", MONO_TIT, 54, -.045) + 10:.1f}" y="246" width="26" height="44" '
          f'fill="{t["destaque"]}" class="cursor"/>', '</g>')
    linhas = ([('comando', 'cat funcoes.txt')] + [('saida', f) for f in FUNCOES_TI]
              + [('comando', 'echo $PERIODO'), ('saida', '2024 a 2026'), ('comando', 'logout'),
                 ('saida', 'conexão encerrada. próxima parada: digivolution')])
    s.add('<g class="sobe" style="animation-delay:.25s">',
          terminal(s, X0, 330, 520, 318, t, linhas, 'lucas@vip:~$', 'lucas@vip: ~', 18), '</g>')
    esc_ = 500 / 520
    s.add(f'<g class="aparece" style="animation-delay:.3s"><g transform="translate(628 {350 - 392 * esc_ / 2 + 40:.1f}) '
          f'scale({esc_:.4f})">', rack(s, t), '</g></g>')
    s.salvar('ti.svg')


# ─── 4. Digivolution ─────────────────────────────────────────────────────────

def digivolution():
    t = DIGI
    W, H = 1200, 880
    s = Svg(W, H, 'Hoje, fundador da Digivolution. A gente cria e mantém sistemas de atendimento, gestão e automação '
                  'para pequenas e médias empresas: ProBarber Manager, chatz, Catálogo Plus, AUTOMAX + OTTO, GoLeads '
                  'e Healthy Ecom.', fundo=t['fundo'], borda=t['borda'])
    rnd = random.Random(7)
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        dur = rnd.uniform(3.4, 7.1)
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.6, 1.5):.2f}" '
              f'fill="{t["destaque2"] if rnd.random() < .75 else "#fff"}">'
              + anim('opacity', [.12, .85, .12], round(dur, 1), inicio=rnd.uniform(0, dur)) + '</circle>')
    s.defs.append(f'<radialGradient id="halo" cx="50%" cy="0%" r="70%"><stop offset="0" stop-color="{t["destaque"]}" '
                  f'stop-opacity=".16"/><stop offset="1" stop-color="{t["destaque"]}" stop-opacity="0"/></radialGradient>')
    s.add(f'<rect width="{W}" height="420" fill="url(#halo)"/>')
    s.add('<g class="aparece">', marcha(s, 600 - 2.5 * 60, 146, espaco=60, altura=86, cor=t['destaque']), '</g>')
    s.add('<g class="sobe" style="animation-delay:.2s">',
          s.texto(600, 238, 'Hoje, fundador da', OUTFIT, 66, t['texto'], ancora='middle', espaco=-.035),
          s.texto(600, 310, 'Digivolution.', OUTFIT, 66, t['destaque'], ancora='middle', espaco=-.035), '</g>')
    corpo, n = s.paragrafo(600, 362, 'A gente cria e mantém sistemas de atendimento, gestão e automação para pequenas '
                                     'e médias empresas. Eu fico em todas as etapas, da primeira conversa com o cliente '
                                     'até depois que o sistema está rodando.',
                           GROTESK, 19, t['texto2'], 760, 1.5, ancora='middle', max_linhas=3)
    s.add('<g class="sobe" style="animation-delay:.3s">', corpo, '</g>')

    gap, y0, h = 20, 362 + n * 28.5 + 34, 124
    w = (X1 - X0 - 2 * gap) / 3
    for k, (id_, nome, nicho, site) in enumerate(SISTEMAS):
        x = X0 + (k % 3) * (w + gap)
        y = y0 + (k // 3) * (h + gap)
        logo, _ = imagem_b64(os.path.join(AQUI, 'logos', f'{id_}.png'), 112, 'PNG')
        cid = s.novo_id('lg')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{x + 22:.1f}" y="{y + 22}" width="54" height="54" rx="13"/></clipPath>')
        s.add(f'<g class="sobe" style="animation-delay:{.35 + k * .07:.2f}s">',
              f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="16" fill="{t["cartao"]}" '
              f'stroke="{t["borda"]}" stroke-width="1.4"/>',
              cometa(round(x, 1), round(y, 1), round(w, 1), h, 16, 9, k * 1.5, t['destaque'], tam=70),
              f'<image href="{logo}" x="{x + 22:.1f}" y="{y + 22}" width="54" height="54" clip-path="url(#{cid})"/>',
              s.texto(x + 92, y + 46, nome, OUTFIT, 23, t['texto'], espaco=-.02),
              s.texto(x + 92, y + 70, nicho, MONO, 12.5, t['destaque']),
              s.texto(x + 22, y + 104, site, GROTESK, 13.5, t['cinza']),
              seta(x + 30 + medir(site, GROTESK, 13.5), y + 103, t['cinza'], 7, 1.4), '</g>')
    ys = y0 + 2 * h + gap + 46
    corpo, _ = s.paragrafo(600, ys, 'Os sistemas são em TypeScript, quase todos com Next.js, Prisma e PostgreSQL, e '
                                    'rodam em dois servidores que eu mesmo administro.',
                           GROTESK, 16, t['cinza'], 900, 1.5, ancora='middle', max_linhas=2)
    s.add(corpo)
    assert ys + 40 < H, ys
    s.salvar('digivolution.svg')


# ─── 5. Faculdade ────────────────────────────────────────────────────────────

def meio_somador(s, t, ox, oy):
    """O meio somador do site (viewBox 560x330), passando sozinho pelas quatro combinações."""
    passo = 2.2
    ciclo = passo * 4
    comb = [(0, 0), (0, 1), (1, 0), (1, 1)]
    tempos = [i * passo for i in range(4)] + [ciclo]
    d, tx, c = t['destaque'], t['texto'], t['cartao']

    def por_estado(f):
        v = [f(a, b) for a, b in comb]
        return anim_d(v + v[-1:])

    def anim_d(valores, attr='opacity'):
        return anim(attr, valores, ciclo, tempos, discreto=True)

    o = [f'<g transform="translate({ox} {oy})">']
    # cotas
    for dd, tx_, txt, anc in (('M226 26h96M226 20v12M322 20v12', (274, 16), 'XOR', 'middle'),
                              ('M538 96v138M532 96h12M532 234h12', (530, 170), '2 saídas', 'end'),
                              ('M226 306h96M226 300v12M322 300v12', (274, 326), 'AND', 'middle')):
        o.append(f'<path d="{dd}" fill="none" stroke="{t["cinza"]}" stroke-width="1"/>')
        o.append(s.texto(tx_[0], tx_[1], txt, MONO, 11, t['cinza'], ancora=anc))
    fios = [('M92 96H170V82H232', 'a'), ('M170 96V232H232', 'a'), ('M92 250H150V114H232', 'b'),
            ('M150 250V264H232', 'b'), ('M322 98H460', 's'), ('M312 248H460', 'c')]
    val = {'a': lambda a, b: a, 'b': lambda a, b: b, 's': lambda a, b: a ^ b, 'c': lambda a, b: a & b}
    for dd, q in fios:
        o.append(f'<path d="{dd}" fill="none" stroke="{tx}" stroke-width="2" stroke-linejoin="round"/>')
        o.append(f'<path d="{dd}" fill="none" stroke="{d}" stroke-width="3" stroke-linejoin="round" '
                 f'stroke-dasharray="10 6" opacity="0">{por_estado(val[q])}'
                 f'<animate attributeName="stroke-dashoffset" values="16;0" dur=".6s" repeatCount="indefinite"/></path>')
    for cx, cy, q in ((170, 96, 'a'), (150, 250, 'b')):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{tx}">'
                 + anim_d([d if val[q](a, b) else tx for a, b in comb] + [d if val[q](1, 1) else tx], 'fill')
                 + '</circle>')
    o.append(f'<path d="M226 72Q248 98 226 124" fill="{"none"}" stroke="{tx}" stroke-width="2.2"/>'
             f'<path d="M236 72Q290 72 322 98Q290 124 236 124Q258 98 236 72Z" fill="{t["fundo"]}" stroke="{tx}" '
             f'stroke-width="2.2"/>'
             f'<path d="M232 222H286A26 26 0 0 1 286 274H232Z" fill="{t["fundo"]}" stroke="{tx}" stroke-width="2.2"/>')
    for cy, q, rot in ((98, 's', 'soma'), (248, 'c', 'vai-um')):
        o.append(f'<circle cx="478" cy="{cy}" r="16" fill="{t["fundo"]}" stroke="{tx}" stroke-width="2">'
                 + anim_d([d if val[q](a, b) else t['fundo'] for a, b in comb] + [d], 'fill')
                 + anim_d([d if val[q](a, b) else tx for a, b in comb] + [d], 'stroke') + '</circle>')
        for bit in (0, 1):
            o.append(f'<g opacity="0">{por_estado(lambda a, b, q=q, bit=bit: 1 if val[q](a, b) == bit else 0)}'
                     + s.texto(478, cy + 4.5, str(bit), MONO_MED, 13, '#ffffff' if bit else tx, ancora='middle')
                     + '</g>')
        o.append(s.texto(478, cy + 36, rot, MONO, 11, t['texto2'], ancora='middle'))
    for q, y in (('a', 96), ('b', 250)):
        o.append(f'<rect x="30" y="{y - 20}" width="62" height="40" rx="20" fill="{c}" stroke="{tx}" stroke-width="2">'
                 + anim_d([d if val[q](a, b) else c for a, b in comb] + [d], 'fill')
                 + anim_d([d if val[q](a, b) else tx for a, b in comb] + [d], 'stroke') + '</rect>')
        o.append(f'<circle cx="50" cy="{y}" r="14" fill="#ffffff" stroke="{tx}" stroke-width="1.5">'
                 + anim_d([72 if val[q](a, b) else 50 for a, b in comb] + [72], 'cx') + '</circle>')
        o.append(s.texto(14, y + 6, q.upper(), BRICOLAGE, 19, tx, ancora='middle'))
    o.append('</g>')

    # tabela-verdade com a linha atual marcada
    tx0, ty0, cw, rh = ox + 40, oy + 372, 66, 28
    cols = ['A', 'B', 'soma', 'vai-um']
    o.append(f'<rect x="{tx0}" y="{ty0}" width="{cw * 4}" height="{rh * 5}" fill="#ffffff" stroke="{tx}" stroke-width="1.5"/>')
    o.append(f'<rect x="{tx0}" y="{ty0 + rh}" width="{cw * 4}" height="{rh}" fill="{d}">'
             + anim_d([ty0 + rh * (i + 1) for i in range(4)] + [ty0 + rh * 4], 'y') + '</rect>')
    for j, col in enumerate(cols):
        o.append(s.texto(tx0 + cw * j + cw / 2, ty0 + 19, col, MONO, 12, t['cinza'], ancora='middle'))
    for i, (a, b) in enumerate(comb):
        yy = ty0 + rh * (i + 1)
        o.append(f'<path d="M{tx0} {yy}h{cw * 4}" stroke="{t["borda2"]}"/>')
        for j, v in enumerate((a, b, a ^ b, a & b)):
            for cor, vis in ((tx, [0 if k == i else 1 for k in range(4)]), ('#ffffff', [1 if k == i else 0 for k in range(4)])):
                o.append(f'<g>{anim_d(vis + vis[-1:])}'
                         + s.texto(tx0 + cw * j + cw / 2, yy + 19, str(v), MONO_MED, 13, cor, ancora='middle') + '</g>')
    for j in range(1, 4):
        o.append(f'<path d="M{tx0 + cw * j} {ty0}v{rh * 5}" stroke="{t["borda2"]}"/>')
    corpo, _ = s.paragrafo(tx0 + cw * 4 + 28, ty0 + 18, 'Um meio somador soma dois bits. É uma das primeiras peças de '
                                                        'um processador, e passa aqui pelas quatro combinações de A e B.',
                           SANS, 15, t['texto2'], 210, 1.5, max_linhas=6)
    o.append(corpo)
    return ''.join(o)


def faculdade():
    t = FACULDADE
    W, H = 1200, 760
    s = Svg(W, H, 'Faculdade: estou cursando Engenharia da Computação, junto com o trabalho na Digivolution.',
            fundo=t['fundo'], borda=t['borda2'])
    s.defs.append(f'<pattern id="mm" width="12" height="12" patternUnits="userSpaceOnUse">'
                  f'<path d="M12 0H0V12" fill="none" stroke="{t["borda"]}" stroke-width=".5"/></pattern>'
                  f'<pattern id="cm" width="60" height="60" patternUnits="userSpaceOnUse">'
                  f'<path d="M60 0H0V60" fill="none" stroke="{t["borda2"]}" stroke-width=".7"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#mm)" opacity=".55"/>',
          f'<rect width="{W}" height="{H}" fill="url(#cm)" opacity=".45"/>')
    # moldura da prancha
    m = 30
    s.add(f'<rect x="{m}" y="{m}" width="{W - 2 * m}" height="{H - 2 * m}" fill="none" stroke="{t["texto"]}" '
          f'stroke-width="1.6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
          f'<animate attributeName="stroke-dashoffset" values="1;0" dur="2.2s" fill="freeze"/></rect>',
          f'<rect x="{m + 7}" y="{m + 7}" width="{W - 2 * m - 14}" height="{H - 2 * m - 14}" fill="none" '
          f'stroke="{t["texto"]}" stroke-width=".6" opacity=".7"/>')
    for cx, cy, sx, sy in ((14, 14, 1, 1), (W - 14, 14, -1, 1), (14, H - 14, 1, -1), (W - 14, H - 14, -1, -1)):
        s.add(f'<path d="M{cx} {cy + sy * 22}V{cy}H{cx + sx * 22}" fill="none" stroke="{t["destaque"]}" stroke-width="2"/>')

    x = 92
    s.add('<g class="sobe" style="animation-delay:.15s">', s.texto(x, 142, 'Estudando agora', MONO, 14, t['cinza']))
    for i, (txt, cor) in enumerate((('Estou', t['texto']), ('cursando', t['texto']), ('Engenharia da', t['destaque']))):
        s.add(s.texto(x - 3, 218 + i * 64, txt, BRICOLAGE, 66, cor, espaco=-.04))
    s.add(s.linha(x - 3, 410, [('Computação', BRICOLAGE, t['destaque']), ('.', BRICOLAGE, t['texto'])], 66, espaco=-.04),
          '</g>')
    s.add('<g class="sobe" style="animation-delay:.3s">',
          s.texto(x, 462, 'Faço o curso junto com o trabalho na Digivolution.', SANS, 18, t['texto2']), '</g>')
    # legenda (o carimbo da folha)
    linhas = [('Aluno', 'Lucas Araújo'), ('Curso', 'Engenharia da Computação'), ('Situação', 'cursando'),
              ('Folha', f'4 de {len(CAPITULOS)}')]
    ly, rh, wk, wl = 530, 34, 104, 424
    s.add('<g class="sobe" style="animation-delay:.45s">',
          f'<rect x="{x}" y="{ly}" width="{wl}" height="{rh * len(linhas)}" fill="#ffffff" stroke="{t["texto"]}" '
          f'stroke-width="1.6"/>', f'<path d="M{x + wk} {ly}v{rh * len(linhas)}" stroke="{t["texto"]}" stroke-width=".8"/>')
    for i, (k, v) in enumerate(linhas):
        yy = ly + rh * i
        if i:
            s.add(f'<path d="M{x} {yy}h{wl}" stroke="{t["texto"]}" stroke-width=".8" opacity=".6"/>')
        s.add(s.texto(x + 14, yy + 22, k, MONO, 12, t['cinza']), s.texto(x + wk + 14, yy + 22.5, v, SANS_MED, 15, t['texto']))
    s.add('</g>')
    s.add('<g class="aparece" style="animation-delay:.35s">', meio_somador(s, t, 600, 96), '</g>')
    s.salvar('faculdade.svg')


# ─── 6. Projetos pessoais ────────────────────────────────────────────────────

def janela(s, x, y, w, h, t, href, img_h):
    """Print do projeto numa janela de navegador."""
    cid = s.novo_id('jan')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y + 30}" width="{w}" height="{h - 30}" rx="0"/></clipPath>'
                  f'<linearGradient id="{cid}b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                  f'</linearGradient>')
    o = [f'<rect x="{x - 1}" y="{y - 1}" width="{w + 2}" height="{h + 2}" rx="12" fill="{t["cartao2"]}" '
         f'stroke="{t["borda2"]}" stroke-width="1.4"/>']
    o += [f'<circle cx="{x + 18 + i * 14}" cy="{y + 15}" r="4.2" fill="{t["borda2"]}"/>' for i in range(3)]
    o.append(f'<g clip-path="url(#{cid})"><image href="{href}" x="{x}" y="{y + 30}" width="{w}" height="{img_h:.1f}"/>'
             f'<rect x="{x - 260}" y="{y + 30}" width="200" height="{h}" fill="url(#{cid}b)" transform="skewX(-14)">'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;{w + 600} 0;{w + 600} 0" '
             f'keyTimes="0;.35;1" dur="9s" repeatCount="indefinite" additive="sum"/></rect></g>')
    return ''.join(o)


def velas(s, x, y, w, h, t):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
         f'stroke-width="1.4"/>']
    # selo "sem acesso público" com cadeado
    sw = medir('sem acesso público', MONO, 12) + 40
    o.append(f'<rect x="{x + w - sw - 16:.1f}" y="{y + 16}" width="{sw:.1f}" height="26" rx="13" fill="none" '
             f'stroke="{t["borda2"]}"/>'
             f'<path d="M{x + w - sw:.1f} {y + 32}h9v-6h-9z M{x + w - sw + 1.5:.1f} {y + 26}v-2.5a3 3 0 0 1 6 0v2.5" '
             f'fill="none" stroke="{t["cinza"]}" stroke-width="1.3"/>')
    o.append(s.texto(x + w - sw + 16, y + 33.5, 'sem acesso público', MONO, 12, t['cinza']))
    dados = [(40, 52, 30, 60), (52, 46, 40, 58), (46, 58, 42, 64), (58, 55, 50, 66), (55, 66, 52, 72), (66, 62, 58, 70),
             (62, 74, 60, 80), (74, 70, 66, 78), (70, 82, 68, 88), (82, 79, 74, 86), (79, 90, 76, 96), (90, 98, 86, 104),
             (98, 94, 90, 102), (94, 104, 92, 110)]
    gx, gy, gw, gh = x + 30, y + 60, w - 60, h - 84
    for g in (30, 60, 90):
        yy = gy + gh - g / 115 * gh
        o.append(f'<line x1="{gx}" x2="{gx + gw}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{t["borda"]}" stroke-dasharray="2 3"/>')
    ciclo = 9
    passo = gw / len(dados)
    for i, (a, f, mn, mx) in enumerate(dados):
        cx = gx + passo * (i + .5)
        Y = lambda v: gy + gh - v / 115 * gh   # noqa: E731
        sobe = f >= a
        cor = t['destaque'] if sobe else t['cinza']
        t0 = .3 + i * .16
        topo, alt = Y(max(a, f)), max(2.5, abs(Y(a) - Y(f)))
        o.append(f'<g opacity="0">' + anim('opacity', [0, 0, 1, 1, 0], ciclo, [0, t0, t0 + .2, ciclo - .6, ciclo])
                 + f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{Y(mx):.1f}" y2="{Y(mn):.1f}" stroke="{cor}" stroke-width="1.4"/>'
                 + f'<rect x="{cx - 5.5:.1f}" y="{topo:.1f}" width="11" height="{alt:.1f}" rx="1.2" fill="{cor}"/></g>')
    return ''.join(o)


def projetos():
    t = LUCAS
    W = 1200
    s = Svg(W, 1, '')
    blocos = []
    y = 272
    for k, p in enumerate(PESSOAIS):
        esquerda = k % 2 == 0
        wx = X0 if esquerda else X1 - 520
        tx = X1 - 470 if esquerda else X0
        if p['id'] == 'investidor':
            vis = velas(s, wx, y, 520, 300, t)
            h = 300
        else:
            img, (iw, ih) = imagem_b64(os.path.join(IMAGENS, f'{p["id"]}.webp'), 1040)
            h = min(330, 30 + 520 * ih / iw)
            vis = janela(s, wx, y, 520, h, t, img, 520 * ih / iw)
        corpo, n = s.paragrafo(tx, y + h / 2 + 18, p['texto'], SANS, 17.5, t['texto2'], 460, 1.55, max_linhas=3)
        txt = [s.texto(tx, y + h / 2 - 62, p['tipo'], MONO, 13, t['destaque']),
               s.texto(tx - 2, y + h / 2 - 16, p['nome'], SERIF_PEQ, 44, t['texto'], espaco=-.02), corpo]
        if p['site']:
            ys = y + h / 2 + 18 + n * 27 + 26
            lw = medir(p['site'], MONO, 14)
            txt += [s.texto(tx, ys, p['site'], MONO, 14, t['texto']),
                    f'<rect x="{tx}" y="{ys + 7}" width="{lw:.1f}" height="1.3" fill="{t["destaque"]}">'
                    + anim('width', [f'{lw * .25:.1f}', f'{lw:.1f}', f'{lw * .25:.1f}'], 4 + k) + '</rect>',
                    seta(tx + lw + 10, ys + 1, t['destaque'], 8, 1.5)]
        blocos.append(f'<g class="sobe" style="animation-delay:{.25 + k * .15:.2f}s">{vis}{"".join(txt)}</g>')
        y += h + 70
    H = int(y)
    s.h = H
    s.titulo = ('Projetos pessoais: Gambito Eterno, um xadrez com cartas no estilo roguelike; InnoByte Shop, minha '
                'loja de tecnologia; e Investidor, um assistente da bolsa com vários modelos de IA, de uso só meu.')
    s.defs.append(f'<clipPath id="moldura"><rect width="{W}" height="{H}" rx="26"/></clipPath>')
    s.corpo.insert(0, f'<rect width="{W}" height="{H}" rx="26" fill="{t["fundo"]}"/>')
    s.borda = (26, t['borda'])
    rnd = random.Random(23)
    s.add(faiscas(rnd, 40, 0, 0, W, H, t['destaque']))
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'Por conta própria', MONO, 14, t['cinza']),
          s.linha(X0 - 3, 166, [('Projetos ', SERIF, t['texto']), ('pessoais', SERIF_IT, t['destaque'])], 70, espaco=-.025),
          '</g>')
    corpo, _ = s.paragrafo(X0, 210, 'Coisas que eu faço fora da Digivolution, pra testar uma ideia nova ou porque eu '
                                    'mesmo queria usar.', SANS, 18, t['texto2'], 620, 1.5, max_linhas=2)
    s.add(corpo, *blocos)
    s.salvar('projetos.svg')


# ─── 7. Fora do trabalho ─────────────────────────────────────────────────────

ICONES = {
    'jogo': '<path d="M6 11h4M8 9v4M15 12h.01M18 10h.01"/><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16'
            'a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.41.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 '
            '3-3c0-1.55-.6-6.58-.69-7.26A4 4 0 0 0 17.32 5z"/>',
    'tv': '<rect width="20" height="15" x="2" y="7" rx="2"/><path d="M17 2l-5 5-5-5"/>',
    'filme': '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9'
             'M12.4 3.4l3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    'musica': '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    'livro': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    'servidor': '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/>'
                '<path d="M6 6h.01M6 18h.01"/>',
}


def faixa(s, y, palavras, fonte, tam, cor, vel, contorno=False, sentido=-1):
    sep = '   ·   '
    texto = sep.join(palavras) + sep
    L = medir(texto, fonte, tam, -.02)
    attrs = (f'fill="none" stroke="{cor}" stroke-width="1.1"' if contorno else f'fill="{cor}"')
    fam = s._familia(fonte)
    s.usado.setdefault(fonte, set()).update(texto)
    linha = (f'<text xml:space="preserve" y="{y}" font-family="{fam}" font-size="{tam}" letter-spacing="{-.02 * tam:.2f}" {attrs}>'
             f'<tspan x="0">{texto}</tspan><tspan x="{L:.1f}">{texto}</tspan></text>')
    ida, volta = (f'0 0', f'{-L:.1f} 0') if sentido < 0 else (f'{-L:.1f} 0', '0 0')
    return (f'<g><animateTransform attributeName="transform" type="translate" values="{ida};{volta}" '
            f'dur="{L / vel:.1f}s" repeatCount="indefinite"/>{linha}</g>')


def fora():
    t = LUCAS
    W, H = 1200, 640
    s = Svg(W, H, 'Fora do trabalho: jogos (RPG, soulslike), anime e mangá, filmes (ficção científica, filmes da A24, '
                  'thriller), música (rock, MPB, trilha de jogo), leitura (livros, podcast de negócios) e homelab.',
            fundo=t['fundo'], borda=t['borda'])
    s.add('<g class="sobe" style="animation-delay:.1s">',
          s.texto(X0, 92, 'Quando não estou programando', MONO, 14, t['cinza']),
          s.linha(X0 - 3, 166, [('Fora do ', SERIF, t['texto']), ('trabalho', SERIF_IT, t['destaque'])], 70, espaco=-.025),
          '</g>')
    corpo, _ = s.paragrafo(820, 128, 'O que eu jogo, assisto, leio e escuto.', SANS, 18, t['texto2'], 300, 1.5)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')
    gap, y, h = 14, 214, 136
    w = (X1 - X0 - gap * 5) / 6
    for k, (cat, itens, ic) in enumerate(GOSTOS):
        x = X0 + k * (w + gap)
        s.add(f'<g class="sobe" style="animation-delay:{.25 + k * .07:.2f}s">',
              f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="14" fill="{t["cartao"]}" stroke="{t["borda"]}" '
              f'stroke-width="1.3"/>',
              cometa(round(x, 1), y, round(w, 1), h, 14, 8, k * 1.3, t['destaque'], tam=55, opacidade=.7),
              f'<g transform="translate({x + 18:.1f} {y + 20}) scale(1.05)" fill="none" stroke="{t["destaque"]}" '
              f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONES[ic]}</g>',
              s.texto(x + 18, y + 84, cat, SERIF_PEQ_IT, 19.5, t['texto'], espaco=-.01))
        for i, l in enumerate(quebrar(itens, SANS, 13.5, w - 34)):
            s.add(s.texto(x + 18, y + 106 + i * 18, l, SANS, 13.5, t['cinza']))
        s.add('</g>')
    s.add(faixa(s, 470, FAIXA_GOSTOS[:7], SERIF, 76, t['texto'], 38),
          faixa(s, 574, FAIXA_GOSTOS[7:] + FAIXA_GOSTOS[:2], SERIF_IT, 70, t['borda2'], 30, contorno=True, sentido=1))
    s.defs.append(f'<linearGradient id="borda-esq" x1="0" x2="1"><stop offset="0" stop-color="{t["fundo"]}"/>'
                  f'<stop offset="1" stop-color="{t["fundo"]}" stop-opacity="0"/></linearGradient>'
                  f'<linearGradient id="borda-dir" x1="1" x2="0"><stop offset="0" stop-color="{t["fundo"]}"/>'
                  f'<stop offset="1" stop-color="{t["fundo"]}" stop-opacity="0"/></linearGradient>')
    s.add(f'<rect x="0" y="380" width="120" height="240" fill="url(#borda-esq)"/>',
          f'<rect x="{W - 120}" y="380" width="120" height="240" fill="url(#borda-dir)"/>')
    s.salvar('fora.svg')


# ─── 8. Contato ──────────────────────────────────────────────────────────────

def contato():
    t = LUCAS
    W, H = 1200, 500
    s = Svg(W, H, 'Quer conversar? Me chama no LinkedIn ou por e-mail: lucas@digivols.com.br. Eu mesmo respondo.',
            fundo=t['fundo'], borda=t['borda'])
    rnd = random.Random(31)
    s.add(faiscas(rnd, 40, 0, 0, W, H, t['destaque']))
    s.add('<g class="sobe" style="animation-delay:.1s">',
          s.linha(X0 - 4, 168, [('Quer ', SERIF, t['texto']), ('conversar', SERIF_IT, t['destaque']),
                                ('?', SERIF, t['texto'], -6)], 88, espaco=-.025), '</g>')
    corpo, _ = s.paragrafo(X0, 222, 'Sobre trabalho, sobre um sistema ou pra chamar pra uma partida. Me chama no '
                                    'LinkedIn ou por e-mail, os links estão aqui embaixo. Eu mesmo respondo.',
                           SANS, 19, t['texto2'], 600, 1.55, max_linhas=3)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')
    email = 'lucas@digivols.com.br'
    lw = medir(email, F('fraunces', wght=500, opsz=72), 44)
    s.add('<g class="sobe" style="animation-delay:.3s">',
          s.texto(X0, 360, email, F('fraunces', wght=500, opsz=72), 44, t['destaque']),
          f'<rect x="{X0}" y="374" width="{lw:.1f}" height="1.5" fill="{t["destaque"]}" opacity=".6"/>', '</g>')
    ass, _ = assinatura(s, 836, 64, 290, t['destaque'], peso='fina', ciclo=11, escrita=2.8, atraso=.6)
    s.add(ass)
    # uma cor por etapa
    cores = [LUCAS['destaque'], INDUSTRIA['destaque'], TI['destaque'], DIGI['destaque'], FACULDADE['destaque'],
             LUCAS['destaque']]
    sw = (X1 - X0) / len(cores)
    for k, c in enumerate(cores):
        s.add(f'<rect x="{X0 + k * sw:.1f}" y="420" width="0" height="6" fill="{c}">'
              + anim('width', [0, 0, f'{sw:.1f}', f'{sw:.1f}'], 8, [0, .4 + k * .25, .9 + k * .25, 8])
              .replace('repeatCount="indefinite"', 'fill="freeze"') + '</rect>')
    s.add(s.texto(X0, 456, 'Cada cor é uma etapa.', MONO, 13, t['cinza']),
          s.texto(X1, 456, 'lucasaraujo-dev.com', MONO, 13, t['cinza'], ancora='end'))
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
