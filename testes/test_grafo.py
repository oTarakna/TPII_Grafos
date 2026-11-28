"""Testes da estrutura de grafo segundo o enunciado do trabalho."""

import math
import unittest

from grafo.grafo import Grafo


class TestGrafo(unittest.TestCase):
    def setUp(self):
        self.grafo = Grafo()
        self.grafo.adicionar_vertice("S", (0, 0))
        self.grafo.adicionar_vertice("A", (3, 4))
        self.grafo.adicionar_vertice("G", (6, 8))

    def test_vertices_criam_listas_de_adjacencia_vazias(self):
        self.assertEqual(self.grafo.quantidade_vertices(), 3)
        self.assertEqual(self.grafo.lista_adjacencia["S"], [])

    def test_aresta_e_bidirecional_com_peso_euclidiano(self):
        self.grafo.adicionar_aresta("S", "A")

        self.assertEqual(self.grafo.vizinhos("S"), [("A", 5.0)])
        self.assertEqual(self.grafo.vizinhos("A"), [("S", 5.0)])
        self.assertEqual(self.grafo.quantidade_arestas(), 1)

    def test_aceita_peso_informado_e_calcula_metricas(self):
        self.grafo.adicionar_aresta("S", "A", peso=7.5)
        self.grafo.adicionar_aresta("A", "G")

        self.assertEqual(self.grafo.vizinhos("S"), [("A", 7.5)])
        self.assertEqual(self.grafo.quantidade_arestas(), 2)
        self.assertEqual(self.grafo.grau("A"), 2)
        self.assertTrue(math.isclose(self.grafo.grau_medio(), 4 / 3))

    def test_rejeita_aresta_duplicada_e_vertice_inexistente(self):
        self.grafo.adicionar_aresta("S", "A")
        with self.assertRaises(ValueError):
            self.grafo.adicionar_aresta("A", "S")
        with self.assertRaises(KeyError):
            self.grafo.adicionar_aresta("S", "X")


if __name__ == "__main__":
    unittest.main()
