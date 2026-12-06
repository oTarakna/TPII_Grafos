"""Executa os experimentos e salva métricas, grafos e buscas reproduzíveis.

Uso: python experimentos.py --seed 101
Somente biblioteca padrão; não abre a interface gráfica.
"""

import argparse
import csv
import hashlib
import json
import os
import platform
import statistics
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter_ns

from auditoria_experimentos import auditar, componentes
from buscas.buscas import Buscas
from buscas.metricas import calcular_metricas
from grafo.prm.construtor import ConstrutorPRM
from mapa.ambiente import Ambiente
from mapa.validacao import gerar_ambiente_validado

COMMIT_BASE = 'acfbf16c37f8e4e36d3fd96183a4f703aef40816'


def salvar_json(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')


def salvar_csv(caminho, linhas):
    with caminho.open('w', encoding='utf-8-sig', newline='') as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=';')
        writer.writeheader()
        writer.writerows(linhas)


def assinatura(grafo):
    return list(grafo.vertices.items()), list(grafo.lista_adjacencia.items())


def medir_cenario(ambiente, n, k, repeticoes_grafo, repeticoes_buscas):
    construir = lambda: ConstrutorPRM(ambiente, n, k).construir()
    grafo = construir()  # Aquecimento, fora da amostra de tempos.
    referencia = assinatura(grafo)
    bruto = []
    tempos = {'construcao': [], 'BFS': [], 'DFS': []}
    for repeticao in range(repeticoes_grafo):
        inicio = perf_counter_ns()
        novo = construir()
        ms = (perf_counter_ns() - inicio) / 1e6
        assert assinatura(novo) == referencia, 'Grafo nao reproduzivel'
        tempos['construcao'].append(ms)
        bruto.append(dict(N=n, k=k, etapa='construcao', repeticao=repeticao+1, ordem=1, tempo_ms=ms))
    buscas = Buscas(grafo)
    resultados = {'BFS': buscas.bfs(), 'DFS': buscas.dfs()}
    for repeticao in range(repeticoes_buscas):
        ordem = ('BFS', 'DFS') if repeticao % 2 == 0 else ('DFS', 'BFS')
        for posicao, nome in enumerate(ordem, 1):
            funcao = buscas.bfs if nome == 'BFS' else buscas.dfs
            inicio = perf_counter_ns()
            resultado = funcao()
            ms = (perf_counter_ns() - inicio) / 1e6
            assert resultado.caminho == resultados[nome].caminho
            assert resultado.ordem_visita == resultados[nome].ordem_visita
            tempos[nome].append(ms)
            bruto.append(dict(N=n, k=k, etapa=nome, repeticao=repeticao+1, ordem=posicao, tempo_ms=ms))
    assert assinatura(grafo) == referencia
    erros = auditar(ambiente, grafo, resultados['BFS'], resultados['DFS'])
    if erros:
        raise RuntimeError('Auditoria falhou: ' + '; '.join(erros))
    comp = componentes(grafo)
    linha = dict(seed=ambiente.seed, N=n, k=k, vertices=grafo.quantidade_vertices(),
                 arestas=grafo.quantidade_arestas(), grau_medio=grafo.grau_medio(), componentes=len(comp))
    linha['construcao_ms_mediana'] = statistics.median(tempos['construcao'])
    for nome, resultado in resultados.items():
        metrica = calcular_metricas(grafo, resultado)
        prefixo = nome.lower()
        linha.update({
            prefixo+'_encontrou': metrica.encontrou_caminho,
            prefixo+'_visitados': metrica.vertices_visitados,
            prefixo+'_vertices_caminho': metrica.vertices_no_caminho,
            prefixo+'_arestas_caminho': metrica.vertices_no_caminho-1 if metrica.encontrou_caminho else None,
            prefixo+'_distancia': metrica.distancia_total if metrica.encontrou_caminho else None,
            prefixo+'_ms_mediana': statistics.median(tempos[nome]),
        })
    detalhes = dict(N=n, k=k, vertices=list(grafo.vertices.items()),
                    adjacencia=list(grafo.lista_adjacencia.items()), componentes=comp,
                    buscas={nome:asdict(r) for nome, r in resultados.items()},
                    auditoria='OK: vertices, simetria, pesos, colisoes continuas e caminhos')
    return linha, bruto, detalhes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=101)
    parser.add_argument('--k', type=int, default=5)
    parser.add_argument('--amostras', type=int, nargs='+', default=[50, 100, 200, 500])
    parser.add_argument('--repeticoes-grafo', type=int, default=10)
    parser.add_argument('--repeticoes-buscas', type=int, default=30)
    parser.add_argument('--saida', type=Path, default=Path('resultados'))
    args = parser.parse_args()
    if args.k < 0 or any(n < 0 for n in args.amostras):
        parser.error('N e k nao podem ser negativos')
    if min(args.repeticoes_grafo, args.repeticoes_buscas) < 1:
        parser.error('As repeticoes devem ser positivas')
    args.saida.mkdir(parents=True, exist_ok=True)
    ambiente = Ambiente(seed=args.seed)
    gerar_ambiente_validado(ambiente)
    mapa = dict(seed=args.seed, largura=ambiente.largura, altura=ambiente.altura,
                inicio=ambiente.inicio, objetivo=ambiente.objetivo,
                tamanho_robo=ambiente.TAMANHO_ROBO,
                obstaculos=[asdict(o) for o in ambiente.obstaculos])
    salvar_json(args.saida/'mapa.json', mapa)
    linhas, brutos, detalhes, cache = [], [], [], {}
    cenarios = [(n, args.k) for n in args.amostras]
    cenarios += [(100, k) for k in (1, 3, 5, 10, 20) if (100, k) not in cenarios]
    for n, k in cenarios:
        linha, bruto, detalhe = medir_cenario(ambiente, n, k, args.repeticoes_grafo, args.repeticoes_buscas)
        cache[n, k] = linha
        brutos.extend(bruto)
        detalhes.append(detalhe)
        if k == args.k and n in args.amostras:
            linhas.append(linha)
        print(f'N={n:3d} k={k:2d}: V={linha["vertices"]} E={linha["arestas"]} '
              f'BFS={linha["bfs_encontrou"]} DFS={linha["dfs_encontrou"]} auditoria=OK', flush=True)
    salvar_csv(args.saida/'resumo.csv', linhas)
    salvar_csv(args.saida/'sensibilidade_k.csv', [cache[100,k] for k in (1,3,5,10,20)])
    salvar_csv(args.saida/'tempos_brutos.csv', brutos)
    salvar_json(args.saida/'grafos_e_buscas.json', detalhes)
    fontes = {str(p.relative_to(Path(__file__).parent)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in Path(__file__).parent.rglob('*.py') if '__pycache__' not in str(p)}
    salvar_json(args.saida/'metadados.json', dict(
        data_utc=datetime.now(timezone.utc).isoformat(), python=sys.version,
        sistema=platform.platform(), arquitetura=platform.machine(),
        processador=platform.processor(), processadores_logicos=os.cpu_count(),
        repositorio='https://github.com/oTarakna/TPII_Grafos', commit_base=COMMIT_BASE,
        alteracao_base='Checagem continua de colisao em grafo/prm/colisoes.py',
        parametros={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},
        protocolo='Mapa fixo. Amostras com mesma seed e prefixos compartilhados. 1 aquecimento por cenario. '
                  'Construcao inclui amostragem, vizinhos e colisoes; exclui geracao/validacao do mapa. '
                  'Tempo externo das buscas inclui reconstrucao; exclui metricas e auditoria. '
                  'Ordem BFS/DFS alternada. Medianas de repeticoes do mesmo grafo; nao sao seeds independentes.',
        hashes_fontes_sha256=fontes))
    print('Resultados salvos em', args.saida.resolve())


if __name__ == '__main__':
    main()
