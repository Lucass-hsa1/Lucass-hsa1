#!/usr/bin/env python3
"""Baixa o calendário público de contribuições para contribuicoes.json.

Roda todo dia em .github/workflows/atualizar.yml. Se o GitHub mudar a página, para aqui e os cards ficam como estão.

    python3 -I gerador/atualizar.py && python3 -I gerador/gerar.py topo digivolution
"""
import json
import os
import re
import urllib.request

USUARIO = 'Lucass-hsa1'
pedido = urllib.request.Request(f'https://github.com/users/{USUARIO}/contributions', headers={'Accept-Language': 'en'})
html = urllib.request.urlopen(pedido, timeout=30).read().decode()
datas = {}
for td in re.findall(r'<td[^>]*data-date[^>]*>', html):
    datas[re.search(r'id="([^"]+)"', td)[1]] = re.search(r'data-date="([^"]+)"', td)[1]
dias = {}
for alvo, texto in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', html):
    n = re.match(r'([\d,]+) contribution', texto)
    if alvo in datas:
        dias[datas[alvo]] = int(n[1].replace(',', '')) if n else 0
assert len(dias) >= 365 and sum(dias.values()) > 0, f'calendário incompleto: {len(dias)} dias'
dias = sorted(dias.items())
dados = dict(total=sum(n for _, n in dias), ate=dias[-1][0], dias=dias)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'contribuicoes.json'), 'w', encoding='utf-8') as f:
    json.dump(dados, f, separators=(',', ':'))
print(dados['total'], 'contribuições até', dados['ate'], '| primeira em', next(d for d, n in dias if n))
