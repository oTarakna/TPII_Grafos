# Planejamento de Caminhos com Grafos e PRM

Este projeto implementa uma simulação de planejamento de caminhos para um robô em um ambiente bidimensional com obstáculos. O programa gera um mapa reproduzível, constrói um grafo de caminhos possíveis usando uma versão simplificada do algoritmo PRM e executa buscas em largura (BFS) e profundidade (DFS) entre a posição inicial e o objetivo.

## Funcionalidades

- Geração de ambiente padrão de 100 × 100, com 10 obstáculos retangulares aleatórios e posições `S` e `G`.
- Seed configurável para reproduzir os obstáculos e as amostras do PRM.
- Validação do mapa em grade para gerar um cenário com caminho livre para o robô.
- Amostragem de pontos livres e conexão com até `k` vizinhos, verificando colisões.
- Grafo não direcionado e ponderado, armazenado em lista de adjacência; os pesos representam distâncias euclidianas.
- Execução de BFS e DFS no mesmo grafo, com reconstrução do caminho e métricas de visitas, distância e tempo.
- Interface gráfica para visualizar obstáculos, vértices, arestas e caminhos. É possível alterar seed, número de amostras (`N`) e vizinhos (`k`), além de mostrar ou ocultar as camadas.

## Pré-requisitos

- Python 3.10 ou superior.
- Tkinter disponível na instalação do Python. Em algumas distribuições Linux, o Tkinter precisa ser instalado pelo gerenciador de pacotes do sistema.

O código usa módulos da biblioteca padrão do Python, inclusive `tkinter`; o repositório não declara dependências externas nem contém arquivo de dependências. Não é necessário instalar pacotes Python com `pip`.

## Como obter o projeto

Clone o repositório e entre na pasta:

```bash
git clone https://github.com/oTarakna/TPII_Grafos.git
cd TPII_Grafos
```

## Executar a aplicação

Na raiz do projeto, execute:

```bash
python visualizacao.py
```

Se seu sistema usa `python3` para chamar o Python 3, use:

```bash
python3 visualizacao.py
```

A janela inicia com seed `101`, `N = 100` e `k = 5`. Clique em **Gerar cenário** para recalcular o mapa e as buscas com os valores informados. A visualização apresenta BFS em linha contínua e DFS em linha tracejada; os resumos exibem se houve caminho, vértices visitados, quantidade de vértices no caminho, distância total e tempo de busca.

## Testes automatizados

Os testes estão na pasta `testes`. Para executá-los a partir da raiz do projeto:

```bash
python -m unittest discover -s testes -v
```

## Observações

O número `N` corresponde às amostras aleatórias; os vértices `S` e `G` são adicionados além delas. BFS e DFS encontram caminhos no grafo construído, mas não garantem o caminho de menor distância geométrica.

# Experimentos

Este pacote contém a parte experimental, usando a seed **101**, N = 50, 100, 200 e 500 e k = 5. Há um experimento complementar de k = 1, 3, 5, 10 e 20, com N = 100.

## Executar experimentos

Python 3.10 ou superior. Experimentos e geração de HTML/SVG usam apenas biblioteca padrão. A interface original usa Tkinter.

```powershell
python -m unittest discover -s testes -v
python experimentos.py --seed 101
python gerar_relatorio.py
python visualizacao.py
```

Os três primeiros comandos são independentes da interface gráfica. Depois de gerar o HTML, abra-o no navegador e escolha Imprimir > Salvar como PDF (A4, gráficos de fundo habilitados, cabeçalhos/rodapés do navegador desabilitados).

Os dados são efetivamente recalculados; o tempo pode variar no seu computador. Um novo experimento sobrescreve os arquivos de `resultados` por padrão. Use `--saida outra_pasta` se quiser guardar uma rodada separada. O gerador do relatório lê `resultados/`.

## Equipe

- Davi Vitor Santos Mota
- Isabely Cristina Barbosa Beça
- Thiago Silva dos Santos
- Vicktor Eduardo Almeida Pinheiro
