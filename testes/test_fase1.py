"""Testes básicos da Fase 1: ambiente, obstáculos, seed e conectividade."""

import unittest

from mapa.ambiente import Ambiente, Retangulo
from mapa.validacao import existe_caminho, gerar_ambiente_validado


class TestAmbiente(unittest.TestCase):
    def test_gera_quantidade_e_dimensoes_dos_obstaculos(self):
        ambiente = Ambiente(seed=101)
        obstaculos = ambiente.gerar_obstaculos()

        self.assertEqual(len(obstaculos), 10)
        for obstaculo in obstaculos:
            self.assertTrue(8 <= obstaculo.largura <= 20)
            self.assertTrue(8 <= obstaculo.altura <= 20)
            self.assertGreaterEqual(obstaculo.x, 0)
            self.assertGreaterEqual(obstaculo.y, 0)
            self.assertLessEqual(obstaculo.direita, ambiente.largura)
            self.assertLessEqual(obstaculo.topo, ambiente.altura)

    def test_mesma_seed_reproduz_obstaculos(self):
        primeiro = Ambiente(seed=101).gerar_obstaculos()
        segundo = Ambiente(seed=101).gerar_obstaculos()

        self.assertEqual(primeiro, segundo)

    def test_robo_2x2_detecta_colisao_e_limite(self):
        ambiente = Ambiente(quantidade_obstaculos=0)
        ambiente.obstaculos = [Retangulo(10, 10, 8, 8)]

        self.assertTrue(ambiente.robo_livre(7, 10))
        self.assertFalse(ambiente.robo_livre(9, 10))
        self.assertFalse(ambiente.robo_livre(99, 10))


class TestValidacao(unittest.TestCase):
    def test_grade_detecta_mapa_livre_e_mapa_bloqueado(self):
        ambiente = Ambiente(quantidade_obstaculos=0)
        self.assertTrue(existe_caminho(ambiente))

        # Parede horizontal atravessando toda a largura: o robô 2x2 não passa.
        ambiente.obstaculos = [Retangulo(0, 49, 100, 2)]
        self.assertFalse(existe_caminho(ambiente))

    def test_geracao_validada_deixa_caminho_livre(self):
        ambiente = Ambiente(seed=101)
        obstaculos = gerar_ambiente_validado(ambiente)

        self.assertEqual(len(obstaculos), 10)
        self.assertTrue(existe_caminho(ambiente))


if __name__ == "__main__":
    unittest.main()
