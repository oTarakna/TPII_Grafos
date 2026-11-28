"""Representação lógica do ambiente e geração de obstáculos retangulares."""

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

    def _retangulo_robo(self, x: float, y: float) -> Retangulo:
        return Retangulo(x, y, self.TAMANHO_ROBO, self.TAMANHO_ROBO)
