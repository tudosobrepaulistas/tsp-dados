# Central das ligas do mundo (02/12/2026, regra do Thiago)

Ferramenta: `ferramentas/ligas.py` (veja `--help`). Dados: `dados/ligas.json` → `api/ligas.json` (página do campeonato no site).

## Rotina diária
1. **Em dia primeiro:** em cada liga já criada, grave os resultados das rodadas jogadas desde a última execução e atualize
   os próximos jogos (data, hora de Brasília, onde assistir) e os líderes (gols, assistências, cartões) só com fonte.
2. **De 5 em 5 até 100%:** em cada liga, grave mais 5 rodadas passadas por dia, da mais recente para a mais antiga
   (ex.: na rodada 10 → 10, 9, 8, 7, 6; no dia seguinte 5, 4, 3, 2, 1). Quando a liga chegar a 100%, rode `conferir`
   contra a classificação oficial e passe para a próxima liga da fila.
3. **Fila de ligas:** Premier League (campeonato-ingles) → LaLiga (campeonato-espanhol) → Serie A (campeonato-italiano) →
   Bundesliga (campeonato-alemao) → Ligue 1 (campeonato-frances) → Liga Portugal (campeonato-portugues) → Saudi Pro League →
   MLS → Argentina. Use os slugs de liga já usados em dados/jogos_mundo.json.
4. Escudos: todo time precisa de escudo (`wiki` com imagem ou `escudo` com endereço; os enviados pela redação ficam em
   api/escudos-mundo/ e dados/escudos_mundo.json).

Fontes do placar: site oficial da liga, ge, ESPN, UOL, Lance!, Gazeta Esportiva, AFP, BBC, Sky Sports, Marca, AS, Gazzetta,
Kicker, L'Équipe, A Bola, Record, Olé e sites oficiais dos clubes. Nunca Sofascore, Flashscore, oGol, Transfermarkt, FotMob,
placar do Google ou APIs. Sem fonte, o jogo fica de fora e é anotado.

## Dicas LaLiga (laliga.com, 02/12/2026)
- Placar, intervalo, cartões e escanteios: página do jogo (`/partido/...` ou `/en-GB/match/...-<rodada>`), achada pelo WebSearch
  (o WebFetch só abre endereço que apareceu numa busca). Página geral da rodada: `/en-GB/laliga-easports/results/2026-27/gameweek-N`.
- Fuso: `/partido/` sem idioma mostra hora da Espanha (horários 14:00/16:15/18:30/21:00 → Brasília −4 no inverno);
  `en-GB`, `es-CO`, `es-NG`, `es-US`, `es-FR` mostram UTC (13:00/15:15/17:30/20:00 → Brasília −3).
- Cartões = amarelos + vermelhos de jogadores do painel. Se o painel e o lance a lance discordam, o campo fica de fora.
- Próximos jogos: `/en-GB/clubs/<clube>/next-matches` (UTC); resultados de cada clube: `/en-GB/clubs/<clube>/results`.
