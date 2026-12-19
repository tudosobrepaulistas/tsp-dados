# KPIs da máquina de leads (WhatsApp + TSP STATS)

Mantém só as últimas 14 entradas; as antigas viram 1 linha de resumo por semana.
Fonte: site (`wg-kpi`) e `api/whatsapp_grupos.json` (medição das 23h37).

## 2026-12-19 (dados de ontem, 18/12; hoje até 8h55)
Ainda só 2 dias de medição: sem semana anterior para comparar. Variação = 18/12 contra 17/12.

| KPI | Anteontem (17/12) | Ontem (18/12) | Hoje até 8h55 |
|---|---|---|---|
| Cliques nos grupos de clube | 10 | 22 (+120%) | 1 (Corinthians) |
| Cliques no TSP STATS | 1 | 2 | 0 |
| Compartilhamentos das estatísticas | 3 | 2 | 1 |
| Botão fixo "Grupos dos times" (hub) | 1 | 5 | 0 |
| Cliques em outros links (cta) | 16 | 7 | 2 |
| Entradas / saídas / saldo / membros | sem dado | sem dado | – |
| Conversão (entradas ÷ cliques) | sem dado | sem dado | – |
| Links quebrados | 0 | 0 (33 de 33 ok, checados às 4h21) | – |

Cliques por grupo (18/12): São Paulo 4, Água Santa 2, Corinthians 2, Palmeiras 2, e 1 cada: Botafogo-SP, Bragantino, Capivariano, Ferroviária, Guarani, Inter de Limeira, Ituano, Marília, Mirassol, Santo André, Santos, Sertãozinho.
Cliques por lugar do link (18/12): hub 17 (77%), fórum 3, barra 1, topo 1. Em 17/12 a barra liderava (3 de 10): o botão fixo mudou o jogo e a barra caiu de 3 para 1.
**Sem nenhum clique em 2 dias (10 grupos):** Juventus, Linense, Monte Azul, Osasco Sporting, Portuguesa Santista, Primavera, São Bernardo, São José, Taubaté, Velo Clube.
Entradas: `api/whatsapp_grupos.json` continua vazio (a medição das 23h37 ainda não gravou nada).

Top matérias (14 dias): Gui Negão/Corinthians, trio da base do Corinthians, Vinícius/Novorizontino, União São João na A3, Rio Claro na A3 (2 cada); "Home Blocos" também 2 (clique veio da home, não de matéria).

### 3 melhorias para hoje
1. **O botão fixo (hub) trouxe 17 de 22 cliques (77%) e a barra só 1**: manter o botão fixo em todas as páginas e testar A/B o texto dele ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp"); medir amanhã os cliques do lugar "hub".
2. **10 grupos com 0 cliques em 2 dias (Juventus, Linense, Monte Azul, Osasco, Portuguesa Santista, Primavera, São Bernardo, São José, Taubaté, Velo Clube)**: colocar 1 matéria de cada um desses clubes no turno das 10h/14h com a chamada do grupo logo depois do 3º parágrafo.
3. **Entradas sem medição (0 dado) e conversão impossível de calcular**: pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`) no WhatsApp Web; sem isso não sabemos se os 23 cliques viram membros.

## 2026-12-18 (dados de ontem, 17/12; a medição dos cliques começou em 17/12)
Sem semana anterior para comparar ainda.

| KPI | Ontem (17/12) | Hoje até 8h55 |
|---|---|---|
| Cliques nos grupos de clube | 10 | 1 (São Paulo) |
| Cliques no TSP STATS | 1 | 1 |
| Compartilhamentos das estatísticas | 3 (combinação, dica, rodada) | 1 (Simulador Paulistão A1) |
| Botão fixo "Grupos dos times" (hub) | 1 | 1 |
| Cliques em outros links (cta) | 16 (relacionadas 9, oferta 4, lateral 3) | 1 |
| Entradas / saídas / saldo / membros | sem dado (medição ainda vazia) | – |
| Conversão (entradas ÷ cliques) | sem dado | – |
| Links quebrados | 0 (os 33 convites ainda sem checagem: ok = vazio) | – |

Cliques por grupo (17/12): Corinthians 2, XV de Piracicaba 2, Guarani, Noroeste, Novorizontino, Ponte Preta, Portuguesa, Votuporanguense 1 cada.
Cliques por lugar do link: barra 3, fórum 2, hub 2, topo 1, home 1, pílula 1, teste 1.
**Sem nenhum clique (23 de 32 grupos):** Água Santa, Botafogo-SP, Bragantino, Capivariano, Ferroviária, Inter de Limeira, Ituano, Juventus, Linense, Marília, Mirassol, Monte Azul, Osasco Sporting, Palmeiras, Portuguesa Santista, Primavera, Santo André, Santos, São Bernardo, São José, Sertãozinho, Taubaté, Velo Clube.

Top matérias que levaram ao grupo/ações (14 dias): Gui Negão/Corinthians (2), Vinícius/Novorizontino (2), União São João estreia na A3 (2); as demais 1 cada.

### 3 melhorias para hoje
1. **Palmeiras e Santos com 0 cliques** (maiores torcidas): trocar a chamada da barra nas matérias dos dois por um teste A/B de texto ("Entre no grupo do Palmeiras e receba o resultado na hora" x "Grupo do Palmeiras no WhatsApp: notícias e jogos"), e medir amanhã qual levou mais cliques.
2. **A barra foi o lugar que mais levou gente (3 de 10)**: colocar a barra também nas matérias de A3/A4 e mercado, onde há 23 grupos sem clique (ex.: Mirassol, Bragantino e Ituano, com 0 cliques).
3. **Medição de entradas vazia e links sem checagem (33 de 33 "ok" vazio)**: pedir ao Rodrigo para conferir se a tarefa das 23h37 rodou (`whatsapp_grupos.py registrar`) e se a checagem dos convites do site está ligada; sem isso não dá para calcular conversão.
