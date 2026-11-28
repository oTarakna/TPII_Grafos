"""Grafo não direcionado e ponderado com lista de adjacência própria."""

from math import hypot
from typing import Hashable


class Grafo:
    """Armazena coordenadas dos vértices e vizinhos com pesos das arestas."""

    def __init__(self) -> None:
        self.vertices: dict[Hashable, tuple[float, float]] = {}
        self.lista_adjacencia: dict[Hashable, list[tuple[Hashable, float]]] = {}

    def adicionar_vertice(
        self, identificador: Hashable, coordenada: tuple[float, float]
    ) -> None:
        """Adiciona um vértice com coordenada (x, y); rejeita ID duplicado."""
        if identificador in self.vertices:
            raise ValueError(f"O vértice {identificador!r} já existe.")
        if len(coordenada) != 2:
            raise ValueError("A coordenada do vértice deve conter x e y.")
        x, y = coordenada
        self.vertices[identificador] = (float(x), float(y))
        self.lista_adjacencia[identificador] = []

    def adicionar_aresta(
        self,
        origem: Hashable,
        destino: Hashable,
        peso: float | None = None,
    ) -> None:
        """Adiciona aresta bidirecional; por padrão usa distância euclidiana."""
        self._exigir_vertice(origem)
        self._exigir_vertice(destino)
        if origem == destino:
            raise ValueError("Não são permitidos laços de um vértice para si mesmo.")
        if peso is None:
            x1, y1 = self.vertices[origem]
            x2, y2 = self.vertices[destino]
            peso = hypot(x2 - x1, y2 - y1)
        if peso < 0:
            raise ValueError("O peso da aresta não pode ser negativo.")
        if self._vizinho_existe(origem, destino):
            raise ValueError(f"A aresta entre {origem!r} e {destino!r} já existe.")
        self.lista_adjacencia[origem].append((destino, float(peso)))
        self.lista_adjacencia[destino].append((origem, float(peso)))

    def vizinhos(self, identificador: Hashable) -> list[tuple[Hashable, float]]:
        """Retorna uma cópia dos vizinhos e pesos do vértice."""
        self._exigir_vertice(identificador)
        return self.lista_adjacencia[identificador].copy()

    def quantidade_vertices(self) -> int:
        return len(self.vertices)

    def quantidade_arestas(self) -> int:
        return sum(map(len, self.lista_adjacencia.values())) // 2

    def grau(self, identificador: Hashable) -> int:
        self._exigir_vertice(identificador)
        return len(self.lista_adjacencia[identificador])

    def grau_medio(self) -> float:
        quantidade = self.quantidade_vertices()
        if quantidade == 0:
            return 0.0
        return sum(map(len, self.lista_adjacencia.values())) / quantidade

    def _exigir_vertice(self, identificador: Hashable) -> None:
        if identificador not in self.vertices:
            raise KeyError(f"Vértice inexistente: {identificador!r}.")

    def _vizinho_existe(self, origem: Hashable, destino: Hashable) -> bool:
        return any(vizinho == destino for vizinho, _ in self.lista_adjacencia[origem])
