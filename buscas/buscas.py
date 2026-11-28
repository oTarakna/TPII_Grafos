"""Busca em largura e profundidade sobre o Grafo do projeto."""

from collections import deque
from time import perf_counter
from dataclasses import dataclass
from typing import Hashable

from grafo.grafo import Grafo
from .reconstrucao import reconstruir_caminho


@dataclass
class ResultadoBusca:
    """Dados produzidos por uma busca para relatório e visualização."""

    encontrou_caminho: bool
    ordem_visita: list[Hashable]
    predecessores: dict[Hashable, Hashable | None]
    caminho: list[Hashable]
    tempo_execucao: float

    @property
    def vertices_visitados(self) -> int:
        return len(self.ordem_visita)

    @property
    def vertices_no_caminho(self) -> int:
        return len(self.caminho)


class Buscas:
    """Executa BFS e DFS sem modificar o grafo fornecido."""

    def __init__(self, grafo: Grafo) -> None:
        self.grafo = grafo

    def bfs(self, inicio: Hashable = "S", objetivo: Hashable = "G") -> ResultadoBusca:
        """Busca em largura usando uma fila FIFO."""
        self._validar_extremos(inicio, objetivo)
        inicio_tempo = perf_counter()
        fila = deque([inicio])
        visitados = {inicio}
        ordem = []
        predecessores = {inicio: None}

        while fila:
            atual = fila.popleft()
            ordem.append(atual)
            if atual == objetivo:
                break
            for vizinho, _peso in self.grafo.lista_adjacencia[atual]:
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    predecessores[vizinho] = atual
                    fila.append(vizinho)

        tempo = perf_counter() - inicio_tempo
        caminho = reconstruir_caminho(predecessores, inicio, objetivo)
        return ResultadoBusca(bool(caminho), ordem, predecessores, caminho, tempo)

    def dfs(self, inicio: Hashable = "S", objetivo: Hashable = "G") -> ResultadoBusca:
        """Busca em profundidade iterativa usando uma pilha LIFO."""
        self._validar_extremos(inicio, objetivo)
        inicio_tempo = perf_counter()
        pilha = [(inicio, None)]
        ordem = []
        predecessores: dict[Hashable, Hashable | None] = {}

        while pilha:
            atual, predecessor = pilha.pop()
            if atual in predecessores:
                continue
            # Registra o predecessor apenas quando o vértice é visitado.
            predecessores[atual] = predecessor
            ordem.append(atual)
            if atual == objetivo:
                break
            # Inverter preserva na DFS a ordem em que os vizinhos foram armazenados.
            for vizinho, _peso in reversed(self.grafo.lista_adjacencia[atual]):
                if vizinho not in predecessores:
                    pilha.append((vizinho, atual))

        tempo = perf_counter() - inicio_tempo
        caminho = reconstruir_caminho(predecessores, inicio, objetivo)
        return ResultadoBusca(bool(caminho), ordem, predecessores, caminho, tempo)

    def _validar_extremos(self, inicio: Hashable, objetivo: Hashable) -> None:
        if inicio not in self.grafo.vertices:
            raise KeyError(f"Vértice inicial inexistente: {inicio!r}.")
        if objetivo not in self.grafo.vertices:
            raise KeyError(f"Vértice objetivo inexistente: {objetivo!r}.")
