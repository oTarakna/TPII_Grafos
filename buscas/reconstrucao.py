"""Reconstrução de caminhos a partir de predecessores de BFS/DFS."""

from typing import Hashable


def reconstruir_caminho(
    predecessores: dict[Hashable, Hashable | None],
    inicio: Hashable,
    objetivo: Hashable,
) -> list[Hashable]:
    """Reconstrói início→objetivo; retorna lista vazia se não houver cadeia válida."""
    if objetivo not in predecessores or inicio not in predecessores:
        return []
    caminho = []
    visitados = set()
    atual: Hashable | None = objetivo
    while atual is not None:
        if atual in visitados or atual not in predecessores:
            return []
        visitados.add(atual)
        caminho.append(atual)
        if atual == inicio:
            caminho.reverse()
            return caminho
        atual = predecessores[atual]
    return []
