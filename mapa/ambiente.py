"""Representação lógica do ambiente e geração de obstáculos retangulares."""

from collections import deque
from dataclasses import dataclass
from .seed import GeradorSeed


@dataclass(frozen=True)
class Retangulo:
    """Retângulo axis-aligned definido pelo canto inferior esquerdo e dimensões."""

    x: float
    y: float
    largura: float
    altura: float

    @property
    def direita(self) -> float:
        return self.x + self.largura

    @property
    def topo(self) -> float:
        return self.y + self.altura

    def contem_ponto(self, x: float, y: float) -> bool:
        return self.x <= x <= self.direita and self.y <= y <= self.topo

    def sobrepoe(self, outro: "Retangulo") -> bool:
        return not (
            self.direita <= outro.x
            or outro.direita <= self.x
            or self.topo <= outro.y
            or outro.topo <= self.y
        )


class Ambiente:
    """Mapa bidimensional e seus obstáculos, gerados de forma reproduzível."""

    LARGURA_PADRAO = 100
    ALTURA_PADRAO = 100
    INICIO_PADRAO = (5, 5)
    OBJETIVO_PADRAO = (95, 95)
    TAMANHO_ROBO = 2
    QUANTIDADE_OBSTACULOS = 10
    DIMENSAO_MINIMA_OBSTACULO = 8
    DIMENSAO_MAXIMA_OBSTACULO = 20
    MAX_TENTATIVAS_POR_OBSTACULO = 10_000

    def __init__(
        self,
        largura: float = LARGURA_PADRAO,
        altura: float = ALTURA_PADRAO,
        inicio: tuple[float, float] = INICIO_PADRAO,
        objetivo: tuple[float, float] = OBJETIVO_PADRAO,
        quantidade_obstaculos: int = QUANTIDADE_OBSTACULOS,
        seed: int | None = None,
    ) -> None:
        if largura <= 0 or altura <= 0:
            raise ValueError("As dimensões do ambiente devem ser positivas.")
        if quantidade_obstaculos < 0:
            raise ValueError("A quantidade de obstáculos não pode ser negativa.")
        self.largura = largura
        self.altura = altura
        self.inicio = inicio
        self.objetivo = objetivo
        self.quantidade_obstaculos = quantidade_obstaculos
        self.seed = seed
        self._gerador = GeradorSeed(seed)
        self.obstaculos: list[Retangulo] = []
        self._validar_posicao_robo(*inicio)
        self._validar_posicao_robo(*objetivo)

    def _validar_posicao_robo(self, x: float, y: float) -> None:
        if x < 0 or y < 0 or x + self.TAMANHO_ROBO > self.largura or y + self.TAMANHO_ROBO > self.altura:
            raise ValueError("A área ocupada pelo robô deve caber dentro dos limites do ambiente.")

    def robo_livre(self, x: float, y: float) -> bool:
        """Retorna se o quadrado 2x2 em (x, y) está nos limites e sem colisões."""
        try:
            self._validar_posicao_robo(x, y)
        except ValueError:
            return False
        robo = Retangulo(x, y, self.TAMANHO_ROBO, self.TAMANHO_ROBO)
        return not any(robo.sobrepoe(obstaculo) for obstaculo in self.obstaculos)

    def ponto_livre(self, x: float, y: float) -> bool:
        """Verifica se um ponto é válido como posição do canto inferior esquerdo do robô."""
        return self.robo_livre(x, y)

    def gerar_obstaculos(self) -> list[Retangulo]:
        """Gera retângulos dentro do mapa, sem cobrir S ou G nem se sobrepor."""
        gerados: list[Retangulo] = []
        for _ in range(self.quantidade_obstaculos):
            for _tentativa in range(self.MAX_TENTATIVAS_POR_OBSTACULO):
                largura = self._gerador.inteiro(self.DIMENSAO_MINIMA_OBSTACULO, self.DIMENSAO_MAXIMA_OBSTACULO)
                altura = self._gerador.inteiro(self.DIMENSAO_MINIMA_OBSTACULO, self.DIMENSAO_MAXIMA_OBSTACULO)
                x = self._gerador.inteiro(0, int(self.largura - largura))
                y = self._gerador.inteiro(0, int(self.altura - altura))
                candidato = Retangulo(x, y, largura, altura)
                if candidato.contem_ponto(*self.inicio) or candidato.contem_ponto(*self.objetivo):
                    continue
                if any(candidato.sobrepoe(existente) for existente in gerados):
                    continue
                if any(candidato.sobrepoe(self._retangulo_robo(*pos)) for pos in (self.inicio, self.objetivo)):
                    continue
                gerados.append(candidato)
                break
            else:
                raise RuntimeError("Não foi possível posicionar todos os obstáculos sem colisões.")
        self.obstaculos = gerados
        return self.obstaculos.copy()

    def existe_caminho(self) -> bool:
        """Verifica em grade se o robô consegue alcançar G a partir de S.

        Cada posição inteira da grade representa o canto inferior esquerdo do
        robô 2x2. Movimentos permitidos na validação: uma unidade por vez,
        horizontal ou vertical.
        """
        inicio = (int(self.inicio[0]), int(self.inicio[1]))
        objetivo = (int(self.objetivo[0]), int(self.objetivo[1]))
        if inicio != self.inicio or objetivo != self.objetivo:
            raise ValueError("A validação em grade requer S e G em coordenadas inteiras.")
        if not self.robo_livre(*inicio) or not self.robo_livre(*objetivo):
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
                if vizinho not in visitadas and self.robo_livre(*vizinho):
                    visitadas.add(vizinho)
                    fila.append(vizinho)
        return False

    def gerar_ambiente_validado(self, max_tentativas: int = 100) -> list[Retangulo]:
        """Gera obstáculos até obter mapa conectando S a G, ou falha com limite."""
        if max_tentativas <= 0:
            raise ValueError("max_tentativas deve ser maior que zero.")
        for _ in range(max_tentativas):
            self.gerar_obstaculos()
            if self.existe_caminho():
                return self.obstaculos.copy()
        self.obstaculos = []
        raise RuntimeError(
            f"Não foi gerado um mapa válido após {max_tentativas} tentativas."
        )

    def _retangulo_robo(self, x: float, y: float) -> Retangulo:
        return Retangulo(x, y, self.TAMANHO_ROBO, self.TAMANHO_ROBO)
