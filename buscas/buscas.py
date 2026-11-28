"""Busca em largura e profundidade sobre o Grafo do projeto."""

from collections import deque
from dataclasses import dataclass
from typing import Hashable

from grafo.grafo import Grafo


@dataclass
class ResultadoBusca:
    """Dados produzidos por uma busca para relatório e visualização."""

    encontrou_caminho: bool
    ordem_visita: list[Hashable]
    predecessores: dict[Hashable, Hashable | None]
    caminho: list[Hashable]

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

        caminho = self._reconstruir_caminho(predecessores, inicio, objetivo)
        return ResultadoBusca(bool(caminho), ordem, predecessores, caminho)

    def dfs(self, inicio: Hashable = "S", objetivo: Hashable = "G") -> ResultadoBusca:
        """Busca em profundidade iterativa usando uma pilha LIFO."""
        self._validar_extremos(inicio, objetivo)
        pilha = [inicio]
        visitados = {inicio}
        ordem = []
        predecessores = {inicio: None}

        while pilha:
            atual = pilha.pop()
            ordem.append(atual)
            if atual == objetivo:
                break
            # Inverter preserva na DFS a ordem em que os vizinhos foram armazenados.
            for vizinho, _peso in reversed(self.grafo.lista_adjacencia[atual]):
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    predecessores[vizinho] = atual
                    pilha.append(vizinho)

        caminho = self._reconstruir_caminho(predecessores, inicio, objetivo)
        return ResultadoBusca(bool(caminho), ordem, predecessores, caminho)

    def _validar_extremos(self, inicio: Hashable, objetivo: Hashable) -> None:
        if inicio not in self.grafo.vertices:
            raise KeyError(f"Vértice inicial inexistente: {inicio!r}.")
        if objetivo not in self.grafo.vertices:
            raise KeyError(f"Vértice objetivo inexistente: {objetivo!r}.")

    @staticmethod
    def _reconstruir_caminho(
        predecessores: dict[Hashable, Hashable | None],
        inicio: Hashable,
        objetivo: Hashable,
    ) -> list[Hashable]:
        if objetivo not in predecessores:
            return []
        caminho = []
        atual: Hashable | None = objetivo
        while atual is not None:
            caminho.append(atual)
            atual = predecessores[atual]
        caminho.reverse()
        return caminho if caminho and caminho[0] == inicio else []
