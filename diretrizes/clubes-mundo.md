# Página pilar dos clubes e seleções do mundo (01/12/2026, pedido do Thiago)

Endereço: `/clube-mundo/<slug>/` (o slug vem dos jogos do mundo; seleção de base: `franca-sub-17`).
Meta: ser a página que o torcedor brasileiro acha no Google ao pesquisar um clube de fora, melhor que oGol e Transfermarkt.

## O que a página mostra (tema 1.17.3)
Sumário com âncoras; ficha (nome completo, apelidos, país, cidade, fundação, cores, competição, estádio, técnico,
presidente, site e redes); próximos jogos e últimos resultados; estatísticas do TSP (sempre recorte: "nos X jogos
registrados pelo TSP, de dd/mm a dd/mm"); brasileiros e paulistas no clube (Radar); elenco por posição (só do site
oficial, com a temporada); títulos (tabela); rivais e clássicos (link para a página do rival); estádio; história, ídolos,
brasileiros que marcaram época e curiosidades; notícias do TSP; perguntas frequentes; fontes; dados estruturados
SportsTeam + FAQPage. Página com ficha entra no mapa do site e é indexada; sem ficha e com poucos jogos fica noindex.

## Como fazer uma ficha
1. `python3 ferramentas/clubes_mundo.py fila` (clubes dos jogos de hoje sem ficha, home primeiro).
2. Pesquisa: o que o brasileiro procura sobre o clube (elenco, títulos, estádio, rival, técnico, brasileiros, ídolos,
   "onde fica", "quantos títulos tem"). Responda tudo com fonte.
3. Fontes: site oficial do clube/liga/federação, imprensa da lista do CLAUDE.md e grandes jornais do país
   (diretrizes/internacional.md). Wikipédia só como pista. oGol, Transfermarkt, Sofascore, FotMob, Flashscore: nunca
   como fonte nem copiados. Nunca invente: o que não tiver fonte fica vazio ("Em atualização").
4. Texto nosso. FAQ com 5 a 8 perguntas que o brasileiro faz, resposta direta de até 55 palavras.
   `palavras_chave`: as buscas reais em português (ex.: "elenco do Bayern 2026/27", "títulos do Bayern").
5. JSON no formato do topo de ferramentas/clubes_mundo.py → `clubes_mundo.py adicionar --json ARQ` → `gerar` → `validar`
   → commit e push.
6. Ficha velha (mais de 60 dias) volta para a fila: confira técnico, elenco e títulos.
