"""Casos geométricos e integração do protocolo de experimentação."""

import unittest
from auditoria_experimentos import colide_exato
from experimentos import medir_cenario
from grafo.prm.colisoes import VerificadorColisao
from mapa.ambiente import Ambiente, Retangulo


class TestExperimentos(unittest.TestCase):
    def setUp(self):
        self.ambiente = Ambiente(quantidade_obstaculos=0, seed=101)
        self.ambiente.obstaculos = [Retangulo(10, 10, 8, 8)]

    def test_segmento_cruza_obstaculo_entre_amostras(self):
        verificador = VerificadorColisao(self.ambiente, espacamento=100)
        self.assertFalse(verificador.conexao_livre((5, 12), (25, 12)))
        self.assertTrue(colide_exato(self.ambiente, (5,12), (25,12)))

    def test_canto_robo_e_contato_na_borda(self):
        verificador = VerificadorColisao(self.ambiente)
        self.assertFalse(verificador.conexao_livre((5, 9), (25, 9)))
        self.assertTrue(verificador.conexao_livre((5, 8), (25, 8)))
        self.assertTrue(verificador.conexao_livre((7, 9), (9, 7)))
        self.assertTrue(verificador.conexao_livre((5, 5), (5, 5)))
        self.assertFalse(verificador.conexao_livre((12, 12), (12, 12)))

    def test_cenario_sem_conexoes_nao_registra_distancia_zero(self):
        linha, bruto, detalhes = medir_cenario(self.ambiente, 5, 0, 2, 2)
        self.assertEqual(linha['vertices'], 7)
        self.assertEqual(linha['componentes'], 7)
        self.assertFalse(linha['bfs_encontrou'])
        self.assertIsNone(linha['bfs_distancia'])
        self.assertIsNone(linha['dfs_arestas_caminho'])
        self.assertEqual(len(bruto), 6)

    def test_mapa_livre_reprodutivel(self):
        ambiente = Ambiente(quantidade_obstaculos=0, seed=101)
        linha, _, detalhes = medir_cenario(ambiente, 20, 5, 2, 2)
        self.assertTrue(linha['bfs_encontrou'])
        self.assertLessEqual(linha['bfs_arestas_caminho'], linha['dfs_arestas_caminho'])
        self.assertAlmostEqual(linha['grau_medio'], 2*linha['arestas']/linha['vertices'])


if __name__ == '__main__':
    unittest.main()
