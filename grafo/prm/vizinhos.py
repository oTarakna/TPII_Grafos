"""Seleção de vizinhos mais próximos para vértices de um PRM."""

from math import hypot
from typing import Hashable

from grafo.grafo import Grafo


class SeletorVizinhos:
    """Calcula os k vizinhos mais próximos sem criar arestas no grafo."""

    K_PADRAO = 5

    def __init__(self, grafo: Grafo, k: int = K_PADRAO) -> None:
        if k < 0:
            raise ValueError("k não pode ser negativo.")
        self.grafo = grafo
        self.k = k

    def para_vertice(self, identificador: Hashable) -> list[tuple[Hashable, float]]:
        """Retorna até k pares (ID do vizinho, distância), em ordem crescente."""
        if identificador not in self.grafo.vertices:
            raise KeyError(f"Vértice inexistente: {identificador!r}.")
        origem = self.grafo.vertices[identificador]
        candidatos = []
        for outro_id, coordenada in self.grafo.vertices.items():
            if outro_id == identificador:
                continue
            distancia = hypot(coordenada[0] - origem[0], coordenada[1] - origem[1])
            candidatos.append((outro_id, distancia))
        candidatos.sort(key=lambda item: (item[1], str(item[0])))
        return candidatos[:self.k]

    def para_todos(self) -> dict[Hashable, list[tuple[Hashable, float]]]:
        """Retorna os k vizinhos de cada vértice, sem alterar a lista de adjacência."""
        return {
            identificador: self.para_vertice(identificador)
            for identificador in self.grafo.vertices
        }
