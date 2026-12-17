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
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I não põe a pasta do script no caminho

from andar import marcha  # noqa: E402
from nome import arcade  # noqa: E402
from base import AQUI, SAIDA, F, Svg, assinatura, cometa, faiscas, imagem_b64, medir, seta  # noqa: E402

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
SANS = F('figtree', wght=400)
PLACA = F('archivo', wght=820, wdth=118)    # letreiro dos crachás
ARCHIVO = F('archivo', wght=400, wdth=100)
ARCHIVO_MED = F('archivo', wght=600, wdth=100)
SANS_FORTE = F('figtree', wght=600)
MONO = F('mono', wght=400)
MONO_MED = F('mono', wght=500)
OUTFIT = F('outfit', wght=600)
GROTESK = F('grotesk', wght=400)
GROTESK_MED = F('grotesk', wght=500)
BRICOLAGE = F('bricolage', wght=720)


# ─── Conteúdo (os mesmos fatos do site, lib/content.ts) ──────────────────────

# Números contados nos bancos em 17/12/2026, sem conta demo nem histórico importado (no AUTOMAX, pedidos vindos do ERP).
SISTEMAS = [
    ('probarber', 'ProBarber Manager', 'Barbearias', 'probarbermanager.com.br', '+2 mil agendamentos'),
    ('chatz', 'chatz', 'Atendimento', 'ochatz.com.br', '+105 mil mensagens'),
    ('catalogo', 'Catálogo Plus', 'Lojas e distribuidores', 'seucatalogoplus.com.br', '+19 mil produtos cadastrados'),
    ('automax', 'AUTOMAX + OTTO', 'Automação', 'oautomax.com.br', '+108 mil ações automatizadas'),
    ('goleads', 'GoLeads', 'Prospecção', 'ogoleads.com.br', '+6 mil leads na base'),
    ('healthy', 'Healthy Ecom', 'E-commerce', 'healthyecomerce.com.br', '+4 mil pedidos de marketplaces'),
]

PESSOAIS = [
    dict(id='gambito', nome='Gambito Eterno', tipo='Jogo', site='jogo-xadrez.digivols.com.br',
         texto='Um xadrez com cartas e peças diferentes, no estilo roguelike, com um desafio novo todo dia.',
         stack='JavaScript · Three.js · WebAudio'),
    dict(id='innobyte', nome='InnoByte Shop', tipo='Loja', site='innobyteshop.com.br',
         texto='Minha loja de produtos de tecnologia, com gestão própria e catálogo puxado direto dos fornecedores.',
         stack='React · Node.js · Prisma'),
    dict(id='investidor', nome='Investidor', tipo='Uso pessoal', site=None,
         texto='Assistente que acompanha a bolsa brasileira e a americana comparando a análise de vários modelos '
               'de IA.', stack='Next.js · React · OpenRouter'),
]

PROJETOR = dict(nome='Projetor', tipo='Simulador 3D', site=None, stack='TypeScript · React · Three.js · Rapier',
                texto='Simulador de máquinas industriais no navegador: monto o equipamento em 3D, ligo os fios e rodo o '
                      'programa. O Arduino é emulado com o código compilado de verdade, e o CLP é programado em Texto '
                      'Estruturado.')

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


# ─── 1. Topo: nome arcade e um neofetch ─────────────────────────────────────

FRASES = [
    'Comecei na indústria. Hoje faço sistemas.',
    'Fundei a Digivolution e cuido de cada etapa.',
    'Cuido do código, do banco e dos servidores.',
    'Estou cursando Engenharia da Computação.',
]


def contribuicoes():
    with open(os.path.join(AQUI, 'contribuicoes.json'), encoding='utf-8') as f:
        return json.load(f)


def total_redondo():
    """Arredondado pra baixo: o contador do GitHub muda todo dia e o número exato ficaria errado ao lado dele."""
    return '+' + f'{contribuicoes()["total"] // 100 * 100:,}'.replace(',', '.')


def numeros():
    """Repositórios e linhas de código, em numeros.json (a contagem é feita fora daqui: quase tudo é privado).

    Linhas: só código versionado, sem bibliotecas, arquivos gerados nem cópias repetidas entre projetos, e sem o que
    foi feito com outra pessoa.
    """
    with open(os.path.join(AQUI, 'numeros.json'), encoding='utf-8') as f:
        return json.load(f)


def repositorios():
    return f'+{numeros()["repositorios"] // 10 * 10}'


def linhas_de_codigo():
    """1.380.000 vira '+1,3 milhão' (sempre arredondado pra baixo)."""
    d = numeros()['linhas'] // 100_000
    n = f'{d // 10},{d % 10}' if d % 10 else f'{d // 10}'
    return f'+{n} ' + ('milhão' if d < 20 else 'milhões')


def atualizar_leiame():
    """O texto alternativo do README repete os números do topo: troca junto."""
    caminho = os.path.join(os.path.dirname(AQUI), 'README.md')
    with open(caminho, encoding='utf-8') as f:
        antes = f.read()
    novo = (f'No GitHub: mais de {total_redondo()[1:]} contribuições, mais de {repositorios()[1:]} repositórios '
            f'privados e mais de {linhas_de_codigo()[1:]} de linhas de código.')
    depois, n = re.subn(r'No GitHub: mais de .*? de linhas de código\.', novo, antes)
    assert n == 1, 'frase dos números não encontrada no README'
    if depois != antes:
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(depois)


def info_neofetch():
    """Blocos do terminal: (título, [(rótulo, valor), ...])."""
    return [
        ('trabalho atual', [
            ('empresa', 'Digivolution (fundador)'),
            ('cargo', 'dev full stack e DevOps'),
            ('clientes', 'de pequeno a grande porte'),
        ]),
        ('principais stacks', [
            ('linguagens', 'TypeScript · Python · SQL'),
            ('front', 'Next.js · React · Tailwind'),
            ('back', 'Node.js · Express · Prisma'),
            ('dados', 'PostgreSQL · Redis'),
            ('ia', 'agentes · RAG · voz'),
            ('infra', 'Docker · Linux · CI/CD'),
        ]),
        ('formação', [
            ('cursando', 'Engenharia da Computação'),
        ]),
        ('github', [
            ('atividade', f'{total_redondo()} contribuições'),
            ('projetos', f'{repositorios()} repositórios privados'),
            ('código', f'{linhas_de_codigo()} de linhas'),
        ]),
    ]


# APIs e ferramentas que os sistemas usam (logo real de cada marca, nunca sigla)
WHATSAPP = ('M.057 24l1.687-6.163a11.867 11.867 0 01-1.587-5.946C.16 5.335 5.495 0 12.05 0a11.82 11.82 0 018.413 '
            '3.488 11.82 11.82 0 013.48 8.414c-.003 6.557-5.338 11.892-11.893 11.892a11.9 11.9 0 01-5.688-1.448L.057 '
            '24zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881'
            '-9.892-5.452 0-9.887 4.434-9.889 9.884a9.86 9.86 0 001.51 5.26l-.999 3.648 3.477-.617zm11.387-5.464c-.074-.124'
            '-.272-.198-.57-.347-.297-.149-1.758-.868-2.031-.967-.272-.099-.47-.149-.669.149-.198.297-.768.967-.941 1.165-'
            '.173.198-.347.223-.644.074-.297-.149-1.255-.462-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458'
            '.13-.606.134-.133.297-.347.446-.521.151-.172.2-.296.3-.495.099-.198.05-.372-.025-.521-.075-.148-.669-1.611-.916'
            '-2.206-.242-.579-.487-.5-.669-.51l-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065'
            ' 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.626.712.226 1.36.194 1.872.118.571-.085'
            ' 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413z')
# (nome, arquivo[, cor do símbolo quando é SVG de uma cor só]); todas conferidas no código dos sistemas
APIS = [
    ('WhatsApp', None),
    ('Mercado Livre', 'logos-integracoes/mercado-livre-simbolo.png'),
    ('Shopee', 'logos-integracoes/shopee-simbolo.png'),
    ('TikTok Shop', 'logos-integracoes/tiktok-nota.png'),
    ('Asaas', 'logos-integracoes/asaas.png'),
    ('Melhor Envio', 'logos-integracoes/melhor-envio.png'),
    ('NFS-e', 'logos-integracoes/nfse.png'),
]
FERRAMENTAS = [     # símbolos do Simple Icons (CC0)
    ('Claude Code', 'logos-ferramentas/claude.svg', '#D97757'),
    ('Codex', 'logos-ferramentas/openai.svg', '#111111'),
    ('OpenRouter', 'logos-ferramentas/openrouter.svg', '#5b6472'),
    ('Cloudflare', 'logos-ferramentas/cloudflare.svg', '#F38020'),
    ('Coolify', 'logos-ferramentas/coolify.svg', '#6B16ED'),
    ('GitHub Actions', 'logos-ferramentas/githubactions.svg', '#2088FF'),
    ('Playwright', 'logos-ferramentas/playwright.svg', '#2EAD33'),
]


def simbolo(arquivo, cor, x, y, lado):
    """Logo centrado num quadrado: PNG da marca, SVG de uma cor ou o WhatsApp (sem arquivo)."""
    if arquivo and arquivo.endswith('.png'):
        uri, (iw, ih) = imagem_b64(os.path.join(AQUI, arquivo), largura=96, formato='PNG')
        e = min(lado / iw, lado / ih)
        return (f'<image href="{uri}" x="{x + (lado - iw * e) / 2:.1f}" y="{y + (lado - ih * e) / 2:.1f}" '
                f'width="{iw * e:.1f}" height="{ih * e:.1f}"/>')
    d = WHATSAPP
    if arquivo:
        with open(os.path.join(AQUI, arquivo), encoding='utf-8') as f:
            d = re.search(r' d="([^"]+)"', f.read()).group(1)
    return f'<path d="{d}" fill="{cor or "#25D366"}" transform="translate({x:.1f} {y:.1f}) scale({lado / 24:.4f})"/>'


def etiquetas(s, x, y, w, t, lista, h=44, gap=10, tam=14.5, q=30, atraso=.5, esticar=True):
    """Fileira de etiquetas (logo + nome). Cada uma tem a largura do seu nome; a sobra é dividida entre todas."""
    base = [8 + q + 9 + medir(item[0], GROTESK_MED, tam) + 12 for item in lista]
    sobra = (w - sum(base) - gap * (len(lista) - 1)) / len(lista)
    assert sobra >= 0, f'etiquetas não cabem: faltam {-sobra * len(lista):.0f} px'
    o, bx = [], x
    for k, item in enumerate(lista):
        nome, arquivo, cor = (*item, None)[:3]
        lw = base[k] + (sobra if esticar else 0)
        ly = y + (h - q) / 2
        dx = (sobra / 2 if esticar else 0)
        o.append(f'<g class="sobe" style="animation-delay:{atraso + k * .07:.2f}s">'
                 f'<rect x="{bx:.1f}" y="{y}" width="{lw:.1f}" height="{h}" rx="{h * .25:.0f}" fill="{t["cartao"]}" '
                 f'stroke="{t["borda2"]}" stroke-width="1.2"/>'
                 f'<rect x="{bx + dx + 8:.1f}" y="{ly:.1f}" width="{q}" height="{q}" rx="{q * .24:.1f}" fill="#ffffff"/>'
                 + simbolo(arquivo, cor, bx + dx + 8 + q * .13, ly + q * .13, q * .74)
                 + s.texto(bx + dx + 8 + q + 9, y + h / 2 + tam * .35, nome, GROTESK_MED, tam, t['texto']) + '</g>')
        bx += lw + gap
    return ''.join(o)


def neofetch(s, x, y, w, h, t, ciclo=16.0):
    """Terminal rodando neofetch: a assinatura em pixel art no lugar do logo da distro e os dados ao lado."""
    fim = ciclo - .8
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["cartao"]}" stroke="{t["borda2"]}" '
         f'stroke-width="1.2"/>', f'<path d="M{x} {y + 38}h{w}" stroke="{t["borda"]}"/>']
    o += [f'<circle cx="{x + 20 + i * 15}" cy="{y + 19}" r="4.5" fill="{t["borda2"]}"/>' for i in range(3)]
    o.append(s.texto(x + w / 2, y + 24, 'lucas@digivolution: ~', MONO, 12.5, t['cinza'], ancora='middle'))

    def surge(t0, corpo):
        return (f'<g opacity="0">' + anim('opacity', [0, 1, 0], ciclo, [0, t0, fim], discreto=True) + corpo + '</g>')
    # comando sendo digitado
    cy = y + 72
    cmd = 'neofetch'
    cw = medir(cmd, MONO, 14) + 2
    cid = s.novo_id('cmd')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x + 40}" y="{cy - 18}" height="26" width="0">'
                  + anim('width', [0, 0, round(cw, 1), round(cw, 1), 0], ciclo, [0, .3, .8, fim, ciclo]) + '</rect></clipPath>')
    o.append(s.texto(x + 22, cy, '$', MONO_MED, 14, t['destaque']))
    o.append(f'<g clip-path="url(#{cid})">' + s.texto(x + 40, cy, cmd, MONO, 14, t['texto']) + '</g>')
    # assinatura em pixel art, acendendo na ordem em que é escrita
    with open(os.path.join(AQUI, 'assinatura-pixel.json'), encoding='utf-8') as f:
        pix = json.load(f)
    px = 4.1
    lx, ly = x + 20, y + 206   # no meio da altura dos dados
    lado = px - .7

    def quadrados(lista):
        return ''.join(f'M{lx + c * px:.1f} {ly + r * px:.1f}h{lado:.1f}v{lado:.1f}h{-lado:.1f}z' for c, r, _ in lista)
    o.append(f'<path d="{quadrados(pix["pixels"])}" fill="{t["destaque"]}" opacity=".1"/>')
    n = 24
    for k in range(n):
        grupo = [p for p in pix['pixels'] if k / n <= p[2] < (k + 1) / n or (k == n - 1 and p[2] == 1)]
        if grupo:
            o.append(surge(1.0 + k / n * 1.8, f'<path d="{quadrados(grupo)}" fill="{t["destaque"]}"/>'))
    # dados
    tx, ty, lh = x + 208, y + 72, 24
    col = medir('linguagens ', MONO, 13.5)
    linhas = [s.linha(tx, ty, [('lucas', MONO_MED, t['destaque']), ('@', MONO_MED, t['texto']),
                                ('digivolution', MONO_MED, DIGI['destaque'])], 14)]
    yy = ty + 10
    for titulo, itens in info_neofetch():
        yy += 28
        fim_t = tx + medir(titulo, MONO_MED, 13) + 10
        linhas.append(s.texto(tx, yy, titulo, MONO_MED, 13, DIGI['destaque'])
                      + f'<path d="M{fim_t:.1f} {yy - 4}H{x + w - 22}" stroke="{t["borda2"]}"/>')
        for rot, valor in itens:
            yy += lh
            assert tx + col + medir(valor, MONO, 13.5) <= x + w - 10, valor
            linhas.append(s.texto(tx, yy, rot, MONO_MED, 13.5, t['destaque'])
                          + s.texto(tx + col, yy, valor, MONO, 13.5, t['texto2']))
        yy += 6
    for i, l in enumerate(linhas):
        o.append(surge(1.2 + i * .13, l))
    # os blocos de cor do neofetch: as cores das etapas
    by = yy + 18
    cores = [LUCAS['destaque'], INDUSTRIA['destaque'], TI['destaque'], DIGI['destaque'], FACULDADE['destaque'],
             LUCAS['destaque2'], DIGI['destaque2'], t['texto']]
    o.append(surge(1.2 + len(linhas) * .13, ''.join(
        f'<rect x="{tx + k * 30}" y="{by}" width="26" height="16" rx="2" fill="{c}"/>' for k, c in enumerate(cores))))
    # prompt esperando
    py = y + h - 30
    o.append(surge(1.4 + len(linhas) * .13, s.texto(x + 22, py, '$', MONO_MED, 14, t['destaque'])
                   + f'<rect x="{x + 40}" y="{py - 13}" width="9" height="17" fill="{t["texto"]}" class="pisca" '
                     f'style="animation-duration:1.1s"/>'))
    return ''.join(o)


def topo():
    t = LUCAS
    W, H = 1200, 866
    s = Svg(W, H, 'Lucas Araújo, Minas Gerais. Desenvolvedor full stack e DevOps, fundador da Digivolution, com '
                  'especialidade em IA aplicada e generativa. Faço sistemas para empresas de pequeno a '
                  'grande porte com TypeScript, Python, Next.js, React, Node.js, Prisma, PostgreSQL, Redis e Docker, '
                  'integrados a APIs como WhatsApp, Mercado Livre, Shopee, TikTok Shop, Asaas, Melhor Envio e NFS-e. '
                  'Cursando Engenharia da Computação.',
            fundo=t['fundo'], borda=t['borda'])
    s.add(faiscas(random.Random(11), 60, 0, 0, W, H, t['destaque']))
    ass, larg = assinatura(s, X0 - 4, 40, 64, t['destaque'], ciclo=11, atraso=.3)
    s.add(ass, s.texto(X0 + larg + 18, 84, 'lucasaraujo-dev.com', MONO, 15, t['cinza']))
    s.add('<g transform="translate(0 44)">')     # a coluna desce pra ficar no meio da altura do terminal
    s.add('<g class="sobe" style="animation-delay:.15s">',
          s.texto(X0, 172, 'Minas Gerais, Brasil', MONO, 14, t['cinza']),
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
              f'<g opacity="0"><animate attributeName="opacity" values="1;0" keyTimes="0;.235" calcMode="discrete" '
              f'dur="{ciclo}s" begin="{ini}s" repeatCount="indefinite"/>'
              f'<rect x="{X0}" y="{y - 19}" width="2.4" height="25" fill="{t["destaque"]}" class="cursor">'
              f'<animate attributeName="x" values="{X0};{X0 + lw:.1f};{X0 + lw:.1f};{X0};{X0}" '
              f'keyTimes="{";".join(map(str, kt))}" dur="{ciclo}s" begin="{ini}s" repeatCount="indefinite"/></rect></g>')
    s.add('</g>')

    # o cargo em destaque
    esp = 'Desenvolvedor full stack e DevOps'
    tam_esp = min(34, 34 * 488 / medir(esp, OUTFIT, 34))
    s.add('<g class="sobe" style="animation-delay:.5s">',
          s.texto(X0 - 1, 538, esp, OUTFIT, tam_esp, t['destaque'], espaco=-.02),
          s.texto(X0, 572, 'Especialidade em IA aplicada e generativa', SANS, 19, t['texto2']), '</g>', '</g>')

    s.add('<g class="aparece" style="animation-delay:.3s">', neofetch(s, 600, 40, 528, 590, t), '</g>')
    s.add(s.texto(X0, 668, 'Algumas APIs que integro', SANS, 16, t['cinza']),
          etiquetas(s, X0, 682, 1128 - X0, t, APIS),
          s.texto(X0, 762, 'Algumas ferramentas do dia a dia', SANS, 16, t['cinza']),
          etiquetas(s, X0, 776, 1128 - X0, t, FERRAMENTAS, atraso=.8))
    s.salvar('topo.svg')


# ─── 2. Digivolution: a cidade das contribuições ────────────────────────────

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
    for i, (data, n) in enumerate(dados['dias']):
        sem, dia = divmod(i + desloc, 7)
        semanas.setdefault(sem, []).append((dia, n))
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
    return ''.join(o), dados


def digivolution():
    t = DIGI
    W, H = 1200, 1000
    s = Svg(W, H, 'Hoje, fundador da Digivolution, desde fevereiro de 2026: sistemas para empresas de pequeno a grande '
                  'porte. ' + '; '.join(f'{n}, {r}' for _, n, _, _, r in SISTEMAS) + '.', fundo=t['fundo'], borda=t['borda'])
    rnd = random.Random(7)
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        dur = round(rnd.uniform(3.4, 7.1), 1)
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.6, 1.4):.2f}" fill="{t["destaque2"]}">'
              + anim('opacity', [.1, .8, .1], dur, inicio=rnd.uniform(0, dur)) + '</circle>')
    s.add('<g class="sobe" style="animation-delay:.1s">', s.texto(X0, 92, 'Hoje', MONO, 14, t['cinza']),
          s.texto(X0 - 3, 160, 'Fundador da', OUTFIT, 60, t['texto'], espaco=-.035),
          s.texto(X0 - 3, 224, 'Digivolution.', OUTFIT, 60, t['destaque'], espaco=-.035), '</g>')
    corpo, n1 = s.paragrafo(X0, 274, 'Desde fevereiro de 2026, faço sistemas para empresas de pequeno a grande porte e '
                                     'fico em todas as etapas, da primeira conversa com o cliente até depois que o '
                                     'sistema está rodando.', GROTESK, 18, t['texto2'], 560, 1.55, max_linhas=4)
    s.add('<g class="sobe" style="animation-delay:.2s">', corpo, '</g>')
    s.add('<g class="aparece">', marcha(s, 890 - 2.5 * 50, 150, espaco=50, altura=74, cor=t['destaque']), '</g>')
    corpo, _ = s.paragrafo(700, 218, 'Cada sistema atende várias empresas, com os dados de cada uma separados. Cuido '
                                     'do código, do banco, do deploy e dos servidores.',
                           GROTESK, 16, t['cinza'], 420, 1.55, max_linhas=4)
    s.add('<g class="sobe" style="animation-delay:.3s">', corpo, '</g>')

    # cidade das contribuições + número
    yc = 400
    s.add(f'<rect x="{X0}" y="{yc}" width="{X1 - X0}" height="330" rx="18" fill="{t["cartao"]}" stroke="{t["borda"]}" '
          f'stroke-width="1.3"/>')
    barras, dados = cidade(s, 448, yc + 116, t)
    s.add(f'<g class="aparece" style="animation-delay:.2s">{barras}</g>')
    s.add('<g class="sobe" style="animation-delay:.3s">',
          s.texto(X0 + 32, yc + 46, 'meu último ano no GitHub', MONO, 13, t['cinza']),
          s.texto(X0 + 30, yc + 112, total_redondo(), OUTFIT, 64, t['destaque'], espaco=-.03),
          s.texto(X0 + 32, yc + 142, 'contribuições', GROTESK_MED, 18, t['texto']), '</g>')
    pilha = ['TypeScript', 'Next.js', 'React', 'Node.js', 'Prisma', 'Python', 'PostgreSQL', 'Redis', 'Docker',
             'Tailwind', 'Linux', 'CI/CD', '...']
    x, y = X0 + 32, yc + 192
    for i, p in enumerate(pilha):
        pw = medir(p, MONO, 12.5) + 22
        if x + pw > X0 + 304:
            x, y = X0 + 32, y + 34
        s.add(f'<rect x="{x:.1f}" y="{y - 17}" width="{pw:.1f}" height="25" rx="12.5" fill="none" stroke="{t["borda2"]}"/>',
              s.texto(x + 11, y, p, MONO, 12.5, t['texto2']))
        x += pw + 8
    assert y < yc + 316, 'as stacks passaram do quadro'

    # sistemas no ar
    y0 = yc + 330 + 34
    s.add(s.texto(X0, y0, 'no ar, feitos e mantidos por mim', MONO, 13, t['cinza']))
    gap, h = 16, 84
    w = (X1 - X0 - 2 * gap) / 3
    for k, (id_, nome, nicho, _, numero) in enumerate(SISTEMAS):
        x = X0 + (k % 3) * (w + gap)
        y = y0 + 18 + (k // 3) * (h + 12)
        logo, _ = imagem_b64(os.path.join(AQUI, 'logos', f'{id_}.png'), 80, 'PNG')
        cid = s.novo_id('lg')
        s.defs.append(f'<clipPath id="{cid}"><rect x="{x + 14:.1f}" y="{y + 14}" width="36" height="36" rx="9"/></clipPath>')
        s.add(f'<g class="sobe" style="animation-delay:{.2 + k * .06:.2f}s">',
              f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="12" fill="{t["cartao"]}" stroke="{t["borda"]}"/>',
              f'<image href="{logo}" x="{x + 14:.1f}" y="{y + 14}" width="36" height="36" clip-path="url(#{cid})"/>',
              s.texto(x + 62, y + 30, nome, OUTFIT, 17.5, t['texto'], espaco=-.01),
              s.texto(x + 62, y + 48, nicho, MONO, 11.5, t['cinza']),
              s.texto(x + 62, y + 69, numero, GROTESK_MED, 14, t['destaque']),
              f'<circle cx="{x + w - 22:.1f}" cy="{y + 24}" r="4" fill="{t["destaque"]}"/>'
              f'<circle cx="{x + w - 22:.1f}" cy="{y + 24}" r="4" fill="none" stroke="{t["destaque"]}">'
              f'<animate attributeName="r" values="4;11" dur="2s" begin="{-k * .3:.1f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values=".9;0" dur="2s" begin="{-k * .3:.1f}s" repeatCount="indefinite"/>'
              f'</circle>', '</g>')
    assert y + h + 24 < H, y
    s.salvar('digivolution.svg')


# ─── 3. Faculdade: contador de 4 bits ────────────────────────────────────────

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


def contador(s, bx, by, t):
    """O contador: quatro flip-flops, LEDs e o display."""
    passo, ciclo = .75, .75 * 16
    tempos = [i * passo for i in range(16)] + [ciclo]
    s.add(f'<rect x="{bx}" y="{by}" width="402" height="252" fill="#ffffff" stroke="{t["texto"]}" '
          f'stroke-width="1.4"/>', s.texto(bx + 16, by + 26, 'contador de 4 bits', MONO, 12.5, t['cinza']))
    pesos = [8, 4, 2, 1]
    for j, p in enumerate(pesos):
        fx = bx + 22 + j * 72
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
            s.add(f'<path d="M{fx + 54} {by + 150}h18" stroke="{t["texto"]}" stroke-width="1.4"/>')
        for v in (0, 1):
            vis = [1 if x_ == v else 0 for x_ in vals]
            s.add(f'<g>{anim("opacity", vis + vis[:1], ciclo, tempos, discreto=True)}'
                  + s.texto(fx + 27, by + 212, str(v), MONO_MED, 20, t['destaque'] if v else t['cinza'], ancora='middle')
                  + '</g>')
    s.add(display(bx + 318, by + 70, 110, t['destaque'], t['cartao2'], ciclo, passo))
    for v in range(16):
        vis = [1 if i == v else 0 for i in range(16)]
        s.add(f'<g>{anim("opacity", vis + vis[:1], ciclo, tempos, discreto=True)}'
              + s.texto(bx + 348, by + 212, f'= {v}', MONO_MED, 15, t['texto2'], ancora='middle') + '</g>')


def faculdade():
    t = FACULDADE
    W, H = 1200, 590
    s = Svg(W, H, 'Faculdade: bacharelado em Engenharia da Computação na Universidade de Franca (Unifran), com '
                  'conclusão prevista para 2027, em paralelo com o trabalho. Na arte, um '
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
    s.add('<g class="sobe" style="animation-delay:.15s">', s.texto(x, 104, 'Em paralelo com o trabalho', MONO, 14, t['cinza']),
          s.linha(x - 3, 178, [('Engenharia da Computação', BRICOLAGE, t['destaque']), ('.', BRICOLAGE, t['texto'])], 70,
                  espaco=-.04), '</g>')
    s.add(s.texto(x, 226, 'Bacharelado na Unifran, com conclusão prevista para 2027.', SANS, 19, t['texto2']))

    passo, ciclo = .75, .75 * 16
    tempos = [i * passo for i in range(16)] + [ciclo]
    # diagrama de tempo: CLK e Q0..Q3
    dx, dy, larg = x, 292, 560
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

    contador(s, 744, 266, t)
    s.salvar('faculdade.svg')


# ─── 4. Projetos: cartões de repositório ────────────────────────────────────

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


def arte_arduino(s, x, y, w, h, t, ciclo=2.0):
    """Placa, fios e protoboard: o LED do pino 13 pisca."""
    acende = lambda: anim('opacity', [1, 0], ciclo, [0, .5], discreto=True)       # noqa: E731
    o = []
    # placa
    bx, by, bw, bh = x + 46, y + 40, 200, 132
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{t["fundo"]}" stroke="{t["borda2"]}" '
             f'stroke-width="1.4"/>')
    o.append(f'<rect x="{bx - 14}" y="{by + 18}" width="30" height="30" rx="3" fill="{t["borda2"]}"/>'
             f'<rect x="{bx - 10}" y="{by + 86}" width="24" height="28" rx="3" fill="{t["borda"]}" '
             f'stroke="{t["borda2"]}"/>')
    pinos = [bx + 64 + i * 9 for i in range(14)]
    o.append(''.join(f'<rect x="{px}" y="{by + 10}" width="6" height="6" fill="{t["borda2"]}"/>' for px in pinos))
    o.append(''.join(f'<rect x="{bx + 82 + i * 9}" y="{by + bh - 16}" width="6" height="6" fill="{t["borda2"]}"/>'
                     for i in range(12)))
    o.append(f'<rect x="{bx + 74}" y="{by + 58}" width="96" height="28" rx="3" fill="{t["cartao2"]}" '
             f'stroke="{t["borda2"]}"/>')
    o.append(''.join(f'<path d="M{bx + 80 + i * 8} {by + 54}v4M{bx + 80 + i * 8} {by + 86}v4" stroke="{t["borda2"]}" '
                     f'stroke-width="2"/>' for i in range(11)))
    o.append(f'<circle cx="{bx + 40}" cy="{by + 72}" r="9" fill="none" stroke="{t["borda2"]}" stroke-width="1.4"/>')
    # LED da própria placa, junto com o de fora
    o.append(f'<rect x="{bx + 46}" y="{by + 26}" width="7" height="4" rx="1" fill="{t["borda2"]}"/>'
             f'<g>{acende()}<rect x="{bx + 46}" y="{by + 26}" width="7" height="4" rx="1" fill="{t["destaque"]}"/></g>')
    # protoboard
    px0, py0, pw, ph = x + 290, y + 46, 150, 120
    o.append(f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" rx="6" fill="{t["cartao2"]}" stroke="{t["borda2"]}" '
             f'stroke-width="1.2"/>')
    o.append(f'<path d="M{px0 + 8} {py0 + ph / 2}h{pw - 16}" stroke="{t["borda"]}" stroke-width="5"/>')
    furos = []
    for c in range(13):
        for r in range(9):
            if r == 4:
                continue
            furos.append(f'M{px0 + 15 + c * 10:.0f} {py0 + 16 + r * 11:.0f}h3v3h-3z')
    o.append(f'<path d="{"".join(furos)}" fill="{t["borda"]}"/>')
    # fios: pino 13 até o resistor, GND até a fileira de baixo
    p13, gnd = pinos[1] + 3, pinos[3] + 3
    o.append(f'<path d="M{p13} {by + 13}C{p13} {by - 26} {px0 + 26} {py0 - 24} {px0 + 26} {py0 + 18}" fill="none" '
             f'stroke="{t["destaque"]}" stroke-width="2.6" stroke-linecap="round"/>')
    o.append(f'<path d="M{gnd} {by + 13}C{gnd} {by - 14} {px0 - 18} {py0 + 2} {px0 - 18} {py0 + 70}S{px0 + 40} '
             f'{py0 + ph - 6} {px0 + 96} {py0 + 105}" fill="none" stroke="{t["cinza"]}" stroke-width="2.2" '
             f'stroke-linecap="round"/>')
    # resistor e LED
    rx_, ry_ = px0 + 26, py0 + 40
    o.append(f'<path d="M{rx_} {py0 + 18}V{ry_}M{rx_} {ry_ + 26}V{py0 + 82}H{px0 + 76}" fill="none" '
             f'stroke="{t["cinza"]}" stroke-width="1.6"/>')
    o.append(f'<rect x="{rx_ - 5}" y="{ry_}" width="10" height="26" rx="4" fill="#c9a77a"/>'
             + ''.join(f'<rect x="{rx_ - 5}" y="{ry_ + 5 + i * 6}" width="10" height="2.4" fill="{c}"/>'
                       for i, c in enumerate(['#6b4a2b', '#1a1814', '#d1452f'])))
    lx, ly = px0 + 86, py0 + 60
    o.append(f'<path d="M{lx - 4} {ly + 10}V{py0 + 82}M{lx + 4} {ly + 10}V{py0 + 105}H{px0 + 96}" fill="none" '
             f'stroke="{t["cinza"]}" stroke-width="1.6"/>')
    corpo = f'M{lx - 9} {ly + 10}V{ly - 4}a9 9 0 0 1 18 0V{ly + 10}z'
    o.append(f'<path d="{corpo}" fill="{t["borda2"]}"/>')
    o.append(f'<g>{acende()}<circle cx="{lx}" cy="{ly}" r="30" fill="{t["destaque"]}" opacity=".16"/>'
             f'<circle cx="{lx}" cy="{ly}" r="17" fill="{t["destaque"]}" opacity=".22"/>'
             f'<path d="{corpo}" fill="{t["destaque"]}"/>'
             f'<path d="M{lx - 4} {ly - 6}a5 5 0 0 1 5 -4" fill="none" stroke="#fff" stroke-width="1.6" opacity=".7"/></g>')
    o.append(f'<rect x="{lx - 11}" y="{ly + 9}" width="22" height="4" rx="1" fill="{t["borda2"]}"/>')
    return ''.join(o)


def projetor(s, x, y, w, h, t, aw=480):
    """Cartão largo do Projetor: a bancada de Arduino que ele emula à esquerda, texto à direita."""
    cid = s.novo_id('pj')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16"/></clipPath>')
    arte = arte_arduino(s, x, y + (h - 210) / 2, aw, 210, t)
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{t["cartao"]}" stroke="{t["borda"]}" '
         f'stroke-width="1.3"/>',
         f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{aw}" height="{h}" fill="{t["cartao2"]}"/>'
         + arte + '</g>',
         f'<path d="M{x + aw} {y}v{h}" stroke="{t["borda"]}"/>',
         cometa(x, y, w, h, 16, 10, 6.6, t['destaque'], tam=60, opacidade=.8)]
    tx, yy = x + aw + 32, y + 56
    o.append(f'<g transform="translate({tx} {yy - 16})" fill="none" stroke="{t["cinza"]}" stroke-width="1.6" '
             f'stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="14" height="14" rx="2"/>'
             f'<rect x="6" y="6" width="6" height="6" rx="1"/><path d="M6 0v2M12 0v2M6 16v2M12 16v2M0 6h2M0 12h2'
             f'M16 6h2M16 12h2"/></g>')
    o.append(s.texto(tx + 28, yy, PROJETOR['nome'], SANS_FORTE, 20, t['texto']))
    tipo = PROJETOR['tipo']
    tw = medir(tipo, MONO, 11.5) + 18
    o.append(f'<rect x="{x + w - 28 - tw:.1f}" y="{yy - 16}" width="{tw:.1f}" height="22" rx="11" fill="none" '
             f'stroke="{t["destaque"]}"/>' + s.texto(x + w - 28 - tw / 2, yy - 1, tipo, MONO, 11.5, t['destaque'],
                                                     ancora='middle'))
    corpo, _ = s.paragrafo(tx, yy + 36, PROJETOR['texto'], SANS, 15, t['texto2'], x + w - 28 - tx, 1.5,
                           max_linhas=4)
    o += [corpo, s.texto(tx, y + h - 52, PROJETOR['stack'], MONO, 12.5, t['destaque2']),
          s.texto(tx, y + h - 24, 'acesso fechado por enquanto', MONO, 12.5, t['cinza'])]
    return ''.join(o)


def projetos():
    t = LUCAS
    W, H = 1200, 900
    s = Svg(W, H, 'Projetos pessoais: Gambito Eterno, um xadrez com cartas no estilo roguelike; InnoByte Shop, minha '
                  'loja de tecnologia; Investidor, um assistente da bolsa com vários modelos de IA, de uso só meu; e '
                  'Projetor, um simulador industrial 3D no navegador, com Arduino emulado e CLP.',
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
        corpo, _ = s.paragrafo(x + 24, yy + 34, p['texto'], SANS, 15, t['texto2'], w - 48, 1.5, max_linhas=4)
        partes.append(corpo)
        partes.append(s.texto(x + 24, y + h - 52, p['stack'], MONO, 12.5, t['destaque2']))
        if p['site']:
            partes.append(s.texto(x + 24, y + h - 24, p['site'], MONO, 12.5, t['cinza']))
        else:
            partes += [f'<path d="M{x + 24:.1f} {y + h - 24}h9v-7h-9z M{x + 25.5:.1f} {y + h - 31}v-2.5a3 3 0 0 1 6 0v2.5" '
                       f'fill="none" stroke="{t["cinza"]}" stroke-width="1.3"/>',
                       s.texto(x + 42, y + h - 24, 'só eu uso, sem acesso público', MONO, 12.5, t['cinza'])]
        s.add(f'<g class="sobe" style="animation-delay:{.2 + k * .12:.2f}s">', *partes, '</g>')
    s.add('<g class="sobe" style="animation-delay:.56s">', projetor(s, X0, y + h + gap, X1 - X0, 236, t), '</g>')
    s.salvar('projetos.svg')


# ─── 5. De onde eu vim: os crachás ──────────────────────────────────────────

CRACHAS = [
    ('SENAI', 'APRENDIZ', 'aprendizagem industrial · 2018', False),
    ('GRUPO BAUMINAS', 'PORTARIA', 'terceirizado · 2019', True),
    ('GRUPO BAUMINAS', 'ANALISTA DE\nOPERAÇÃO', 'contratado · 2020 – 2024', True),
    ('VIP TECNOLOGIA', 'SUPORTE\nTÉCNICO', 'redes e infra · 2024 – 2026', False),
]


def balanco(k):
    """Ângulo e duração do balanço do crachá k. Pequeno: com cinco na fila, mais que isso eles se batem."""
    return 1.6 + k * .2, 3.6 + k * .55


def switch(s, x, y, w):
    """Switch de rede com os LEDs piscando, no lugar do código de barras do crachá da Vip."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="5" fill="{TI["fundo"]}"/>']
    rnd, n = random.Random(21), 8
    passo = (w - 16) / n
    for i in range(n):
        px = x + 8 + i * passo + (passo - 16) / 2
        o.append(f'<rect x="{px:.1f}" y="{y + 14}" width="16" height="13" rx="2" fill="{TI["cartao2"]}" '
                 f'stroke="{TI["cinza"]}" stroke-width="1"/>'
                 f'<circle cx="{px + 8:.1f}" cy="{y + 8}" r="2.3" fill="{TI["destaque"]}">'
                 + anim('opacity', [1, .2, 1, 1, .3, 1], round(rnd.uniform(.9, 2.2), 2)) + '</circle>')
    return ''.join(o)


def pessoa(s, x, y, w, h, cor, fundo, borda):
    """Silhueta de pessoa na foto do crachá: cabeça e ombros, cortados pela moldura."""
    cid = s.novo_id('foto')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath>')
    cx = x + w / 2
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fundo}" stroke="{borda}"/>'
            f'<g clip-path="url(#{cid})" fill="{cor}"><circle cx="{cx}" cy="{y + h * .4:.1f}" r="{w * .19:.1f}"/>'
            f'<path d="M{cx - w * .36:.1f} {y + h + 2}v-{h * .1:.1f}a{w * .36:.1f} {h * .28:.1f} 0 0 1 {w * .72:.1f} 0'
            f'v{h * .1:.1f}z"/></g>')


def cracha(s, gx, gy, k, empresa, cargo, linha, laranja, t):
    """Crachá pendurado no cordão, balançando a partir do gancho (gx, gy)."""
    w, h = 238, 300
    queda = 70
    bx, by = gx - w / 2, gy + queda
    rnd = random.Random(60 + k)
    vip = empresa.startswith('VIP')
    ang, dur = balanco(k)
    o = [f'<g><animateTransform attributeName="transform" type="rotate" '
         f'values="{-ang} {gx} {gy};{ang} {gx} {gy};{-ang} {gx} {gy}" dur="{dur:.2f}s" begin="{-k * 1.3:.1f}s" '
         f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>',
         f'<path d="M{gx - 26} {gy}L{gx - 7} {by - 8}M{gx + 26} {gy}L{gx + 7} {by - 8}" '
         f'stroke="{TI["destaque"] if vip else t["destaque"]}" stroke-width="9" stroke-linecap="round"/>',
         f'<rect x="{gx - 10}" y="{by - 14}" width="20" height="16" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
         f'stroke-width="1.4"/>',
         f'<rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16" fill="#fbfaf6" stroke="{t["texto"]}" stroke-width="2"/>']
    faixa = t['destaque'] if laranja else t['texto']
    cid = s.novo_id('cr')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16"/></clipPath>')
    o.append(f'<g clip-path="url(#{cid})"><rect x="{bx}" y="{by}" width="{w}" height="64" fill="{faixa}"/></g>')
    o.append(f'<rect x="{gx - 22}" y="{by + 12}" width="44" height="9" rx="4.5" fill="#fbfaf6" stroke="{t["texto"]}" '
             f'stroke-width="1.2"/>')
    o.append(s.texto(gx, by + 50, empresa, PLACA, 15 if len(empresa) > 6 else 19,
                     TI['destaque'] if vip else '#ffffff', ancora='middle', espaco=.02))
    o.append(pessoa(s, bx + 22, by + 84, 66, 76, t['texto2'], t['cartao'], t['borda2']))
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
    if vip:
        o.append(switch(s, bx + 22, by + 244, w - 44))
    x = bx + 22
    while not vip and x < bx + w - 26:   # código de barras
        lw = rnd.choice((1.2, 1.2, 2.2, 3.4))
        o.append(f'<rect x="{x:.1f}" y="{by + 244}" width="{lw}" height="34" fill="{t["texto"]}"/>')
        x += lw + rnd.choice((1.6, 2.4, 3.2))
    o.append('</g>')
    return ''.join(o)


def cracha_digivolution(s, gx, gy, k, t):
    """O crachá de hoje: mesmo formato dos outros, com o visual da Digivolution e a logo andando no lugar do código
    de barras. `t` é o tema da arte em volta (só o contorno usa)."""
    d = DIGI
    w, h = 238, 300
    bx, by = gx - w / 2, gy + 70
    ang, dur = balanco(k)
    cid = s.novo_id('cr')
    s.defs.append(f'<clipPath id="{cid}"><rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16"/></clipPath>')
    return ''.join([
        f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="{-ang} {gx} {gy};{ang} {gx} {gy};{-ang} {gx} {gy}" dur="{dur:.2f}s" begin="{-k * 1.3:.1f}s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>',
        f'<path d="M{gx - 26} {gy}L{gx - 7} {by - 8}M{gx + 26} {gy}L{gx + 7} {by - 8}" stroke="{d["destaque"]}" '
        f'stroke-width="9" stroke-linecap="round"/>',
        f'<rect x="{gx - 10}" y="{by - 14}" width="20" height="16" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
        f'stroke-width="1.4"/>',
        f'<rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="16" fill="{d["cartao"]}" stroke="{t["texto"]}" '
        f'stroke-width="2"/>',
        f'<g clip-path="url(#{cid})"><rect x="{bx}" y="{by}" width="{w}" height="64" fill="{d["destaque"]}"/></g>',
        f'<rect x="{gx - 22}" y="{by + 12}" width="44" height="9" rx="4.5" fill="{t["fundo"]}" stroke="{t["texto"]}" '
        f'stroke-width="1.2"/>',
        s.texto(gx, by + 51, 'Digivolution', OUTFIT, 23, d['fundo'], ancora='middle', espaco=-.02),
        pessoa(s, bx + 22, by + 84, 66, 76, d['destaque'], d['cartao2'], d['borda2']),
        s.texto(bx + 102, by + 104, 'NOME', MONO, 10.5, d['cinza']),
        s.texto(bx + 102, by + 124, 'Lucas', GROTESK_MED, 17, d['texto']),
        s.texto(bx + 102, by + 145, 'Araújo', GROTESK_MED, 17, d['texto']),
        s.texto(bx + 22, by + 181, 'Fundador e', OUTFIT, 17, d['texto2'], espaco=-.01),
        s.texto(bx + 21, by + 207, 'Desenvolvedor', OUTFIT, 28, d['texto'], espaco=-.025),
        s.texto(bx + 22, by + 229, 'full stack e DevOps · desde 2026', GROTESK, 12.6, d['destaque']),
        marcha(s, gx - 2.5 * 33, by + 278, espaco=33, altura=40, cor=d['destaque']),
        '</g>'])


def crachas():
    t = INDUSTRIA
    W, H = 1200, 496
    s = Svg(W, H, 'De onde eu vim: crachás do SENAI (aprendiz, 2018) e do Grupo Bauminas (portaria, terceirizado, 2019, e analista de '
                  'operação, contratado, de 2020 a 2024), da Vip Tecnologia (suporte técnico, 2024 a 2026) e, hoje, da Digivolution (fundador e desenvolvedor, full stack e DevOps, desde 2026).', fundo=t['fundo'],
            borda=t['borda2'])
    s.defs.append(f'<pattern id="papel" width="22" height="22" patternUnits="userSpaceOnUse">'
                  f'<circle cx="2" cy="2" r=".9" fill="{t["borda2"]}" opacity=".55"/></pattern>')
    s.add(f'<rect width="{W}" height="{H}" fill="url(#papel)"/>')
    s.add(s.texto(X0, 76, 'De onde eu vim', MONO, 14, t['cinza']))
    yt = 128
    s.add(f'<rect x="{X0}" y="{yt - 7}" width="{X1 - X0}" height="14" rx="3" fill="#8f8a80" stroke="{t["texto"]}" '
          f'stroke-width="1.6"/>', parafusos(X0, yt - 7, X1 - X0, 14, t['texto'], 2.4, 7))
    esc_cr = .8   # cinco crachás lado a lado
    for k in range(len(CRACHAS) + 1):
        gx = 600 + (k - 2) * 218
        peca = cracha(s, gx, yt, k, *CRACHAS[k], t) if k < len(CRACHAS) else cracha_digivolution(s, gx, yt, k, t)
        s.add(f'<circle cx="{gx}" cy="{yt}" r="5" fill="{t["fundo"]}" stroke="{t["texto"]}" stroke-width="2"/>',
              f'<g class="sobe" style="animation-delay:{.2 + k * .12:.2f}s">',
              f'<g transform="translate({gx} {yt}) scale({esc_cr}) translate({-gx} {-yt})">{peca}</g>', '</g>')
    s.salvar('crachas.svg')


# ─── 6. Contato ──────────────────────────────────────────────────────────────

def contato():
    t = LUCAS
    W, H = 1200, 510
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
    s.add(s.texto(600, 374, 'Uma vaga, um projeto ou um sistema pra sua empresa. Eu mesmo respondo.', SANS, 18,
                  t['texto2'], ancora='middle'))
    email = 'lucas@digivols.com.br'
    fe = F('fraunces', wght=500, opsz=72)
    lw = medir(email, fe, 34)
    s.add(s.texto(600, 434, email, fe, 34, t['destaque'], ancora='middle'),
          f'<rect x="{600 - lw / 2:.1f}" y="446" width="{lw:.1f}" height="1.4" fill="{t["destaque"]}" opacity=".55"/>')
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
    pecas = dict(topo=topo, digivolution=digivolution, faculdade=faculdade, projetos=projetos, crachas=crachas,
                 contato=contato)
    for nome, f in pecas.items():
        if not so or nome in so:
            f()
    atualizar_leiame()
    if not so or 'botoes' in so:
        for k, c in enumerate(CONTATOS):
            botao(c, k)
    if not so or 'celular' in so:
        sys.modules['gerar'] = sys.modules['__main__']   # celular.py usa os temas e as peças daqui
        import celular
        celular.todas()
