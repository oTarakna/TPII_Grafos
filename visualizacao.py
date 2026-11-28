"""Visualização em Tkinter do mapa, do PRM e das buscas BFS e DFS."""

from dataclasses import dataclass
from queue import Empty, SimpleQueue
from threading import Thread
import tkinter as tk
from tkinter import ttk

from buscas.buscas import Buscas, ResultadoBusca
from buscas.metricas import MetricasBusca, calcular_metricas
from grafo.grafo import Grafo
from grafo.prm.construtor import ConstrutorPRM
from mapa.ambiente import Ambiente
from mapa.validacao import gerar_ambiente_validado


COR_FUNDO = "#eef2f6"
COR_MAPA = "#ffffff"
COR_TEXTO = "#18283c"
COR_SECUNDARIA = "#526579"
COR_OBSTACULO = "#35465c"
COR_ARESTA = "#c1cdd8"
COR_VERTICE = "#64788d"
COR_INICIO = "#087253"
COR_OBJETIVO = "#a33153"
COR_BFS = "#1558ad"
COR_DFS = "#ad4710"


@dataclass
class Cenario:
    ambiente: Ambiente
    grafo: Grafo
    bfs: ResultadoBusca
    dfs: ResultadoBusca


def gerar_cenario(seed: int, amostras: int, vizinhos: int) -> Cenario:
    ambiente = Ambiente(seed=seed)
    gerar_ambiente_validado(ambiente)
    grafo = ConstrutorPRM(ambiente, quantidade_amostras=amostras, k=vizinhos).construir()
    buscas = Buscas(grafo)
    return Cenario(ambiente, grafo, buscas.bfs(), buscas.dfs())


def descrever_busca(metricas: MetricasBusca) -> str:
    tempo = f"{metricas.tempo_execucao * 1000:.2f}".replace(".", ",")
    visitas = f"{metricas.vertices_visitados} visitados   ·   {tempo} ms"
    if not metricas.encontrou_caminho:
        return f"Sem caminho   ·   {visitas}"
    distancia = f"{metricas.distancia_total:.2f}".replace(".", ",")
    return f"{metricas.vertices_no_caminho} vértices no caminho   ·   Distância {distancia}\n{visitas}"


class VisualizadorPRM:
    def __init__(self, janela: tk.Tk) -> None:
        self.janela = janela
        self.cenario: Cenario | None = None
        self.resultados: SimpleQueue[Cenario | Exception] = SimpleQueue()

        janela.title("Planejamento de caminhos · PRM")
        janela.configure(background=COR_FUNDO)
        janela.geometry("960x740")
        janela.minsize(690, 530)
        janela.option_add("*Font", ("Segoe UI", 10))
        estilo = ttk.Style(janela)
        estilo.configure("TFrame", background=COR_FUNDO)
        estilo.configure("TLabel", background=COR_FUNDO, foreground=COR_TEXTO)
        estilo.configure("TCheckbutton", background=COR_FUNDO, foreground=COR_TEXTO)

        self.seed = tk.StringVar(value="101")
        self.amostras = tk.StringVar(value="100")
        self.vizinhos = tk.StringVar(value="5")
        self.mostrar_prm = tk.BooleanVar(value=True)
        self.mostrar_bfs = tk.BooleanVar(value=True)
        self.mostrar_dfs = tk.BooleanVar(value=True)
        self.estado = tk.StringVar(value="Preparando o mapa…")
        self.resumo_bfs = tk.StringVar()
        self.resumo_dfs = tk.StringVar()

        painel = ttk.Frame(janela, padding=(20, 14, 20, 12))
        painel.pack(fill="both", expand=True)
        painel.columnconfigure(0, weight=1)
        painel.rowconfigure(2, weight=1)

        ttk.Label(painel, text="Planejamento de caminhos", font=("Segoe UI", 21, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 8)
        )
        controles = ttk.Frame(painel)
        controles.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        for coluna, (rotulo, variavel) in enumerate(
            (("Seed", self.seed), ("Amostras (N)", self.amostras), ("Vizinhos (k)", self.vizinhos))
        ):
            ttk.Label(controles, text=rotulo).grid(row=0, column=coluna, sticky="w")
            entrada = ttk.Entry(controles, textvariable=variavel, width=13)
            entrada.grid(row=1, column=coluna, sticky="w", padx=(0, 12))
            entrada.bind("<Return>", lambda _evento: self.atualizar())
        self.botao = ttk.Button(controles, text="Gerar cenário", command=self.atualizar)
        self.botao.grid(row=1, column=3, sticky="w")

        self.canvas = tk.Canvas(painel, background=COR_MAPA, highlightthickness=1, highlightbackground="#cbd6e2")
        self.canvas.grid(row=2, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda _evento: self.desenhar())

        legenda = ttk.Frame(painel)
        legenda.grid(row=3, column=0, sticky="w", pady=(6, 2))
        for coluna, (texto, cor) in enumerate((
            ("■ Obstáculo", COR_OBSTACULO),
            ("● S  Início", COR_INICIO),
            ("● G  Objetivo", COR_OBJETIVO),
        )):
            ttk.Label(legenda, text=texto, foreground=cor).grid(row=0, column=coluna, padx=(0, 14))
        for coluna, (texto, variavel, cor) in enumerate((
            ("PRM", self.mostrar_prm, COR_VERTICE),
            ("BFS · linha contínua", self.mostrar_bfs, COR_BFS),
            ("DFS · linha tracejada", self.mostrar_dfs, COR_DFS),
        ), start=3):
            estilo_camadas = f"Camada{coluna}.TCheckbutton"
            estilo.configure(estilo_camadas, foreground=cor)
            ttk.Checkbutton(
                legenda, text=texto, variable=variavel,
                command=self.atualizar_camadas, style=estilo_camadas,
            ).grid(row=0, column=coluna, padx=(0, 10))

        resultados = ttk.Frame(painel)
        resultados.grid(row=4, column=0, sticky="ew", pady=(4, 2))
        for coluna, (nome, resumo, cor) in enumerate((
            ("BFS", self.resumo_bfs, COR_BFS), ("DFS", self.resumo_dfs, COR_DFS),
        )):
            resultados.columnconfigure(coluna, weight=1, uniform="buscas")
            ttk.Label(resultados, text=nome, foreground=cor, font=("Segoe UI", 10, "bold")).grid(
                row=0, column=coluna, sticky="w"
            )
            ttk.Label(resultados, textvariable=resumo).grid(row=1, column=coluna, sticky="w")
        self.rotulo_estado = ttk.Label(painel, textvariable=self.estado, foreground=COR_SECUNDARIA)
        self.rotulo_estado.grid(row=5, column=0, sticky="w", pady=(5, 0))
        janela.after(0, self.atualizar)

    def atualizar(self) -> None:
        if self.botao.instate(["disabled"]):
            return

        try:
            seed = int(self.seed.get())
            amostras = int(self.amostras.get())
            vizinhos = int(self.vizinhos.get())
        except ValueError:
            self.mostrar_erro("Informe números inteiros para a seed, N e k.")
            return
        if amostras < 0 or vizinhos < 0:
            self.mostrar_erro("N e k devem ser maiores ou iguais a zero.")
            return

        self.botao.state(["disabled"])
        self.rotulo_estado.configure(foreground=COR_SECUNDARIA)
        self.estado.set("Gerando mapa, PRM e caminhos…")
        Thread(target=self.calcular_cenario, args=(seed, amostras, vizinhos), daemon=True).start()
        self.janela.after(30, self.receber_cenario)

    def calcular_cenario(self, seed: int, amostras: int, vizinhos: int) -> None:
        # A thread de cálculo comunica o resultado sem acessar os widgets.
        try:
            self.resultados.put(gerar_cenario(seed, amostras, vizinhos))
        except Exception as erro:
            self.resultados.put(erro)

    def receber_cenario(self) -> None:
        try:
            resultado = self.resultados.get_nowait()
        except Empty:
            self.janela.after(30, self.receber_cenario)
            return

        self.botao.state(["!disabled"])
        if isinstance(resultado, Exception):
            self.mostrar_erro(f"Falha ao gerar o cenário. {resultado}")
            return

        self.cenario = resultado
        grafo = resultado.grafo
        self.resumo_bfs.set(descrever_busca(calcular_metricas(grafo, resultado.bfs)))
        self.resumo_dfs.set(descrever_busca(calcular_metricas(grafo, resultado.dfs)))
        self.estado.set(
            f"Seed {resultado.ambiente.seed}   ·   "
            f"{grafo.quantidade_vertices()} vértices   ·   {grafo.quantidade_arestas()} arestas"
        )
        self.desenhar()

    def mostrar_erro(self, mensagem: str) -> None:
        self.rotulo_estado.configure(foreground=COR_OBJETIVO)
        self.estado.set(mensagem)

    def atualizar_camadas(self) -> None:
        for tag, mostrar in (
            ("prm", self.mostrar_prm),
            ("bfs", self.mostrar_bfs),
            ("dfs", self.mostrar_dfs),
        ):
            self.canvas.itemconfigure(tag, state="normal" if mostrar.get() else "hidden")

    def desenhar(self) -> None:
        canvas = self.canvas
        canvas.delete("all")
        if self.cenario is None:
            return

        cenario = self.cenario
        ambiente, grafo = cenario.ambiente, cenario.grafo
        margem = 35
        largura, altura = canvas.winfo_width(), canvas.winfo_height()
        if min(largura, altura) <= 2 * margem:
            return
        escala = min(
            (largura - 2 * margem) / ambiente.largura,
            (altura - 2 * margem) / ambiente.altura,
        )
        esquerda = (largura - ambiente.largura * escala) / 2
        base = (altura + ambiente.altura * escala) / 2

        def projetar(x: float, y: float) -> tuple[float, float]:
            return esquerda + x * escala, base - y * escala

        x0, y0 = projetar(0, 0)
        x1, y1 = projetar(ambiente.largura, ambiente.altura)
        canvas.create_rectangle(x0, y1, x1, y0, outline="#9caec0")
        for divisao in range(1, 10):
            x = x0 + (x1 - x0) * divisao / 10
            y = y0 + (y1 - y0) * divisao / 10
            canvas.create_line(x, y0, x, y1, fill="#edf2f7")
            canvas.create_line(x0, y, x1, y, fill="#edf2f7")
        canvas.create_text(x0 - 5, y0 + 6, text="0", anchor="ne", fill=COR_SECUNDARIA)
        canvas.create_text(x1, y0 + 7, text=f"x = {ambiente.largura:g}", anchor="n", fill=COR_SECUNDARIA)
        canvas.create_text(x0, y1 - 7, text=f"y = {ambiente.altura:g}", anchor="sw", fill=COR_SECUNDARIA)

        for obstaculo in ambiente.obstaculos:
            inferior = projetar(obstaculo.x, obstaculo.y)
            superior = projetar(obstaculo.direita, obstaculo.topo)
            canvas.create_rectangle(*inferior, *superior, fill=COR_OBSTACULO, outline="", tags=("obstaculo",))

        posicoes = {vertice: projetar(*posicao) for vertice, posicao in grafo.vertices.items()}
        desenhados = set()
        for origem, vizinhos in grafo.lista_adjacencia.items():
            for destino, _ in vizinhos:
                if destino not in desenhados:
                    canvas.create_line(*posicoes[origem], *posicoes[destino], fill=COR_ARESTA, tags=("prm", "aresta"))
            desenhados.add(origem)

        for x, y in posicoes.values():
            canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=COR_VERTICE, outline="", tags=("prm", "vertice"))

        for tag, resultado, estilo in (
            ("bfs", cenario.bfs, {"fill": COR_BFS, "width": 5}),
            ("dfs", cenario.dfs, {"fill": COR_DFS, "width": 3, "dash": (7, 5)}),
        ):
            if len(resultado.caminho) >= 2:
                pontos = [coordenada for vertice in resultado.caminho for coordenada in posicoes[vertice]]
                canvas.create_line(*pontos, tags=(tag,), joinstyle="round", **estilo)

        for nome, cor in (("S", COR_INICIO), ("G", COR_OBJETIVO)):
            x, y = posicoes[nome]
            canvas.create_oval(x - 9, y - 9, x + 9, y + 9, fill=cor, outline="white", width=2, tags=("extremo",))
            canvas.create_text(x, y, text=nome, fill="white", font=("Segoe UI", 9, "bold"), tags=("extremo",))

        self.atualizar_camadas()


def main() -> None:
    janela = tk.Tk()
    VisualizadorPRM(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
