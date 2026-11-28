"""Detecção modular de colisão em conexões do PRM."""

from math import hypot, ceil
from typing import Hashable

from grafo.grafo import Grafo
from mapa.ambiente import Ambiente


class VerificadorColisao:
    """Verifica se a trajetória retilínea do robô 2x2 está livre."""

    ESPACAMENTO_MAXIMO = 0.5

    def __init__(self, ambiente: Ambiente, espacamento: float = ESPACAMENTO_MAXIMO) -> None:
        if espacamento <= 0:
            raise ValueError("O espaçamento deve ser maior que zero.")
        self.ambiente = ambiente
        self.espacamento = espacamento

    def conexao_livre(
        self,
        inicio: tuple[float, float],
        fim: tuple[float, float],
    ) -> bool:
        """Checa pontos ao longo do segmento como posições do canto do robô."""
        distancia = hypot(fim[0] - inicio[0], fim[1] - inicio[1])
        passos = max(1, ceil(distancia / self.espacamento))
        for indice in range(passos + 1):
            fracao = indice / passos
            x = inicio[0] + fracao * (fim[0] - inicio[0])
            y = inicio[1] + fracao * (fim[1] - inicio[1])
            if not self.ambiente.robo_livre(x, y):
                return False
        return True

    def aresta_livre(self, grafo: Grafo, origem: Hashable, destino: Hashable) -> bool:
        """Versão que recebe IDs de vértices existentes no grafo."""
        if origem not in grafo.vertices:
            raise KeyError(f"Vértice inexistente: {origem!r}.")
        if destino not in grafo.vertices:
            raise KeyError(f"Vértice inexistente: {destino!r}.")
        return self.conexao_livre(grafo.vertices[origem], grafo.vertices[destino])
