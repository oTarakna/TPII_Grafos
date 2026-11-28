"""Validação de conectividade do mapa usando busca em grade."""

from collections import deque


def existe_caminho(ambiente) -> bool:
    """Retorna se o robô pode alcançar o objetivo por movimentos ortogonais.

    Cada célula representa uma posição inteira do canto inferior esquerdo do
    robô. A ocupação e o limite físico do robô são verificados por Ambiente.
    """
    inicio = (int(ambiente.inicio[0]), int(ambiente.inicio[1]))
    objetivo = (int(ambiente.objetivo[0]), int(ambiente.objetivo[1]))
    if inicio != ambiente.inicio or objetivo != ambiente.objetivo:
        raise ValueError("A validação em grade requer S e G em coordenadas inteiras.")
    if not ambiente.robo_livre(*inicio) or not ambiente.robo_livre(*objetivo):
        return False

    fila = deque([inicio])
    visitadas = {inicio}
    movimentos = ((1, 0), (-1, 0), (0, 1), (0, -1))
    while fila:
        x, y = fila.popleft()
        if (x, y) == objetivo:
            return True
        for dx, dy in movimentos:
            vizinho = (x + dx, y + dy)
            if vizinho not in visitadas and ambiente.robo_livre(*vizinho):
                visitadas.add(vizinho)
                fila.append(vizinho)
    return False


def gerar_ambiente_validado(ambiente, max_tentativas: int = 100):
    """Regenera obstáculos até obter conectividade ou atingir o limite."""
    if max_tentativas <= 0:
        raise ValueError("max_tentativas deve ser maior que zero.")
    for _ in range(max_tentativas):
        ambiente.gerar_obstaculos()
        if existe_caminho(ambiente):
            return ambiente.obstaculos.copy()
    ambiente.obstaculos = []
    raise RuntimeError(
        f"Não foi gerado um mapa válido após {max_tentativas} tentativas."
    )
