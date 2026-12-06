"""Verificações independentes dos dados usados nos experimentos."""

from math import isclose, hypot


def colide_exato(ambiente, inicio, fim):
    """Interseção do segmento com o interior dos obstáculos expandidos.

    O ponto representa o canto inferior esquerdo do robô 2x2. Encostar
    na borda é permitido, como em Retangulo.sobrepoe no projeto original.
    """
    tamanho = ambiente.TAMANHO_ROBO
    for o in ambiente.obstaculos:
        inferior, superior = 0.0, 1.0
        for a, b, minimo, maximo in (
            (inicio[0], fim[0], o.x - tamanho, o.direita),
            (inicio[1], fim[1], o.y - tamanho, o.topo),
        ):
            delta = b - a
            if delta == 0:
                if not minimo < a < maximo:
                    break
            else:
                t1, t2 = sorted(((minimo - a) / delta, (maximo - a) / delta))
                inferior = max(inferior, t1)
                superior = min(superior, t2)
                if inferior >= superior:
                    break
        else:
            if inferior < superior:
                return True
    return False


def componentes(grafo):
    restantes = set(grafo.vertices)
    tamanhos = []
    while restantes:
        pilha = [next(iter(restantes))]
        restantes.remove(pilha[0])
        total = 0
        while pilha:
            atual = pilha.pop()
            total += 1
            for vizinho, _ in grafo.lista_adjacencia[atual]:
                if vizinho in restantes:
                    restantes.remove(vizinho)
                    pilha.append(vizinho)
        tamanhos.append(total)
    return sorted(tamanhos, reverse=True)


def auditar(ambiente, grafo, bfs, dfs):
    """Valida integridade, custo euclidiano e colisões sem mudar o grafo."""
    erros = []
    for v, pos in grafo.vertices.items():
        if not ambiente.robo_livre(*pos):
            erros.append(f'Vertice em colisao: {v}')
    for a, lista in grafo.lista_adjacencia.items():
        assert len(lista) == len({b for b, _ in lista})
        for b, peso in lista:
            assert (a, peso) in grafo.lista_adjacencia[b]
            assert isclose(peso, hypot(*(x-y for x, y in zip(grafo.vertices[a], grafo.vertices[b]))))
            if str(a) < str(b) and colide_exato(ambiente, grafo.vertices[a], grafo.vertices[b]):
                erros.append(f'Aresta em colisao: {a} -> {b}')
    assert bfs.encontrou_caminho == dfs.encontrou_caminho
    for busca in (bfs, dfs):
        assert len(busca.ordem_visita) == len(set(busca.ordem_visita))
        if busca.encontrou_caminho:
            assert busca.caminho[0] == 'S' and busca.caminho[-1] == 'G'
            for a, b in zip(busca.caminho, busca.caminho[1:]):
                assert any(v == b for v, _ in grafo.lista_adjacencia[a])
                if colide_exato(ambiente, grafo.vertices[a], grafo.vertices[b]):
                    erros.append(f'Caminho em colisao: {a} -> {b}')
        else:
            assert busca.caminho == []
    if bfs.encontrou_caminho:
        assert len(bfs.caminho) <= len(dfs.caminho)
    return erros


if __name__ == '__main__':
    from mapa.ambiente import Ambiente
    from mapa.validacao import gerar_ambiente_validado
    from grafo.prm.construtor import ConstrutorPRM
    from buscas.buscas import Buscas
    ambiente = Ambiente(seed=101)
    gerar_ambiente_validado(ambiente)
    for n in (50, 100, 200, 500):
        g = ConstrutorPRM(ambiente, n, 5).construir()
        b, d = Buscas(g).bfs(), Buscas(g).dfs()
        print(n, g.quantidade_arestas(), b.encontrou_caminho, b.vertices_visitados,
              d.vertices_visitados, b.vertices_no_caminho, d.vertices_no_caminho,
              auditar(ambiente, g, b, d))
