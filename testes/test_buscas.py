"""Testes determinísticos das buscas BFS e DFS."""

import unittest

from buscas.buscas import Buscas
from grafo.grafo import Grafo


class TestBuscas(unittest.TestCase):
    def criar_grafo_conectado(self):
        grafo = Grafo()
        for identificador, coordenada in {
            "S": (0, 0), "A": (1, 0), "B": (0, 1),
            "C": (2, 0), "G": (3, 0), "X": (10, 10),
        }.items():
            grafo.adicionar_vertice(identificador, coordenada)
        grafo.adicionar_aresta("S", "A")
        grafo.adicionar_aresta("S", "B")
        grafo.adicionar_aresta("A", "C")
        grafo.adicionar_aresta("C", "G")
        grafo.adicionar_aresta("B", "G")
        return grafo

    def test_bfs_encontra_caminho_com_menos_arestas(self):
        grafo = self.criar_grafo_conectado()
        resultado = Buscas(grafo).bfs()

        self.assertTrue(resultado.encontrou_caminho)
        self.assertEqual(resultado.caminho, ["S", "B", "G"])
        self.assertEqual(resultado.vertices_no_caminho, 3)
        self.assertEqual(resultado.predecessores["G"], "B")
        self.assertEqual(resultado.ordem_visita[0], "S")

    def test_dfs_encontra_caminho_e_registra_visitas(self):
        resultado = Buscas(self.criar_grafo_conectado()).dfs()

        self.assertTrue(resultado.encontrou_caminho)
        self.assertEqual(resultado.caminho[0], "S")
        self.assertEqual(resultado.caminho[-1], "G")
        self.assertEqual(resultado.vertices_visitados, len(resultado.ordem_visita))
        self.assertEqual(resultado.vertices_no_caminho, len(resultado.caminho))

    def test_dfs_registra_predecessor_do_ramo_explorado_em_grafo_com_ciclo(self):
        grafo = Grafo()
        grafo.adicionar_vertice("S", (0, 0))
        grafo.adicionar_vertice("A", (1, 0))
        grafo.adicionar_vertice("G", (1, 1))
        grafo.adicionar_aresta("S", "A")
        grafo.adicionar_aresta("S", "G")
        grafo.adicionar_aresta("A", "G")

        resultado = Buscas(grafo).dfs()

        self.assertEqual(resultado.ordem_visita, ["S", "A", "G"])
        self.assertEqual(resultado.predecessores["G"], "A")
        self.assertEqual(resultado.caminho, ["S", "A", "G"])

    def test_buscas_informam_quando_objetivo_nao_e_alcancavel(self):
        grafo = self.criar_grafo_conectado()

        for busca in (Buscas(grafo).bfs("S", "X"), Buscas(grafo).dfs("S", "X")):
            self.assertFalse(busca.encontrou_caminho)
            self.assertEqual(busca.caminho, [])
            self.assertIn("S", busca.ordem_visita)

    def test_buscas_nao_modificam_o_grafo(self):
        grafo = self.criar_grafo_conectado()
        adjacencia_antes = {v: lista.copy() for v, lista in grafo.lista_adjacencia.items()}

        Buscas(grafo).bfs()
        Buscas(grafo).dfs()

        self.assertEqual(grafo.lista_adjacencia, adjacencia_antes)


if __name__ == "__main__":
    unittest.main()
