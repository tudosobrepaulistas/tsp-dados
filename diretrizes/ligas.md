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
