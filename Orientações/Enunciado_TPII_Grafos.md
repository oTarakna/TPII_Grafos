```markdown
# UNIVERSIDADE FEDERAL DO AMAZONAS
**INSTITUTO DE CIÊNCIAS EXATAS E TECNOLOGIA**  
**Curso:** Engenharia de Software  
**Disciplina:** Algoritmos e Estruturas de Dados II  

## Trabalho Prático II
### Planejamento de Caminhos para Robôs Móveis com Grafos e PRM Simplificado

---

## 1 Objetivo

O objetivo deste trabalho é aplicar os conceitos estudados sobre grafos em um problema de planejamento de caminhos para robôs móveis.

O sistema deverá representar um ambiente bidimensional contendo obstáculos, construir automaticamente um grafo utilizando uma versão simplificada do algoritmo *Probabilistic Roadmap* (PRM) e utilizar algoritmos de busca para determinar um caminho entre uma posição inicial e uma posição objetivo.

O trabalho deverá explorar, na prática, conceitos como:
* vértices;
* arestas;
* grafos não direcionados;
* grafos ponderados;
* lista de adjacência;
* conectividade;
* busca em largura;
* busca em profundidade;
* caminhos em grafos;
* custo de caminhos;
* representação e exploração de grafos.

---

## 2 Descrição Geral

Considere um robô móvel que precisa se deslocar em um ambiente bidimensional contendo regiões livres e obstáculos.

O ambiente deverá possuir:
* uma posição inicial $S$;
* uma posição objetivo $G$;
* regiões livres;
* obstáculos.

Exemplo conceitual:

```text
+-----------------------------------+
|                                G  |
|                                   |
|        ########                   |
|        ########                   |
|                      ######       |
|                      ######       |
|            #########              |
|            #########              |
|   S                               |
+-----------------------------------+

```

*Figura 1: Exemplo conceitual do mapa 2D.*

O robô não pode atravessar os obstáculos.

O problema consiste em construir um grafo que represente possíveis caminhos pelo espaço livre e utilizar algoritmos de busca para encontrar uma sequência de movimentos entre $S$ e $G$.

---

## 3 Representação do Ambiente

O ambiente deverá possuir dimensão:

$$100 \times 100$$

As coordenadas devem estar no intervalo:

$$0 \le x \le 100$$

$$0 \le y \le 100$$

Sugere-se utilizar:

$$S = (5, 5)$$

e

$$G = (95, 95)$$

Outras posições poderão ser utilizadas desde que sejam mantidas as mesmas condições experimentais.

---

## 4 Geração dos Obstáculos

O mapa deverá ser gerado automaticamente.

Os obstáculos deverão ser preferencialmente representados por retângulos, definidos por:

* posicao x
* posicao y
* largura
* altura

Por exemplo:

```python
obstaculo = {
    "x": 30,
    "y": 40,
    "largura": 15,
    "altura": 10
}

```

Esse obstáculo ocupa uma região equivalente a:

$$30 \le x \le 45$$

e

$$40 \le y \le 50$$

### Parâmetros recomendados

* **Dimensão do ambiente:** $100 \times 100$
* **Quantidade de obstáculos:** 10
* **Largura mínima:** 8
* **Largura máxima:** 20
* **Altura mínima:** 8
* **Altura máxima:** 20

Os obstáculos:

* não podem ocupar a posição inicial;
* não podem ocupar a posição objetivo;
* não devem ser gerados completamente fora dos limites do ambiente.

---

## 5 Geração Aleatória e Seed

A geração dos obstáculos deverá utilizar números aleatórios. Entretanto, para garantir a reprodução dos experimentos, deverá ser utilizada uma semente de geração aleatória.

Por exemplo:

```python
random.seed(101)

```

Cada grupo receberá uma seed diferente.

Exemplo:

* Grupo 1 $\rightarrow$ seed 101
* Grupo 2 $\rightarrow$ seed 102
* Grupo 3 $\rightarrow$ seed 103
* Grupo 4 $\rightarrow$ seed 104

Sempre que a mesma seed for utilizada, o programa deverá produzir o mesmo mapa.

---

## 6 Validação do Mapa

A geração aleatória poderá produzir um ambiente no qual não exista nenhum caminho possível entre a origem e o destino.

Portanto, após gerar o mapa, o programa deverá verificar se existe pelo menos algum caminho livre entre:

$$S \rightarrow G$$

Essa verificação poderá ser realizada utilizando uma representação auxiliar do ambiente em forma de grade.

Caso não exista caminho, o mapa deverá ser descartado e outro deverá ser gerado.

O objetivo dessa etapa é garantir que todos os mapas utilizados nos experimentos possuam uma solução possível.

---

## 7 Construção do PRM

Após a geração do ambiente, deverá ser construído um *Probabilistic Roadmap* simplificado.

O PRM será utilizado para transformar o espaço livre em um grafo:

$$G = (V, E)$$

### 7.1 Amostragem dos vértices

O algoritmo deverá gerar aleatoriamente $N$ pontos no ambiente.

Cada ponto deverá ser representado por:

$$v_i = (x_i, y_i)$$

Um ponto somente poderá ser incluído no conjunto de vértices se estiver localizado em uma região livre.

Assim:

$$V = \{v_1, v_2, \dots, v_N\}$$

Além das amostras aleatórias, deverão fazer parte do conjunto de vértices:

* a posição inicial $S$;
* a posição objetivo $G$.

### 7.2 Quantidade inicial de amostras

Utilize inicialmente:

$$N = 100$$

Posteriormente, outros valores deverão ser utilizados nos experimentos.

---

## 8 Construção das Arestas

Para cada vértice $v_i$, deverão ser identificados seus $k$ vizinhos mais próximos.

Utilize inicialmente:

$$k = 5$$

Para cada candidato $v_j$, deverá ser verificado se existe conexão livre entre $v_i$ e $v_j$.

Uma aresta somente poderá ser criada quando o segmento entre os dois pontos não atravessar nenhum obstáculo.

Caso a conexão seja válida:

$$(v_i, v_j) \in E$$

O grafo deverá ser considerado não direcionado. Portanto:

$$(v_i, v_j) \in E \iff (v_j, v_i) \in E$$

---

## 9 Verificação de Colisão

Antes de adicionar uma aresta, o programa deverá verificar se o segmento entre os vértices atravessa algum obstáculo.

Considere:

$$A = (x_1, y_1)$$

e

$$B = (x_2, y_2)$$

Uma implementação simplificada poderá gerar pontos intermediários ao longo do segmento:

$$P(\alpha) = A + \alpha(B - A)$$

onde:

$$0 < \alpha < 1$$

Se qualquer ponto intermediário estiver dentro de um obstáculo, a aresta não poderá ser adicionada ao grafo.

---

## 10 Peso das Arestas

Cada aresta deverá possuir um peso correspondente à distância euclidiana entre seus vértices.

Dados:

$$A = (x_1, y_1)$$

e

$$B = (x_2, y_2)$$

o peso será:

$$w(A, B) = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$$

Portanto, o grafo construído pelo PRM será um:

**grafo não direcionado e ponderado.**

---

## 11 Representação do Grafo

O grafo deverá obrigatoriamente ser representado utilizando uma lista de adjacência.

Exemplo:

```text
0 -> (3, 10.5), (7, 14.2)
1 -> (2, 8.1), (5, 11.4)
2 -> (1, 8.1), (8, 6.7)

```

Para cada vizinho deverão ser armazenados:

* o vértice adjacente;
* o peso da aresta.

A estrutura deverá ser construída pelos próprios alunos.

Não será permitido utilizar bibliotecas prontas de grafos para implementar as operações principais.

---

## 12 Busca em Largura - BFS

O programa deverá implementar a Busca em Largura - *Breadth-First Search* (BFS).

A busca deverá partir do vértice correspondente à posição inicial $S$ e tentar alcançar $G$.

Durante a execução deverão ser registrados:

* ordem de visita dos vértices;
* quantidade de vértices visitados;
* caminho encontrado;
* quantidade de vértices no caminho.

O caminho deverá ser reconstruído utilizando a relação de predecessores.

---

## 13 Busca em Profundidade - DFS

O programa também deverá implementar a Busca em Profundidade - *Depth-First Search* (DFS).

A busca deverá utilizar o mesmo grafo utilizado pela BFS.

Deverão ser registrados:

* ordem de visita;
* quantidade de vértices visitados;
* caminho encontrado;
* quantidade de vértices no caminho.

---

## 14 Comparação BFS $\times$ DFS

As duas buscas deverão ser executadas utilizando exatamente o mesmo grafo.

O grupo deverá comparar:

| Métrica | BFS | DFS |
| --- | --- | --- |
| Encontrou caminho? |  |  |
| Vértices visitados |  |  |
| Vértices no caminho |  |  |
| Distância total do caminho |  |  |
| Tempo de execução |  |  |

O grupo deverá discutir os resultados obtidos.

---

## 15 Visualização

O sistema deverá possuir uma representação gráfica do ambiente.

A visualização deverá apresentar, no mínimo:

* obstáculos;
* vértices do PRM;
* arestas do grafo;
* posição inicial;
* posição objetivo;
* caminho encontrado.

Exemplo conceitual:

```text
      o-----o
     /       \
S---o   ####  o
    |   ####   \
    o---o-------G
     \ /
      o

```

Recomenda-se o uso de `matplotlib` para produzir a visualização.

---

## 16 Experimentos

Após concluir o sistema, deverão ser executados experimentos variando a quantidade de amostras do PRM.

Utilize:

$$N = 50, \quad N = 100, \quad N = 200, \quad N = 500$$

Para cada valor de $N$, registre:

* número de vértices;
* número de arestas;
* grau médio dos vértices;
* se foi possível encontrar caminho;
* quantidade de vértices visitados pela BFS;
* quantidade de vértices visitados pela DFS;
* tamanho do caminho encontrado;
* distância total do caminho;
* tempo de construção do grafo;
* tempo de execução das buscas.

---

## 17 Tabela de Resultados

Os resultados deverão ser apresentados em uma tabela semelhante a:

| $N$ | Vértices | Arestas | BFS visit. | DFS visit. | Caminho BFS | Caminho DFS |
| --- | --- | --- | --- | --- | --- | --- |
| 50 |  |  |  |  |  |  |
| 100 |  |  |  |  |  |  |
| 200 |  |  |  |  |  |  |
| 500 |  |  |  |  |  |  |

O grupo deverá analisar como a quantidade de amostras influencia a conectividade do grafo e a capacidade de encontrar caminhos.

---

## 18 Questões para Análise

O relatório deverá responder:

a) Qual é a relação entre a quantidade de amostras e a quantidade de arestas do grafo?

b) Um número maior de amostras sempre garante um caminho melhor?

c) Em algum experimento existia fisicamente um caminho no mapa, mas o PRM não conseguiu representá-lo? Explique por que isso pode ocorrer.

d) Qual algoritmo visitou mais vértices, BFS ou DFS?

e) BFS e DFS sempre encontram o mesmo caminho?

f) Qual algoritmo encontrou o menor caminho em número de arestas?

g) O menor caminho em número de arestas necessariamente possui a menor distância geométrica? Justifique.

h) Qual é a influência do parâmetro $k$ na conectividade do grafo?

i) O que pode ocorrer se $k$ for muito pequeno?

j) O que pode ocorrer se $k$ for muito grande?

---

## 19 Organização Sugerida do Projeto

Uma possível organização é:

```text
projeto/
|-- mapa.py
|-- grafo.py
|-- prm.py
|-- buscas.py
|-- visualizacao.py
|-- experimentos.py
|-- main.py
|-- README.md

```

* **`mapa.py`**
* geração do ambiente;
* geração dos obstáculos;
* teste de pontos livres;
* verificação de colisões.


* **`grafo.py`**
* estrutura do grafo;
* vértices;
* arestas;
* lista de adjacência.


* **`prm.py`**
* amostragem;
* cálculo dos vizinhos;
* criação das arestas.


* **`buscas.py`**
* BFS;
* DFS;
* reconstrução dos caminhos.


* **`visualizacao.py`**
* mapa;
* obstáculos;
* roadmap;
* caminhos.


* **`experimentos.py`**
* execução dos testes;
* coleta das métricas.



---

## 20 Requisitos Obrigatórios

O programa deverá possuir, no mínimo:

* geração automática do ambiente;
* obstáculos aleatórios;
* seed configurável;
* validação do mapa;
* geração das amostras do PRM;
* identificação dos vizinhos;
* detecção de colisão;
* construção das arestas;
* lista de adjacência;
* BFS;
* DFS;
* reconstrução do caminho;
* cálculo do custo do caminho;
* visualização;
* experimentos.

---

## 21 Restrições

Não será permitido utilizar bibliotecas prontas que implementem:

* grafos;
* BFS;
* DFS;
* PRM;
* planejamento de caminhos.

Bibliotecas poderão ser utilizadas para:

* geração de números aleatórios;
* cálculos matemáticos;
* visualização gráfica;
* medição de tempo.

---

## 22 Entregáveis

Cada grupo deverá entregar:

1. **Código-fonte**
Todo o código utilizado no projeto.
2. **README**
Contendo:
* instruções de execução;
* integrantes;
* seed utilizada;
* dependências necessárias;
* descrição da organização do projeto.


3. **Relatório**
O relatório deverá conter:
4. introdução;
5. descrição do problema;
6. representação do grafo;
7. implementação do PRM;
8. implementação das buscas;
9. experimentos;
10. tabelas e gráficos;
11. discussão dos resultados;
12. conclusões.


13. **Imagens**
Devem ser apresentadas imagens de pelo menos:
* mapa gerado;
* PRM construído;
* caminho encontrado pela BFS;
* caminho encontrado pela DFS.



---

## 23 Defesa do Trabalho

Todos os integrantes deverão participar da defesa.

Durante a defesa poderão ser solicitadas atividades como:

* explicar uma função do programa;
* identificar como o grafo é armazenado;
* mostrar como uma aresta é criada;
* explicar a BFS;
* explicar a DFS;
* alterar a posição inicial;
* alterar a posição objetivo;
* mudar o número de amostras;
* alterar o valor de $k$;
* executar o programa com uma nova seed;
* interpretar os resultados produzidos.

A nota da defesa poderá ser individual.

---

## 24 Critérios de Avaliação

| Critério | Pontuação |
| --- | --- |
| Geração e representação do ambiente | 1,0 |
| Construção do grafo e lista de adjacência | 1,5 |
| Implementação do PRM simplificado | 2,0 |
| Implementação da BFS | 1,0 |
| Implementação da DFS | 1,0 |
| Visualização do ambiente e caminhos | 1,0 |
| Experimentos e análise dos resultados | 1,0 |
| Organização e qualidade do código | 0,5 |
| Defesa do trabalho | 1,0 |
| **Total** | **10,0** |

---

## 25 Desafio Opcional

Como extensão, o grupo poderá implementar o algoritmo de Dijkstra sobre o mesmo grafo.

Nesse caso, deverá comparar:

$$\text{BFS} \times \text{DFS} \times \text{Dijkstra}$$

Como as arestas possuem pesos correspondentes à distância euclidiana, Dijkstra poderá ser utilizado para encontrar o caminho com menor custo total.

A análise deverá verificar se:

* o caminho com menor número de arestas;
* e o caminho com menor distância percorrida

são necessariamente iguais.

---

## 26 Resultado Esperado

Ao final do trabalho, o sistema deverá executar aproximadamente o seguinte fluxo:

```text
Gerar mapa -> Gerar obstáculos -> Validar ambiente
Amostrar pontos -> Construir PRM -> Construir grafo
BFS/DFS -> Reconstruir caminho -> Visualizar

```

O objetivo principal não é desenvolver um sistema completo de robótica, mas utilizar um problema de navegação como contexto para aplicar e compreender os conceitos fundamentais de grafos e algoritmos de busca.

```

```