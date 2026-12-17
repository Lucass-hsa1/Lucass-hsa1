"""Versões de celular das artes (assets/*-cel.svg): 640 de largura e letra grande.

No celular o README tem uns 330 px de largura, então a arte de 1200 fica com letra de 4 px. O README troca pela versão
daqui com <picture media="(max-width: 600px)">. Mesmos fatos e temas de gerar.py; ao mudar um texto lá, conferir aqui.
"""
import os
import random

import gerar as g
from andar import marcha
from base import AQUI, F, Svg, assinatura, faiscas, imagem_b64, medir
from nome import arcade

W, M = 640, 40
L = W - 2 * M


def _grupo(corpo, atraso=.2):
    return f'<g class="sobe" style="animation-delay:{atraso:.2f}s">{corpo}</g>'


def topo():
    t = g.LUCAS
    H = 1130
    s = Svg(W, H, 'Lucas Araújo. Desenvolvedor full stack e DevOps, fundador da Digivolution.', fundo=t['fundo'],
            borda=t['borda'])
    s.add(faiscas(random.Random(11), 40, 0, 0, W, H, t['destaque']))
    ass, _ = assinatura(s, M - 4, 36, 84, t['destaque'], ciclo=11, atraso=.3)
    s.add(ass, s.texto(W - M, 92, 'Minas Gerais', g.MONO, 24, t['cinza'], ancora='end'))
    s.add(f'<g transform="translate({M - 67 * 1.1:.1f} {-40}) scale(1.1)">{arcade(s, t)}</g>')
    s.add(_grupo(s.texto(M - 1, 494, 'Desenvolvedor', g.OUTFIT, 52, t['destaque'], espaco=-.02)
                 + s.texto(M - 1, 550, 'full stack e DevOps', g.OUTFIT, 52, t['destaque'], espaco=-.02)
                 + s.texto(M, 604, 'Especialidade em IA aplicada', g.SANS, 30, t['texto2'])
                 + s.texto(M, 642, 'e generativa', g.SANS, 30, t['texto2']), .4))
    # os mesmos blocos do terminal, com rótulo e valor em letra grande
    y = 682
    blocos = [
        ('trabalho atual', [('empresa', 'Digivolution (fundador)'), ('cargo', 'dev full stack e DevOps'),
                            ('clientes', 'de pequeno a grande porte')]),
        ('principais stacks', [('linguagens', 'TypeScript · Python · SQL'), ('front', 'Next.js · React'),
                               ('back', 'Node.js · Prisma'), ('dados', 'PostgreSQL · Redis'),
                               ('ia', 'agentes · RAG · voz'), ('infra', 'Docker · Linux · CI/CD')]),
        ('formação', [('curso', 'Engenharia da Computação')]),
        ('github', [('atividade', f'{g.total_redondo()} contribuições'), ('projetos', f'{g.repositorios()} repositórios privados'),
                    ('código', f'{g.linhas_de_codigo()} de linhas')]),
    ]
    yy, corpo = y + 6, []
    for titulo, itens in blocos:
        yy += 42
        corpo.append(s.texto(M + 22, yy, titulo, g.MONO_MED, 23, g.DIGI['destaque']))
        corpo.append(f'<path d="M{M + 36 + medir(titulo, g.MONO_MED, 23):.0f} {yy - 7}H{W - M - 22}" stroke="{t["borda2"]}"/>')
        for rot, valor in itens:
            yy += 36
            assert M + 172 + medir(valor, g.MONO, 23) <= W - M - 12, valor
            corpo += [s.texto(M + 22, yy, rot, g.MONO_MED, 23, t['destaque']),
                      s.texto(M + 172, yy, valor, g.MONO, 23, t['texto2'])]
        yy += 12
    cc, cod, opr, cf, coo, gh, pw = g.FERRAMENTAS
    s.add(f'<rect x="{M}" y="{y}" width="{L}" height="{yy + 14 - y}" rx="16" fill="{t["cartao"]}" stroke="{t["borda2"]}"/>',
          *corpo)
    yy += 14
    for titulo, filas in (('Algumas APIs que integro', (g.APIS[:2], g.APIS[2:4], g.APIS[4:])),
                          ('Algumas ferramentas do dia a dia', ([cc, gh], [opr, cf], [cod, coo, pw]))):
        yy += 54
        s.add(s.texto(M, yy, titulo, g.SANS, 26, t['cinza']))
        yy += 18
        for fila in filas:
            s.add(g.etiquetas(s, M, yy, L, t, fila, h=62, gap=12, tam=23, q=42))
            yy += 74
    s.h = H = yy + 24
    s.ajustar_altura()
    s.salvar('topo-cel.svg')


def digivolution():
    t = g.DIGI
    H = 1790
    s = Svg(W, H, 'Hoje, fundador da Digivolution, desde fevereiro de 2026.', fundo=t['fundo'], borda=t['borda'])
    s.add(_grupo(s.texto(M, 76, 'Hoje', g.MONO, 24, t['cinza']) + s.texto(M - 3, 150, 'Fundador da', g.OUTFIT, 72, t['texto'],
                                                                         espaco=-.035)
                 + s.texto(M - 3, 226, 'Digivolution.', g.OUTFIT, 72, t['destaque'], espaco=-.035)))
    corpo, n = s.paragrafo(M, 286, 'Desde fevereiro de 2026, faço sistemas para empresas de pequeno a grande porte e fico '
                                   'em todas as etapas, da primeira conversa com o cliente até depois que o sistema está '
                                   'rodando.', g.GROTESK, 28, t['texto2'], L, 1.42, max_linhas=7)
    s.add(_grupo(corpo, .3))
    y = 286 + n * 40 + 120
    s.add(marcha(s, W / 2 - 2.5 * 92, y, espaco=92, altura=124, cor=t['destaque']))
    y += 50
    s.add(f'<rect x="{M}" y="{y}" width="{L}" height="400" rx="18" fill="{t["cartao"]}" stroke="{t["borda"]}"/>',
          s.texto(M + 28, y + 52, 'último ano no GitHub', g.MONO, 24, t['cinza']),
          s.texto(M + 26, y + 130, g.total_redondo(), g.OUTFIT, 80, t['destaque'], espaco=-.03),
          s.texto(M + 28, y + 170, 'contribuições', g.GROTESK_MED, 28, t['texto']))
    barras, _ = g.cidade(s, 36, 100, t)
    s.add(f'<g transform="translate({M + 14} {y + 160}) scale(.82)">{barras}</g>')
    y += 400 + 50
    s.add(s.texto(M, y, 'no ar, feitos e mantidos por mim', g.MONO, 24, t['cinza']))
    y += 24
    for k, (id_, nome, _, _, numero) in enumerate(g.SISTEMAS):
        yy = y + k * 108
        logo, _ = imagem_b64(os.path.join(AQUI, 'logos', f'{id_}.png'), 120, 'PNG')
        cid = s.novo_id('lg')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{M + 20}" y="{yy + 18}" width="60" height="60" rx="14"/></clipPath>')
        s.add(_grupo(f'<rect x="{M}" y="{yy}" width="{L}" height="96" rx="16" fill="{t["cartao"]}" stroke="{t["borda"]}"/>'
                     f'<image href="{logo}" x="{M + 20}" y="{yy + 18}" width="60" height="60" clip-path="url(#{cid})"/>'
                     + s.texto(M + 102, yy + 42, nome, g.OUTFIT, 29, t['texto'], espaco=-.01)
                     + s.texto(M + 102, yy + 76, numero, g.GROTESK_MED, 25, t['destaque']), .2 + k * .06))
    assert yy + 96 < H - 20, yy
    s.h = yy + 96 + 40
    s.ajustar_altura()
    s.salvar('digivolution-cel.svg')


def crachas():
    t = g.INDUSTRIA
    linha, e = 478, 1.12
    H = 3 * linha + 90
    s = Svg(W, H, 'De onde eu vim: SENAI, Grupo Bauminas, Vip Tecnologia e Digivolution.', fundo=t['fundo'],
            borda=t['borda2'])
    s.add(s.texto(M, 70, 'De onde eu vim', g.MONO, 24, t['cinza']))
    for lin in range(3):
        yt = 120 + lin * linha
        s.add(f'<rect x="{M}" y="{yt - 7}" width="{L}" height="14" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
              f'stroke-width="1.6"/>', g.parafusos(M, yt - 7, L, 14, t['texto'], 2.4, 7))
        for k in range(lin * 2, min(lin * 2 + 2, 5)):
            gx = 320 if k == 4 else (170 if k % 2 == 0 else 470)
            peca = (g.cracha(s, gx, yt, k, *g.CRACHAS[k], t) if k < 4 else g.cracha_digivolution(s, gx, yt, k, t))
            s.add(f'<circle cx="{gx}" cy="{yt}" r="5" fill="{t["fundo"]}" stroke="{t["texto"]}" stroke-width="2"/>',
                  _grupo(f'<g transform="translate({gx} {yt}) scale({e}) translate({-gx} {-yt})">{peca}</g>', .2 + k * .12))
    s.salvar('crachas-cel.svg')


def projetos():
    t = g.LUCAS
    s = Svg(W, 2000, 'Projetos pessoais: Gambito Eterno, InnoByte Shop, Investidor e Projetor.', fundo=t['fundo'],
            borda=t['borda'])
    s.add(_grupo(s.texto(M, 76, 'Por conta própria', g.MONO, 24, t['cinza'])
                 + s.linha(M - 3, 150, [('Projetos ', g.SERIF, t['texto']), ('pessoais', g.SERIF_IT, t['destaque'])], 68,
                           espaco=-.025)))
    y = 190
    for k, p in enumerate([*g.PESSOAIS, g.PROJETOR]):
        corpo, n = s.paragrafo(M + 26, y + 98, p['texto'], g.SANS, 27, t['texto2'], L - 52, 1.4, max_linhas=8)
        h = 98 + n * 38 + 92
        tw = medir(p['tipo'], g.MONO, 20) + 26
        s.add(_grupo(f'<rect x="{M}" y="{y}" width="{L}" height="{h}" rx="18" fill="{t["cartao"]}" stroke="{t["borda"]}"/>'
                     + s.texto(M + 26, y + 52, p['nome'], g.SANS_FORTE, 33, t['texto'])
                     + f'<rect x="{W - M - 22 - tw:.1f}" y="{y + 24}" width="{tw:.1f}" height="36" rx="18" fill="none" '
                       f'stroke="{t["destaque"]}" stroke-width="1.5"/>'
                     + s.texto(W - M - 22 - tw / 2, y + 49, p['tipo'], g.MONO, 20, t['destaque'], ancora='middle') + corpo
                     + s.texto(M + 26, y + h - 62, p['stack'], g.MONO, 22, t['destaque2'])
                     + s.texto(M + 26, y + h - 26, p['site'] or 'sem acesso público', g.MONO, 22, t['cinza']),
                     .2 + k * .1))
        y += h + 22
    s.h = y + 18
    s.ajustar_altura()
    s.salvar('projetos-cel.svg')


def faculdade():
    t = g.FACULDADE
    H = 830
    s = Svg(W, H, 'Engenharia da Computação na Unifran, com conclusão prevista para 2027.', fundo=t['fundo'],
            borda=t['borda2'])
    s.add(f'<rect x="20" y="20" width="{W - 40}" height="{H - 40}" fill="none" stroke="{t["texto"]}" stroke-width="1.6"/>',
          _grupo(s.texto(M + 8, 92, 'Em paralelo com o trabalho', g.MONO, 24, t['cinza'])
                 + s.texto(M + 5, 176, 'Engenharia', g.BRICOLAGE, 70, t['destaque'], espaco=-.04)
                 + s.linha(M + 5, 252, [('da Computação', g.BRICOLAGE, t['destaque']), ('.', g.BRICOLAGE, t['texto'])], 70,
                           espaco=-.04)
                 + s.texto(M + 8, 316, 'Bacharelado na Unifran, com', g.SANS, 30, t['texto2'])
                 + s.texto(M + 8, 356, 'conclusão prevista para 2027.', g.SANS, 30, t['texto2'])))
    e = (L - 16) / 402
    s.add(f'<g transform="translate({M + 8} 408) scale({e:.4f})">')
    g.contador(s, 0, 0, t)
    s.add('</g>')
    s.salvar('faculdade-cel.svg')


def contato():
    t = g.LUCAS
    s = Svg(W, 600, 'Me chama pra conversar: lucas@digivols.com.br.', fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(31), 30, 0, 0, W, 600, t['destaque']))
    _, larg = assinatura(s, 0, 0, 1, t['destaque'])   # só pra medir a proporção
    s.defs.pop()
    ass, _ = assinatura(s, W / 2 - 190 * larg / 2, 40, 190, t['destaque'], peso='fina', ciclo=11, escrita=2.8, atraso=.5)
    s.add(ass, _grupo(s.texto(W / 2, 322, 'Me chama', g.SERIF, 66, t['texto'], ancora='middle', espaco=-.025)
                      + s.linha(W / 2, 392, [('pra ', g.SERIF, t['texto']), ('conversar', g.SERIF_IT, t['destaque']),
                                             ('.', g.SERIF, t['texto'])], 66, ancora='middle', espaco=-.025)))
    s.add(s.texto(W / 2, 446, 'Uma vaga, um projeto ou um sistema', g.SANS, 28, t['texto2'], ancora='middle'),
          s.texto(W / 2, 482, 'pra sua empresa.', g.SANS, 28, t['texto2'], ancora='middle'),
          s.texto(W / 2, 552, 'lucas@digivols.com.br', F('fraunces', wght=500, opsz=72), 46, t['destaque'], ancora='middle'))
    s.salvar('contato-cel.svg')


def botoes():
    """No celular os quatro botões dividem a linha (uns 80 px cada): ícone em cima, nome grande embaixo."""
    t = g.LUCAS
    for c in g.CONTATOS:
        s = Svg(290, 200, c['rotulo'], fundo=t['cartao'], raio=34, borda=t['borda'])
        s.add(f'<g transform="translate(145 72) scale(2.7) translate(-12 -12)">{g.icone(c["icone"], 0, 0, t["destaque"])}</g>',
              s.texto(145, 164, c['rotulo'], g.SANS_FORTE, 44, t['texto'], ancora='middle'))
        s.salvar(f'botao-{c["id"]}-cel.svg')


def todas():
    for f in (topo, digivolution, crachas, projetos, faculdade, contato, botoes):
        f()
