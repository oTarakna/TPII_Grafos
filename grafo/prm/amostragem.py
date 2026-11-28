"""Amostragem de vértices livres para o PRM simplificado."""

from grafo.grafo import Grafo
from mapa.ambiente import Ambiente
from mapa.seed import GeradorSeed


class AmostradorPRM:
    """Gera N amostras aleatórias válidas e inclui S e G no grafo."""

    AMOSTRAS_PADRAO = 100
    MAX_TENTATIVAS_POR_AMOSTRA = 10_000

    def __init__(self, ambiente: Ambiente, quantidade: int = AMOSTRAS_PADRAO) -> None:
        if quantidade < 0:
            raise ValueError("A quantidade de amostras não pode ser negativa.")
        self.ambiente = ambiente
        self.quantidade = quantidade
        self._gerador = GeradorSeed(ambiente.seed)
        self.grafo = Grafo()
        self.amostras: list[tuple[float, float]] = []

    def amostrar(self) -> Grafo:
        """Monta um grafo com S, G e até N pontos livres, sem coordenadas repetidas."""
        self.grafo = Grafo()
        self.amostras = []
        coordenadas = {tuple(map(float, self.ambiente.inicio)), tuple(map(float, self.ambiente.objetivo))}
        self.grafo.adicionar_vertice("S", self.ambiente.inicio)
        self.grafo.adicionar_vertice("G", self.ambiente.objetivo)

        amostra_id = 0
        for _ in range(self.quantidade):
            for _tentativa in range(self.MAX_TENTATIVAS_POR_AMOSTRA):
                x = self._gerador.real(0, self.ambiente.largura - self.ambiente.TAMANHO_ROBO)
                y = self._gerador.real(0, self.ambiente.altura - self.ambiente.TAMANHO_ROBO)
                ponto = (x, y)
                if ponto in coordenadas or not self.ambiente.robo_livre(x, y):
                    continue
                coordenadas.add(ponto)
                self.amostras.append(ponto)
                self.grafo.adicionar_vertice(amostra_id, ponto)
                amostra_id += 1
                break
            else:
                raise RuntimeError(
                    f"Não foi possível gerar {self.quantidade} amostras livres únicas."
                )
        return self.grafo
