"""Integra amostragem, vizinhos e colisões para construir o grafo PRM."""

from grafo.grafo import Grafo
from mapa.ambiente import Ambiente
from .amostragem import AmostradorPRM
from .colisoes import VerificadorColisao
from .vizinhos import SeletorVizinhos


class ConstrutorPRM:
    """Constrói roadmap não direcionado com conexões livres de colisão."""

    K_PADRAO = 5

    def __init__(
        self,
        ambiente: Ambiente,
        quantidade_amostras: int = AmostradorPRM.AMOSTRAS_PADRAO,
        k: int = K_PADRAO,
        espacamento_colisao: float = VerificadorColisao.ESPACAMENTO_MAXIMO,
    ) -> None:
        if k < 0:
            raise ValueError("k não pode ser negativo.")
        self.ambiente = ambiente
        self.quantidade_amostras = quantidade_amostras
        self.k = k
        self.espacamento_colisao = espacamento_colisao
        self.grafo: Grafo | None = None

    def construir(self) -> Grafo:
        """Gera vértices e conecta até k vizinhos se a trajetória for livre."""
        self.grafo = AmostradorPRM(
            self.ambiente, self.quantidade_amostras
        ).amostrar()
        seletor = SeletorVizinhos(self.grafo, self.k)
        verificador = VerificadorColisao(self.ambiente, self.espacamento_colisao)

        # Cada par é processado uma única vez; Grafo adiciona a aresta nos dois sentidos.
        pares_processados = set()
        for origem, vizinhos in seletor.para_todos().items():
            for destino, distancia in vizinhos:
                chave = frozenset((origem, destino))
                if chave in pares_processados:
                    continue
                pares_processados.add(chave)
                if verificador.aresta_livre(self.grafo, origem, destino):
                    self.grafo.adicionar_aresta(origem, destino, distancia)
        return self.grafo
