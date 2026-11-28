"""Métricas calculadas a partir dos resultados de BFS/DFS."""

from dataclasses import dataclass
from typing import Hashable

from buscas.buscas import ResultadoBusca
from grafo.grafo import Grafo


@dataclass(frozen=True)
class MetricasBusca:
    encontrou_caminho: bool
    vertices_visitados: int
    vertices_no_caminho: int
    distancia_total: float
    tempo_execucao: float


def calcular_metricas(grafo: Grafo, resultado: ResultadoBusca) -> MetricasBusca:
    """Calcula distância do caminho e reúne contagens/tempo do resultado."""
    distancia = 0.0
    if resultado.encontrou_caminho:
        for origem, destino in zip(resultado.caminho, resultado.caminho[1:]):
            peso = _peso_aresta(grafo, origem, destino)
            distancia += peso
    return MetricasBusca(
        encontrou_caminho=resultado.encontrou_caminho,
        vertices_visitados=resultado.vertices_visitados,
        vertices_no_caminho=resultado.vertices_no_caminho,
        distancia_total=distancia,
        tempo_execucao=resultado.tempo_execucao,
    )


def _peso_aresta(grafo: Grafo, origem: Hashable, destino: Hashable) -> float:
    for vizinho, peso in grafo.lista_adjacencia[origem]:
        if vizinho == destino:
            return peso
    raise ValueError(f"O caminho contém uma aresta inexistente: {origem!r} -> {destino!r}.")
