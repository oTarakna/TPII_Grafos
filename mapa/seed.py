"""Criação e gerenciamento de geradores aleatórios com seed."""

import random


class GeradorSeed:
    """Encapsula um gerador próprio para manter resultados reproduzíveis."""

    def __init__(self, seed: int | None = None) -> None:
        self.seed = seed
        self._random = random.Random(seed)

    def inteiro(self, minimo: int, maximo: int) -> int:
        """Retorna inteiro no intervalo inclusivo [minimo, maximo]."""
        if minimo > maximo:
            raise ValueError("O limite mínimo não pode ser maior que o máximo.")
        return self._random.randint(minimo, maximo)

    def real(self, minimo: float, maximo: float) -> float:
        """Retorna número real no intervalo [minimo, maximo]."""
        if minimo > maximo:
            raise ValueError("O limite mínimo não pode ser maior que o máximo.")
        return self._random.uniform(minimo, maximo)
