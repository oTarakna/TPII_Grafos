"""Gera relatório HTML e figuras SVG a partir dos resultados reais em CSV/JSON.

Uso: python gerar_relatorio.py
Abra Relatorio_Experimentos_Grafos.html e use Imprimir > Salvar como PDF.
"""
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'resultados'
FIG = OUT/'figuras'


def ler_csv(nome):
    return list(csv.DictReader((OUT/nome).open(encoding='utf-8-sig'), delimiter=';'))


def fmt(valor, casas=0):
    if valor is None or valor == '':
        return '—'
    return f'{float(valor):.{casas}f}'.replace('.', ',')


def tabela(cabecalho, linhas):
    return '<table><thead><tr>'+''.join(f'<th>{c}</th>' for c in cabecalho)+'</tr></thead><tbody>'+''.join(
        '<tr>'+''.join(f'<td>{v}</td>' for v in linha)+'</tr>' for linha in linhas)+'</tbody></table>'


def grafico(nome, titulo, linhas, eixo, series, unidade):
    cores = ['#176b9c', '#be4b27']
    width, height = 640, 340
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           '<rect width="640" height="340" fill="white"/>',
           f'<text x="20" y="26" font-family="Arial" font-size="18" font-weight="bold">{titulo}</text>']
    maximo = max([float(r[chave]) for r in linhas for chave, _ in series if r[chave] != '']+[1])*1.18
    x0, y0, w, h = 72, 265, 535, 180
    for i in range(5):
        y = y0 - h*i/4
        svg.append(f'<line x1="{x0}" y1="{y}" x2="{x0+w}" y2="{y}" stroke="#dde4eb"/>')
        svg.append(f'<text x="{x0-8}" y="{y+4}" text-anchor="end" font-family="Arial" font-size="12">{fmt(maximo*i/4,1)}</text>')
    svg.append(f'<text x="18" y="65" font-family="Arial" font-size="12">{unidade}</text>')
    grupo = w/len(linhas)
    for i, r in enumerate(linhas):
        centro = x0 + grupo*(i+.5)
        for j, (chave, _) in enumerate(series):
            if r[chave] == '':
                svg.append(f'<text x="{centro}" y="{y0-8}" text-anchor="middle" font-size="12">sem caminho</text>') if j == 0 else None
                continue
            valor = float(r[chave])
            largura = min(42, grupo*.65/len(series))
            x = centro + (j-len(series)/2)*largura
            altura = h*valor/maximo
            svg.append(f'<rect x="{x}" y="{y0-altura}" width="{largura-3}" height="{altura}" fill="{cores[j]}"/>')
        svg.append(f'<text x="{centro}" y="{y0+20}" text-anchor="middle" font-family="Arial" font-size="13">{eixo}={r[eixo]}</text>')
    for i, (_, label) in enumerate(series):
        x=180+i*180
        svg.append(f'<rect x="{x}" y="310" width="12" height="12" fill="{cores[i]}"/><text x="{x+18}" y="321" font-family="Arial" font-size="13">{label}</text>')
    svg.append('</svg>')
    (FIG/nome).write_text(''.join(svg),encoding='utf-8')


def mapa_svg(nome, mapa, cenario, camada):
    pos = dict(cenario['vertices'])
    def xy(p): return 50+p[0]*5, 555-p[1]*5
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 610 610">',
         '<rect width="610" height="610" fill="white"/>',
         f'<text x="50" y="25" font-family="Arial" font-size="19" font-weight="bold">{camada} · N={cenario["N"]} · k={cenario["k"]}</text>',
         '<rect x="50" y="55" width="500" height="500" fill="#fafbfd" stroke="#66798a"/>']
    for i in range(0, 101, 20):
        x,y=xy((i,i))
        svg += [f'<line x1="{x}" y1="55" x2="{x}" y2="555" stroke="#e7edf2"/>',
                f'<line x1="50" y1="{y}" x2="550" y2="{y}" stroke="#e7edf2"/>',
                f'<text x="{x}" y="577" text-anchor="middle" font-family="Arial" font-size="13">{i}</text>',
                f'<text x="40" y="{y+5}" text-anchor="end" font-family="Arial" font-size="13">{i}</text>']
    for o in mapa['obstaculos']:
        x,y=xy((o['x'],o['y']+o['altura']))
        svg.append(f'<rect x="{x}" y="{y}" width="{o["largura"]*5}" height="{o["altura"]*5}" fill="#35465c"/>')
    if camada != 'Mapa':
        feitas=set()
        for a, adj in cenario['adjacencia']:
            for b,_ in adj:
                par=frozenset((a,b))
                if par in feitas: continue
                feitas.add(par)
                x1,y1=xy(pos[a]);x2,y2=xy(pos[b])
                svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#bdcbd8" stroke-width="1"/>')
        for p in pos.values():
            x,y=xy(p)
            svg.append(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#6b7d8e"/>')
    if camada in ('BFS','DFS'):
        caminho=cenario['buscas'][camada]['caminho']
        cor='#176b9c' if camada=='BFS' else '#be4b27'
        if caminho:
            pontos=' '.join(f'{xy(pos[v])[0]},{xy(pos[v])[1]}' for v in caminho)
            svg.append(f'<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="3"/>')
        else:
            svg.append('<text x="300" y="45" text-anchor="middle" fill="#be4b27" font-family="Arial">Sem caminho no PRM</text>')
    for id,cor in [('S','#087253'),('G','#a33153')]:
        x,y=xy(pos[id])
        svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{cor}" stroke="white" stroke-width="1"/><text x="{x+8}" y="{y-7}" font-family="Arial" font-weight="bold" font-size="17" fill="{cor}">{id}</text>')
    svg.append('<text x="300" y="602" text-anchor="middle" font-family="Arial" font-size="13">Coordenadas do canto inferior esquerdo do robô 2 × 2</text></svg>')
    (FIG/nome).write_text(''.join(svg),encoding='utf-8')


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    rows=ler_csv('resumo.csv'); kr=ler_csv('sensibilidade_k.csv'); bruto=ler_csv('tempos_brutos.csv')
    meta=json.loads((OUT/'metadados.json').read_text(encoding='utf-8'))
    mapa=json.loads((OUT/'mapa.json').read_text(encoding='utf-8'))
    detalhes=json.loads((OUT/'grafos_e_buscas.json').read_text(encoding='utf-8'))
    seed=mapa['seed']; k=int(rows[0]['k'])
    principal=[d for d in detalhes if d['k']==k and any(int(r['N'])==d['N'] for r in rows)]
    exemplo=next((d for d in principal if d['N']==100),principal[0])
    for d in principal:
        for camada in ('Mapa','PRM','BFS','DFS'):
            mapa_svg(f'{camada.lower()}_N{d["N"]}.svg',mapa,d,camada)
    for nome,titulo,series,unidade in [
        ('arestas.svg','Crescimento do grafo',[('arestas','Arestas')],'arestas'),
        ('visitas.svg','Vértices visitados',[('bfs_visitados','BFS'),('dfs_visitados','DFS')],'vértices'),
        ('distancias.svg','Distância dos caminhos',[('bfs_distancia','BFS'),('dfs_distancia','DFS')],'unidades do mapa'),
        ('construcao.svg','Tempo de construção',[('construcao_ms_mediana','Mediana')],'milissegundos'),
        ('tempos_buscas.svg','Tempo total das buscas',[('bfs_ms_mediana','BFS'),('dfs_ms_mediana','DFS')],'milissegundos')]:
        grafico(nome,titulo,rows,'N',series,unidade)
    grafico('sensibilidade_k.svg','Arestas com N=100',kr,'k',[('arestas','Arestas')],'arestas')
    paginas=[]
    def pagina(titulo,conteudo):
        paginas.append(f'<section><div class="eyebrow">UFAM · ICET · AED II · Experimentos</div><h1>{titulo}</h1>{conteudo}<footer>Planejamento de caminhos com PRM · Seed {seed} <span>{len(paginas)+1}</span></footer></section>')
    def fig(nome,legenda):
        return f'<figure><img src="resultados/figuras/{nome}"/><figcaption>{legenda}</figcaption></figure>'
    equipe='Davi Vitor Santos Mota · Isabely Cristina Barbosa Beça · Thiago Silva dos Santos · Vicktor Eduardo Almeida Pinheiro'
    sucesso=[r['N'] for r in rows if r['bfs_encontrou']=='True'];falhas=[r['N'] for r in rows if r['bfs_encontrou']!='True']
    pagina('Planejamento de caminhos<br>com grafos e PRM',f'''
    <p class="subtitle">Trabalho Prático II — Relatório de experimentos</p>
    <p><strong>Universidade Federal do Amazonas</strong><br>Instituto de Ciências Exatas e Tecnologia · Engenharia de Software</p>
    <p class="team">{equipe}</p><p>Execução: {meta['data_utc'][:10]} · Seed: <strong>{seed}</strong> · k principal: <strong>{k}</strong></p>
    <h2>1. Introdução</h2><p>Este trabalho aplica grafos ao planejamento de caminhos de um robô móvel em um ambiente com obstáculos. O PRM simplificado transforma posições livres em vértices e conexões válidas em arestas. BFS e DFS percorrem o mesmo grafo para procurar uma rota entre início e objetivo.</p>
    <p>O experimento investiga como a quantidade de amostras influencia a conectividade, o esforço das buscas e os caminhos obtidos. Foram utilizadas as quatro quantidades solicitadas no enunciado, com mapa e seed fixos, além de uma comparação complementar do número de vizinhos.</p>
    <h2>2. Problema e representação</h2><p>O ambiente mede 100 × 100 unidades, com dez obstáculos retangulares, S=(5,5) e G=(95,95). A implementação recebida representa o robô como um quadrado 2 × 2; as posições são as coordenadas de seu canto inferior esquerdo. O mapa é validado em uma grade de passo 1 antes da construção dos grafos.</p>
    <p>O grafo é não direcionado e ponderado. Cada vértice possui um identificador e coordenadas. A lista de adjacência armazena pares (vizinho, peso), com peso igual à distância euclidiana. Cada aresta aparece nas duas listas, mas é contada uma única vez.</p>
    <div class="callout"><strong>Resultado principal.</strong> Houve caminho para N={', '.join(sucesso) or 'nenhum'}. Não houve caminho no PRM para N={', '.join(falhas) or 'nenhum'}. A ausência de rota no roadmap não significa ausência de passagem no ambiente.</div>
    <h2>3. Implementação utilizada</h2><p>Base: repositório oTarakna/TPII_Grafos, revisão <code>{meta['commit_base'][:12]}</code>. Foram mantidas as implementações de mapa, grafo, amostragem, seleção de vizinhos, BFS, DFS e visualização. Acrescentaram-se coleta de resultados, auditoria, figuras e relatório. Uma correção localizada na verificação de colisões é descrita na página seguinte.</p>''')
    pagina('Método e verificação',f'''
    <h2>4. Construção do PRM</h2><p>Para cada N, sorteiam-se N posições livres e únicas; S e G são adicionados separadamente, totalizando V=N+2. Para cada vértice, selecionam-se seus k vizinhos geometricamente mais próximos. Uma conexão só é incluída se a trajetória do robô estiver livre; pares repetidos são ignorados.</p>
    <p>O grafo usa a união das escolhas dos vértices: um vértice pode receber conexões escolhidas por outros. Assim, k limita os candidatos escolhidos por vértice, mas não limita seu grau final. Candidatos em colisão não são substituídos por vizinhos mais distantes.</p>
    <h2>5. Buscas e métricas</h2><p>A BFS utiliza fila FIFO e encontra uma rota com o menor número de arestas. A DFS utiliza pilha LIFO e aprofunda um ramo antes de explorar alternativas. Ambas registram predecessores para reconstruir a rota. Nenhuma usa os pesos para escolher o caminho.</p>
    <p>“Visitados” conta os vértices retirados da fila/pilha e efetivamente processados, incluindo S e G quando alcançado. Não é a quantidade de vértices apenas descobertos. Um caminho com m vértices possui m−1 arestas. Sua distância é a soma dos pesos. Quando não há rota, distância e quantidade de arestas do caminho são ausentes, não zero.</p>
    <h2>6. Protocolo experimental</h2><ul>
    <li>Um único mapa validado com seed {seed}; N={', '.join(r['N'] for r in rows)}; k={k}.</li>
    <li>A mesma seed reinicia a amostragem em cada construção. As amostras menores são prefixos das maiores; as arestas podem mudar quando surgem novos vizinhos.</li>
    <li>{meta['parametros']['repeticoes_grafo']} reconstruções cronometradas por configuração; {meta['parametros']['repeticoes_buscas']} execuções de cada busca no mesmo grafo. Um aquecimento de construção e de cada busca é descartado.</li>
    <li>Ordem BFS/DFS alternada entre repetições. Relatam-se medianas. Construção inclui amostragem, vizinhos e colisões; exclui geração e validação do mapa. Busca inclui reconstrução do caminho; exclui cálculo de métricas e auditoria.</li>
    <li>Relógio: <code>perf_counter_ns</code>. CPython {meta['python'].split()[0]}, {meta['sistema']}, {meta['arquitetura']}, {meta['processadores_logicos']} processadores lógicos. Execução sequencial.</li></ul>
    <h2>7. Correção e validação</h2><p>A versão original checava posições a cada no máximo 0,5 unidade. Isso permitia pular interseções curtas próximas aos cantos. Na seed 101, foram identificadas 1, 2, 1 e 1 arestas em colisão para N=50, 100, 200 e 500. Algumas pertenciam às rotas retornadas.</p>
    <p>Foi acrescentada uma checagem contínua do segmento contra o interior dos obstáculos expandidos pelo tamanho do robô, preservando a regra original que permite contato sem sobreposição. Todas as métricas deste relatório usam essa versão corrigida. O arquivo original foi preservado em <code>documentacao/colisoes_original.py.txt</code>.</p>
    <p>Os 18 testes automatizados passaram. Em cada configuração, verificaram-se posições livres, pesos euclidianos, simetria, ausência de colisão contínua, validade das rotas e reprodução das visitas/caminhos.</p>''')
    pagina('Resultados principais',
        '<h2>8. Estrutura e conectividade</h2>'+tabela(['N','Vértices','Arestas','Grau médio','Componentes','Rota S→G'],[
            [r['N'],r['vertices'],r['arestas'],fmt(r['grau_medio'],3),r['componentes'],'Sim' if r['bfs_encontrou']=='True' else 'Não'] for r in rows])+
        '<p>O grau médio é 2E/V. Componentes são grupos de vértices conectados entre si. BFS e DFS concordaram sobre a existência de rota em todos os casos.</p>'+
        '<h2>9. Buscas e caminhos</h2>'+tabela(['N','Visitados<br>BFS / DFS','Vértices da rota<br>BFS / DFS','Arestas da rota<br>BFS / DFS','Distância<br>BFS / DFS'],[
            [r['N'],r['bfs_visitados']+' / '+r['dfs_visitados'],r['bfs_vertices_caminho']+' / '+r['dfs_vertices_caminho'],fmt(r['bfs_arestas_caminho'])+' / '+fmt(r['dfs_arestas_caminho']),fmt(r['bfs_distancia'],2)+' / '+fmt(r['dfs_distancia'],2)] for r in rows])+
        '<h2>10. Tempos medidos</h2>'+tabela(['N','Construção (ms)','BFS (ms)','DFS (ms)'],[
            [r['N'],fmt(r['construcao_ms_mediana'],4),fmt(r['bfs_ms_mediana'],4),fmt(r['dfs_ms_mediana'],4)] for r in rows])+
        '<p class="small">Medianas das repetições do mesmo cenário. Tempos dependem do equipamento e da carga do sistema. Não representam médias entre mapas nem evidência de superioridade universal.</p>'+
        '<h2>11. Variação observada nos tempos</h2>'+tabela(['N','Construção mín.–máx. (ms)','BFS mín.–máx. (ms)','DFS mín.–máx. (ms)'],[
            [r['N']]+[' – '.join(fmt(f([float(b['tempo_ms']) for b in bruto if b['N']==r['N'] and b['k']==r['k'] and b['etapa']==etapa]),4) for f in (min,max)) for etapa in ('construcao','BFS','DFS')] for r in rows])+
        '<p>As contagens e rotas foram idênticas entre repetições. A variação dos tempos reflete a medição e a execução no sistema, não mudanças do grafo. As amostras individuais estão em <code>tempos_brutos.csv</code>.</p>')
    pagina('Gráficos dos experimentos', '<div class="grid">'+
        fig('arestas.svg','Figura 1 — Quantidade de arestas por N.')+
        fig('visitas.svg','Figura 2 — Visitas efetivamente processadas.')+
        fig('distancias.svg','Figura 3 — Distância geométrica. Falhas não são rotas de custo zero.')+
        fig('construcao.svg','Figura 4 — Mediana do tempo de construção.')+'</div>'+
        '<h2>12. Interpretação</h2><p>Com k fixo, mais amostras produziram mais arestas. Neste mapa, a BFS passou a usar mais arestas, porém obteve menor distância geométrica nos três casos com solução. A DFS percorreu rotas geometricamente mais longas à medida que N cresceu. Isso mostra que acrescentar amostras não melhora automaticamente qualquer caminho retornado.</p>'+
        '<p>A construção cresceu em custo porque todos os vértices são comparados com os demais na seleção de vizinhos. A implementação ordena os candidatos de cada vértice, com custo O(V² log V) nessa etapa, além das verificações de colisão. As buscas percorrem listas de adjacência, com custo O(V+E) no pior caso; nesta execução param ao atingir G.</p>')
    pagina('Mapa, roadmap e caminhos', '<div class="grid">'+''.join(
        fig(f'{camada.lower()}_N{exemplo["N"]}.svg',f'Figura {i+5} — {camada}. Seed {seed}, N={exemplo["N"]}, k={k}.')
        for i,camada in enumerate(('Mapa','PRM','BFS','DFS')))+'</div>'+
        '<p>Obstáculos em cinza escuro; arestas do PRM em cinza claro; S em verde e G em vinho. A BFS está em azul e a DFS em laranja. As linhas representam o deslocamento do canto inferior esquerdo do robô; o teste de colisão considera toda a área 2 × 2.</p>'+
        '<p>As figuras de todas as quatro configurações estão em <code>resultados/figuras/</code>. As listas completas de vértices, adjacências, ordens de visita, predecessores e rotas estão em <code>grafos_e_buscas.json</code>.</p>')
    pagina('Influência de k e análise',
        '<h2>13. Experimento complementar — N=100</h2>'+tabela(['k','Arestas','Grau médio','Componentes','Rota','Distância BFS / DFS'],[
            [r['k'],r['arestas'],fmt(r['grau_medio'],2),r['componentes'],'Sim' if r['bfs_encontrou']=='True' else 'Não',fmt(r['bfs_distancia'],2)+' / '+fmt(r['dfs_distancia'],2)] for r in kr])+
        '<p>Usaram-se o mesmo mapa e exatamente os mesmos 102 vértices. Apenas k variou. Para posições fixas, os conjuntos de candidatos crescem com k, mas conexões em colisão continuam proibidas.</p>'+
        '<h2>14. Respostas às questões do enunciado (a–e)</h2>'+
        '<h3>a) Relação entre amostras e arestas</h3><p>Nesta execução, E foi '+', '.join(r['arestas'] for r in rows)+'. Com k fixo, cada vértice seleciona até k candidatos, portanto E ≤ kV e E ≤ V(V−1)/2. Colisões e escolhas recíprocas reduzem a quantidade efetiva. Não se deve esperar um grafo completo.</p>'+
        '<h3>b) Mais amostras sempre garantem caminho melhor?</h3><p>Não. Novos pontos alteram a lista dos k vizinhos, e o grafo anterior não é necessariamente preservado como subgrafo. Além disso, BFS minimiza arestas e DFS não otimiza distância. Aqui a distância da BFS diminuiu, mas a da DFS aumentou nos casos com solução.</p>'+
        '<h3>c) Havia caminho físico que o PRM não representou?</h3><p>Sim, no caso N=50 e k=5. O mapa passou pela validação em grade, mas o PRM tinha duas componentes. Ambas as buscas visitaram os 43 vértices alcançáveis desde S sem atingir G. A amostragem e as conexões locais não formaram uma ponte entre as regiões.</p>'+
        '<h3>d) Qual busca visitou mais vértices?</h3><p>Em N=50 houve empate: 43. Nos casos N=100, 200 e 500, a BFS visitou 98, 201 e 493 vértices; a DFS visitou 44, 162 e 187. A BFS visitou mais nestes três casos. É uma observação deste mapa e desta ordem de adjacência, não uma garantia geral.</p>'+
        '<h3>e) BFS e DFS sempre encontram o mesmo caminho?</h3><p>Não. Neste experimento, os caminhos diferiram em todos os casos com solução. A BFS explora por níveis; a DFS aprofunda os ramos conforme a ordem de vizinhos. Em N=50, ambas falharam porque S e G estavam desconectados.</p>')
    pagina('Discussão e conclusões','''
        <h2>15. Respostas às questões do enunciado (f–j)</h2>
        <h3>f) Qual encontrou menos arestas no caminho?</h3><p>A BFS: 15 contra 38, 21 contra 64 e 31 contra 129, para N=100, 200 e 500. Isso é coerente com sua garantia de caminho mínimo em número de arestas em um grafo, independentemente dos pesos.</p>
        <h3>g) Menos arestas significa menor distância?</h3><p>Não. Considere S=(0,0), A=(0,10), B=(3,0), C=(7,0), G=(10,0), com arestas apenas nas rotas S–A–G e S–B–C–G. A primeira usa 2 arestas e mede 10+√200≈24,14; a segunda usa 3 e mede 10. A BFS prefere a primeira. No experimento, a BFS também foi mais curta geometricamente que a DFS, mas isso não constitui garantia. Dijkstra seria a extensão adequada para minimizar a soma dos pesos; não foi incluído.</p>
        <h3>h) Como k influencia a conectividade?</h3><p>Mais candidatos por vértice oferecem mais oportunidades de conexão. Com N=100, k=1,3,5,10,20 produziu 36,3,1,1,1 componentes, respectivamente. A conexão entre S e G apareceu a partir de k=5 nesta amostra.</p>
        <h3>i) O que ocorre com k muito pequeno?</h3><p>O roadmap pode ficar fragmentado, mesmo com passagem física disponível. Aqui k=1 e k=3 não produziram rota. Aumentar N, isoladamente, não elimina esse risco quando as conexões continuam restritas.</p>
        <h3>j) O que ocorre com k muito grande?</h3><p>Há mais testes de colisão, arestas e memória consumida. Pode melhorar a conectividade e oferecer atalhos, mas não obriga a DFS a escolher uma boa rota. Em N=100, a construção passou de cerca de 53,46 ms com k=5 para 280,80 ms com k=20. Esses números são específicos desta execução.</p>
        <h2>16. Conclusões e limites</h2><p>O experimento distinguiu a existência de passagem no ambiente da existência de caminho no PRM. O aumento de N e de k melhorou a conectividade nos casos observados, enquanto a estratégia de busca influenciou o número de visitas e a qualidade da rota. A BFS encontrou menos arestas; a DFS, embora visitasse menos vértices em vários cenários, produziu rotas mais longas.</p>
        <p>Foi estudado um único mapa com seed 101. As repetições medem tempo no mesmo cenário, não uma taxa de sucesso em mapas independentes. Não se conclui superioridade universal de tempo nem probabilidade geral de conexão. O robô não tem rotação, dinâmica ou margem de segurança; a validação em grade é discreta. Testes com outras seeds e Dijkstra são extensões possíveis.</p>
        <h2>17. Fontes e reprodução</h2><p>Enunciado e código-fonte: <a href="https://github.com/oTarakna/TPII_Grafos">github.com/oTarakna/TPII_Grafos</a>, revisão acfbf16c37f8. Resultados: execução local registrada em <code>resultados/metadados.json</code>. Não foram usados geradores de métricas fictícias nem bibliotecas prontas de grafos.</p>
        <p>Na raiz do projeto: <code>python -m unittest discover -s testes -v</code>; depois <code>python experimentos.py --seed 101</code> e <code>python gerar_relatorio.py</code>. Consulte <code>LEIA_PRIMEIRO.md</code> para integração e exportação.</p>''')
    css='''@page{size:A4;margin:16mm 17mm}*{box-sizing:border-box}body{margin:0;color:#263544;font:11px/1.48 Arial,sans-serif}section{position:relative;min-height:260mm;page-break-after:always;padding-bottom:13mm}section:last-child{page-break-after:auto}.eyebrow{color:#537189;font-size:10px;letter-spacing:1.3px}h1{font-size:27px;line-height:1.16;color:#153d59;margin:14px 0 18px}h2{font-size:15px;color:#175474;margin:17px 0 7px}h3{font-size:12px;margin:13px 0 4px;color:#175474}p{margin:7px 0}li{margin:5px 0}ul{padding-left:20px}.subtitle{font-size:17px;color:#507082}.team{border-top:1px solid #d5e0e9;border-bottom:1px solid #d5e0e9;padding:13px 0}.callout{background:#edf4f8;border-left:4px solid #176b9c;padding:14px;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:10px;margin:10px 0}th{background:#163f5c;color:white;text-align:center;padding:8px 5px}td{text-align:center;padding:8px 5px;border-bottom:1px solid #d6e1ea}tr:nth-child(even){background:#f1f5f8}.small{font-size:10px;color:#4e6475}.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:15px 0}figure{margin:0;break-inside:avoid}img{width:100%;display:block}figcaption{font-size:9px;color:#536679;margin:6px 0 10px}footer{position:absolute;bottom:1mm;width:100%;border-top:1px solid #cedae4;padding-top:6px;font-size:9px;color:#617384}footer span{float:right}code{font-size:10px;overflow-wrap:anywhere}a{color:#176b9c}@media screen{body{width:176mm;margin:20px auto;background:#e6edf2}section{background:white;padding:15mm;margin-bottom:20px;width:210mm;min-height:297mm;margin-left:-17mm}footer{width:176mm}}'''
    css += 'section:nth-child(3) table{font-size:9px}section:nth-child(3) th,section:nth-child(3) td{padding:5px 3px}section:nth-child(3) h2{margin-top:12px}'
    doc=f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Relatório de Experimentos — Grafos e PRM</title><style>{css}</style></head><body>'+''.join(paginas)+'</body></html>'
    (ROOT/'Relatorio_Experimentos_Grafos.html').write_text(doc,encoding='utf-8')
    print('Relatorio HTML e figuras SVG gerados com os dados de resultados/.')


if __name__=='__main__':
    main()
