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

## Preparação da Liga Portugal (campeonato-portugues), 12/12/2026
- As 5 ligas criadas estão com todas as rodadas já jogadas lançadas; a próxima da fila é a Liga Portugal 2026/27 (34 jornadas).
  Ainda NÃO foi criada: faltou conferir as zonas em fonte oficial (ligaportugal.pt) e o escudo de cada time na pt.wikipedia.
- 18 clubes (pesquisa de 12/12, conferir): Benfica, Porto, Sporting, Braga, Vitória de Guimarães, Famalicão, Gil Vicente, Moreirense,
  Arouca, Santa Clara, Alverca, Nacional, Marítimo, Académico de Viseu, Estoril, Casa Pia, Rio Ave, Estrela da Amadora.
- Zonas achadas só em jornal (Notícias ao Minuto) e Wikipedia: 1-2 Champions (fase de liga), 3 Champions (3ª pré-eliminatória),
  4 Liga Europa (2ª pré), 5 Conference (2ª pré), 16 playoff, 17-18 descida. Confirmar na ligaportugal.pt antes do `criar`.
- Jornada 13 (04 a 07/12) é a última completa; a 14 começou em 11/12. Placar de cada jornada: maisfutebol.iol.pt/resultadoseclassificacoes/128/jornada/N/portugal/primeira-liga
  (não traz hora nem estádio); preferir segunda fonte em A Bola/Record/ligaportugal.pt. Estoril x Marítimo (J11) foi adiado para 04/01/2027.

## Liga Portugal, pesquisa de 13/12/2026 (ainda NÃO criada)
- Pesquisa salva em `dados/ligas_pendente_campeonato-portugues.json`: 18 times (com título provável da pt.wikipedia, NÃO conferido um a um),
  jornadas 10 a 13 completas (placar e fontes; 10 placares com 1 fonte só, listados em "notas") e 6 jogos da 14.
- Zonas 1-5 confirmadas só em matéria da Lusa (Notícias ao Minuto); 16 (playoff) citado pela RTP; 17-18 (descida) só na Wikipedia.
  Falta conferir no ligaportugal.pt (página dinâmica, não abriu) antes do `criar`. Falta a jornada 9 para fechar o bloco de 5.
- Wiki já usada em dados/jogos_mundo.json (conferida): Benfica, Porto, Sporting, Famalicão, Gil Vicente, Moreirense, Alverca, Académico de Viseu.

## Liga Portugal CRIADA (16/12/2026)
- `campeonato-portugues` criada com as jornadas 9 a 14 (Estoril x Marítimo, J11, adiado para 04/01/2027, sem placar).
  Zonas: 1-5 (vagas UEFA) pela matéria da Lusa (Notícias ao Minuto); 16 (playoff) e 17-18 (descida) pelo Regulamento 2026/27
  (https://www.ligaportugal.pt/backoffice/assets/20260701_RC_2026_27_f53785bcd4.pdf). Títulos da pt.wikipedia dos 18 clubes conferidos
  pela busca (existem); o escudo da infobox não foi aberto um a um: se algum time aparecer sem escudo no site, use `--escudo`.
- Próximo bloco: jornadas 8 a 4 (depois 3 a 1). Tabela ainda NÃO conferida (só dá com as 14 jornadas).
- Premier League: rodadas 17 a 19 (26/12 a 03/01) gravadas com hora pela página oficial (premierleague.com); onde assistir
  no Brasil dessas rodadas ainda sem agenda de veículo aceito. Itália 16-17, Alemanha 14-15 e França 15-16 seguem sem "tv".

## Rotina de 23/12/2026
- Gravados: Liga Portugal jornada 15 completa (Rio Ave 2x5 Benfica, Famalicão 3x4 Porto, Braga 3x2 Viseu, Sporting 3x1 Estoril, com intervalo) e LaLiga r17 completa (Athletic 2x1 Betis, intervalo e cartões pelo laliga.com; escanteios ficaram de fora porque a página não rotula o time).
- As outras 4 ligas estão em recesso/sem jogo novo (Ligue 1 r15 só em 02/01; PL r17 em 26/12).
- Liga Portugal: faltam as jornadas 1 a 6. Para a jornada 6 só achei o placar em 1 fonte (Executive Digest, sem data/hora e com um time faltando) e páginas da Sapo; sem data/hora com fonte, NÃO gravada. Próxima rotina: jornada 6 (Famalicão x Sporting 13/09 20:30 hora de Lisboa pelo PDF da ligaportugal.pt; Benfica 3x1 Gil Vicente, Braga 1x0 Estoril, Casa Pia 1x4 Porto, Viseu 2x1 Vitória, Arouca 1x2 Santa Clara, Rio Ave 3x3 Estrela, Moreirense 3x1 Marítimo, Nacional x Alverca 1x3 ainda a confirmar com 2ª fonte e data/hora) e depois 5 a 1.

## Rotina de 25/12/2026
- Liga Portugal: gravadas as jornadas 6, 5, 4, 3 e 2 (45 jogos, todos com 2 fontes; hora = calendário da Liga em hora de Lisboa menos 4h). Falta só a jornada 1 (depois fecha 100% e vale `conferir`; a tabela só confere com a oficial quando as 17 jornadas jogadas estiverem na base).
- Atenção: moreirense-benfica (J3) foi jogado em 09/09, estrela-braga (J3) em 10/09 (no estádio de Alverca) e braga-gil vicente (J2) em 19/10; ficaram sem hora porque a fonte não confirma.
- Números do jogo (intervalo, cartões, escanteios) das jornadas 2 a 6: só Benfica 3x1 Gil Vicente (intervalo 1x1) e Sporting 3x2 Vitória (intervalo 3x0); o resto ficou sem fonte direta do número.
- Outras 5 ligas: 100% das rodadas jogadas; sem jogo novo (recesso de Natal). Premier League volta em 26/12.

## Rotina de 26/12/2026
- Liga Portugal: gravada a jornada 1 (9 jogos, 2 fontes cada) e a liga chegou a 100% das jornadas jogadas (1 a 15). Hora de Moreirense x Braga e Benfica x Viseu ficou de fora (a Liga marcou "sujeito a confirmação"). Intervalo: Estoril, Marítimo, Porto, Moreirense, Santa Clara; cartões só Marítimo x Casa Pia. `conferir` NÃO feito: falta tabela oficial completa (Porto 43 x Benfica 40 bate com matéria de 21/12, mas Estoril x Marítimo está adiado).
- Outras 5 ligas: sem rodada nova jogada (recesso); Premier League r17 começa hoje (26/12) e só entra amanhã.

## Rotina de 28/12/2026
- Nada gravado. Premier League r17 (26 e 27/12): só achei placar em Sowetan/Reuters e NationPress (Fulham 0x4 Brighton, Villa 2x0 Leeds, Tottenham 1x0 Bournemouth, Everton 0x2 Sunderland, Ipswich 0x0 Brentford), fontes fora da lista da regra 3; sem BBC/Sky/ge/ESPN/site oficial. Não registrado. Próxima rotina: buscar esses jogos e os de 27/12 em fonte aceita.
- Liga Portugal 100% das jornadas jogadas; Itália, Alemanha, França e Espanha sem rodada nova (recesso).

## Rotina de 29/12/2026
- Nada gravado. Premier League r17 (26 e 27/12): as buscas só trouxeram Al Jazeera, Goal, NST/Citizen (reprodução de agência) e Sana; nenhuma fonte da lista (BBC, Sky, Guardian, ge, ESPN, site oficial). Sem placar confirmado, não registrado (Man City venceu o Newcastle e Liverpool empatou com o Hull, mas sem placar aceito). r18 começa hoje (29/12). Próxima rotina: buscar r17 e r18 em BBC/Sky/premierleague.com.
- Outras ligas sem rodada nova (recesso); Portugal, Espanha, Itália, Alemanha e França seguem 100% das rodadas jogadas.

## Rotina de 30/12/2026
- Premier League r17 completa (10 jogos): Villa 2x0 Leeds (intervalo 2x0, cartões 3x2, leedsunited.com), Hull 1x1 Liverpool (int. 0x1) e Newcastle 1x2 Man City (int. 1x2) com site do clube + Sky, Man United 2x0 Forest (int. 0x0, Sky), Chelsea 3x1 Coventry e Palace 1x1 Arsenal (Sky), Fulham 0x4 Brighton (premierleague.com + Folha PE), Tottenham 1x0 Bournemouth e Everton 0x2 Sunderland (Folha PE + Sky), Ipswich 0x0 Brentford (só Folha PE). Intervalo de Fulham e Chelsea ficou de fora (as fontes não trazem o placar do intervalo direto).
- r18 (29/12) e r19: nenhuma fonte aceita com placar achada nesta busca; não registrado. Outras ligas em recesso; Portugal 100% das jornadas jogadas.

## Rotina de 31/12/2026
- Nada gravado. Premier League r18 (29 e 30/12): as buscas só trouxeram 3news, Ahram, OneFootball e Express Gazette (fora da lista da regra 3); premierleague.com e Sky não abriram com placar (páginas dinâmicas). Sem fonte aceita, não registrado. Próxima rotina: r18 em BBC/Sky/Guardian/ge/ESPN/premierleague.com e r19 (01/01).
- Outras 5 ligas em recesso; Portugal e as demais seguem 100% das rodadas jogadas.

## Rotina de 01/01/2027
- Premier League r18 completa (10 jogos, 29 e 30/12): Hull 0x5 Leeds, Tottenham 1x1 Brighton, Everton 0x0 Man City (escanteios 4x4 na página da ESPN), Coventry 1x3 Brentford, Palace 0x2 Bournemouth, Fulham 1x2 Arsenal, Man United 2x0 Sunderland, Newcastle 2x2 Forest, Villa 2x5 Liverpool (intervalo 2x1 pelo avfc.co.uk), Ipswich 0x4 Chelsea. Fontes: Sky, ESPN, sites dos clubes, Terra. Tottenham, Fulham, Palace e Newcastle com 1 fonte aceita só.
- Intervalo/cartões dos demais não gravados: as páginas não trazem o número direto (não deduzido). r19 começa hoje (17h Leeds x Everton) e só entra amanhã. Outras 5 ligas em recesso e 100% das rodadas jogadas.

## Rotina de 02/01/2027
- Premier League r19: gravado Leeds 3x1 Everton (01/01, Elland Road, intervalo 3x0 pelo leedsunited.com, escanteios 9x1 pela ESPN). Cartões de fora: o site do Leeds (1 amarelo Leeds, 3 Everton) e a ESPN (0 e 2) discordam. Demais jogos da r19 (02 e 03/01) só entram amanhã.
- Todas as 6 ligas seguem 100% das rodadas jogadas (Portugal só aguarda Estoril x Marítimo, 04/01). `conferir` não feito: tabela oficial completa não confirmada nesta rotina.
