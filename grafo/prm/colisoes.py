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
        # A amostragem pode pular uma interseção curta perto de um canto.
        # Confere também o segmento contínuo contra os retângulos expandidos
        # pelo tamanho do robô. Contato sem sobreposição continua permitido.
        tamanho = self.ambiente.TAMANHO_ROBO
        for obstaculo in self.ambiente.obstaculos:
            entrada, saida = 0.0, 1.0
            limites = (
                (obstaculo.x - tamanho, obstaculo.direita),
                (obstaculo.y - tamanho, obstaculo.topo),
            )
            for eixo, (minimo, maximo) in enumerate(limites):
                delta = fim[eixo] - inicio[eixo]
                if delta == 0:
                    if not minimo < inicio[eixo] < maximo:
                        break
                else:
                    t1 = (minimo - inicio[eixo]) / delta
                    t2 = (maximo - inicio[eixo]) / delta
                    entrada = max(entrada, min(t1, t2))
                    saida = min(saida, max(t1, t2))
                    if entrada >= saida:
                        break
            else:
                if entrada < saida:
                    return False
        return True

    def aresta_livre(self, grafo: Grafo, origem: Hashable, destino: Hashable) -> bool:
        """Versão que recebe IDs de vértices existentes no grafo."""
        if origem not in grafo.vertices:
            raise KeyError(f"Vértice inexistente: {origem!r}.")
        if destino not in grafo.vertices:
            raise KeyError(f"Vértice inexistente: {destino!r}.")
        return self.conexao_livre(grafo.vertices[origem], grafo.vertices[destino])
