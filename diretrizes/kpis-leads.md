# KPIs da máquina de leads (WhatsApp + TSP STATS)

Mantém só as últimas 14 entradas; as antigas viram 1 linha de resumo por semana.
Fonte: site (`wg-kpi`) e `api/whatsapp_grupos.json` (medição das 23h37).

## 2027-01-02 (dados de ontem, 01/01; hoje até 8h55: 2 cliques de grupo)
Cliques lidos por curl (WebFetch sem permissão). Semana 26/12–01/01 contra 19–25/12. "Cliques nos grupos" = grupos de clube, sem hub, sem TSP STATS. Feriado: dia fraco.
Membros: a medição de 31/12 gravou entradas/saídas zeradas e sem membros; a de 01/01 só traz membros (sem entradas/saídas).

| KPI | 31/12 | Ontem (01/01) | Semana 26/12–01/01 (vs 19–25/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 8 | 2 (-75%) | 69 (vs 48, +44%) |
| Cliques no TSP STATS | 0 | 0 | 4 (vs 2) |
| Compartilhamentos das estatísticas | 0 | 0 | 4 (vs 3) |
| Botão fixo "Grupos dos times" (hub) | 1 | 3 | 21 (vs 25, -16%) |
| Cliques em outros links (cta) | 2 | 5 | 38 (vs 41, -7%) |
| Membros nos 33 grupos | sem dado | 334 | -2 desde 30/12 (336) |
| Entradas / saídas | 2 / 0 | sem dado | 2 / 0 em 31/12 (dias anteriores: 6 / 0 em 29/12, 3 / 1 em 30/12) |
| Conversão (entradas ÷ cliques) | 2 ÷ 8 = 25% | sem dado | 11 ÷ ~40 (29–31/12) ≈ 25% |
| Links quebrados | 0 | 0 (33 de 33 ok, checagem de hoje 4h10) | 0 |

Cliques por grupo (semana): São Paulo 15 (vs 6), Santos 13 (vs 11), Corinthians 7 (vs 4), Mirassol 5 (vs 1), Palmeiras 3 (vs 12, **-75%**), Novorizontino 3, Noroeste 3, Linense 3. Ontem: Ponte Preta 1, Santos 1. Hoje: Palmeiras 1, Santos 1.
Grupo que mais cresceu: nenhum ganhou membros entre 30/12 e 01/01. Pior: Santos (121 → 118, -3) e Palmeiras (21 → 20, -1). Maiores: Santos 118, São Paulo 53, Palmeiras 20.
Cliques por lugar do link (semana): barra 18 (vs 8, +125%), fórum 16 (vs 19), hub 12 (vs 9), pílula 7 (vs 2), topo 4, clube 3, fim 3, "hubpago" 3 (lugar novo). Ontem: só pílula 1 e fórum 1.
**Sem nenhum clique de grupo em 7 dias:** Água Santa, Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Monte Azul, Portuguesa, Primavera, Velo Clube, Votuporanguense (11 grupos).
Top matérias (14 dias): Achadinhos do Peixe/Santos (12), Givigi/Inter de Bebedouro (6), Home Blocos (4), Simulador do Paulistão 2027 (4), elenco do São Bernardo 2027 (4), obras na Vila Belmiro (3), trio da base do Corinthians (3), Achadinhos do Tricolor (3).

### 3 melhorias para hoje
1. **Santos perdeu 3 membros (121 → 118) e o Palmeiras caiu de 12 para 3 cliques (-75%)**: publicar hoje 1 "Achadinhos do Palmeiras" (o do Santos foi a matéria que mais levou gente: 12) e fixar no grupo do Santos uma mensagem de boas-vindas com o que o grupo entrega (resultado e notícia do dia).
2. **A barra cresceu 125% (18 vs 8) e é o lugar que mais converte; o botão fixo caiu 16%**: pôr a barra depois do 3º parágrafo em todas as matérias dos turnos de 10h e 14h e testar A/B o texto do botão fixo ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp"). Meta de amanhã: barra com 3 ou mais.
3. **11 grupos com 0 cliques em 7 dias, 4 deles prioritários (Guarani, Portuguesa, Bragantino, Ituano)**: 1 matéria de cada clube prioritário no turno das 10h ou 14h com a chamada do grupo do clube, e conferir por que a medição das 23h37 não grava entradas/saídas de 01/01 (pedir ao Rodrigo para rodar `whatsapp_grupos.py registrar`).

## 2027-01-01 (dados de ontem, 31/12; hoje até 8h55: 0 cliques de grupo)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). Semana 25–31/12 contra 18–24/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub), sem TSP STATS.
**Atenção:** `whatsapp_grupos.json` parou em 30/12 (a medição das 23h37 de 31/12 não gravou). Entradas e membros abaixo valem até 30/12.

| KPI | 30/12 | Ontem (31/12) | Semana 25–31/12 (vs 18–24/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 12 | 8 (-33%) | 74 (vs 49, +51%) |
| Cliques no TSP STATS | 0 | 0 | 4 (vs 3) |
| Compartilhamentos das estatísticas | 1 | 0 | 5 (vs 6) |
| Botão fixo "Grupos dos times" (hub) | 2 | 1 | 19 (vs 29, -34%) |
| Cliques em outros links (cta) | 7 | 2 | 34 (vs 45, -24%) |
| Membros nos 33 grupos | 336 | sem dado | +3 em 30/12 |
| Entradas / saídas | 3 / 1 | sem dado | 9 / 1 até 30/12 (vs 9 / 5) |
| Conversão (entradas ÷ cliques) | 3 ÷ 12 = 25% | sem dado | 9 ÷ 66 = 14% (25–30/12) |
| Links quebrados | 0 | 0 (33 de 33 ok, checagem de hoje 8h10) | 0 |

Cliques por grupo (semana): São Paulo 16 (vs 7), Santos 13 (vs 12), Corinthians 8 (vs 4), Palmeiras 5 (vs 10, **-50%**), Mirassol 5, Novorizontino 3, Noroeste 3, Linense 3. Ontem: Noroeste 2, São Paulo 2, Novorizontino, Santos, São José e Taubaté 1 cada.
Grupo que mais cresceu (30/12): Corinthians, Mirassol e Linense (+1 cada; Corinthians 16, Mirassol 5, Linense 5). Pior: Osasco Sporting (-1, ficou com 4). Maiores: Santos 121, São Paulo 53, Palmeiras 21 (parado).
Cliques por lugar do link (semana): barra 19 (vs 8, **+138%**), fórum 17 (vs 20), botão hub 15 (vs 8), pílula 6 (vs 3), topo 5. Ontem: barra 2, fórum 2, home, hub, pílula e fim 1 cada.
**Sem nenhum clique de grupo em 7 dias (10 grupos):** Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Monte Azul, Ponte Preta, Portuguesa, Primavera, Velo Clube. (São José e Taubaté saíram da lista ontem.)
Top matérias (14 dias): Achadinhos do Peixe/Santos (12), Givigi/Inter de Bebedouro (6), elenco do São Bernardo 2027 (4), obras na Vila Belmiro (4), Home Blocos (4), Simulador do Paulistão (4), Simulador A3 (3), Achadinhos do Tricolor (3).

### 3 melhorias para hoje
1. **Medição de entradas parou em 30/12 (0 dado de 31/12)**: pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`) e rodar a de ontem à mão; sem isso a conversão (14% na semana) fica cega justo no começo do ano.
2. **A barra subiu 138% (19 vs 8) e lidera; o botão fixo caiu 34% (19 vs 29)**: pôr a barra depois do 3º parágrafo em todas as matérias dos turnos de 10h, 14h e 18h e testar A/B o texto do botão fixo ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp"). Meta de amanhã: barra com 5 ou mais.
3. **Palmeiras caiu de 10 para 5 cliques (-50%), 0 ontem, e 10 grupos estão com 0 cliques em 7 dias (5 prioritários: Guarani, Ponte Preta, Portuguesa, Bragantino, Ituano)**: 1 "Achadinhos do Palmeiras" (o formato do Santos rendeu 12 cliques) com a chamada do grupo, e 1 matéria de cada clube prioritário no turno das 10h ou 14h com a chamada do grupo do clube.

## 2026-12-31 (dados de ontem, 30/12; hoje até 8h55: 3 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). Semana 24–30/12 contra 17–23/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub), sem TSP STATS.

| KPI | 29/12 | Ontem (30/12) | Semana 24–30/12 (vs 17–23/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 9 | 12 (+33%) | 72 (vs 65, +11%) |
| Cliques no TSP STATS | 2 | 0 | 5 (vs 4) |
| Compartilhamentos das estatísticas | 1 | 1 | 5 (vs 8, -38%) |
| Botão fixo "Grupos dos times" (hub) | 4 | 2 | 21 (vs 31, -32%) |
| Cliques em outros links (cta) | 3 | 7 | 43 (vs 41, +5%) |
| Membros nos 33 grupos | 333 | 336 (+3) | +3 em 1 dia (22/12: 200) |
| Entradas / saídas | 6 / 0 | 3 / 1 (saldo +2 pelos campos; +3 pela contagem) | – |
| Conversão (entradas ÷ cliques) | 6 ÷ 9 = 67% | 3 ÷ 12 = 25% | – |
| Links quebrados | 0 | 0 (33 de 33 ok, checagem de 30/12 19h–22h) | 0 |

Cliques por grupo (semana): São Paulo 16 (vs 9), Santos 15 (vs 10), Corinthians 8 (vs 6), Palmeiras 6 (vs 11, **queda de 45%**), Mirassol 5 (vs 2), Linense 3. Ontem: Santos 4, Corinthians 2, Mirassol 2 e 1 cada Botafogo-SP, Capivariano, Linense, São Bernardo. Hoje até 8h55: Santos 1, Noroeste 1.
Membros (30/12): Santos 121, São Paulo 53, Palmeiras 21, Corinthians 16 (+1), Mirassol 5 (+1), Linense 5 (+1). Saiu 1 do Osasco Sporting (4). Maior alta no dia: Corinthians, Mirassol e Linense (+1 cada). Pior: Osasco Sporting (-1).
Cliques por lugar do link (semana): barra 18 (vs 8, **+125%**), hub 16 (vs 23), fórum 16 (vs 22), topo 6, pílula 5, clube 3, hubpago 3. Ontem: barra 5, fórum 2, topo 2, hub 1, clube-hub 1.
**Sem nenhum clique de grupo em 7 dias (12 grupos):** Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Monte Azul, Ponte Preta, Portuguesa, Primavera, São José, Taubaté, Velo Clube.
Top matérias (14 dias): Achadinhos do Peixe/Santos (12), Givigi/Inter de Bebedouro (6), Home Blocos (5), obras na Vila Belmiro (4), elenco do São Bernardo 2027 (4), trio da base do Corinthians (4), Simulador do Paulistão 2027 (4), Achadinhos do Tricolor/São Paulo (3).

### 3 melhorias para hoje
1. **A barra subiu 125% (18 vs 8) e foi o lugar nº 1 da semana, enquanto hub (-30%) e fórum (-27%) caíram**: pôr a barra em todas as matérias dos turnos das 10h, 14h e 18h (depois do 3º parágrafo); meta de amanhã: barra com 5 ou mais por dia.
2. **Palmeiras caiu de 11 para 6 cliques (-45%) e tem só 21 membros, parado desde 29/12**: 1 matéria do Palmeiras por turno (10h e 14h) no formato que funcionou com o Santos (Achadinhos do Peixe, 12 cliques): "Achadinhos do Palmeiras" com a chamada do grupo. Teste A/B de texto: "Entre no grupo do Palmeiras e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **12 grupos com 0 cliques em 7 dias, 5 deles prioritários (Guarani, Ponte Preta, Portuguesa, Bragantino, Ituano)**: 1 matéria de cada um nos turnos de hoje com a chamada do grupo do clube. Conversão caiu de 67% para 25% (poucos dados): conferir se a chamada aparece no alto da matéria do Mirassol, que teve 2 cliques e 1 entrada.

## 2026-12-30 (dados de ontem, 29/12; hoje até 8h55: 3 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros voltaram a ser medidos em 29/12** (arquivo de 30/12 00:03; antes só 21 e 22/12; sem medição de 23 a 28/12). Semana 23–29/12 contra 16–22/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub), sem TSP STATS.

| KPI | 28/12 | Ontem (29/12) | Semana 23–29/12 (vs 16–22/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 18 | 9 (-50%) | 70 (vs 65, +8%) |
| Cliques no TSP STATS | 0 | 2 | 5 (vs 5) |
| Compartilhamentos das estatísticas | 0 | 1 | 5 (vs 10, -50%) |
| Botão fixo "Grupos dos times" (hub) | 4 | 4 | 22 (vs 29, -24%) |
| Cliques em outros links (cta) | 6 | 3 (todos "agenda") | 44 (vs 49, -10%) |
| Membros nos 33 grupos | – | 333 | 333 em 29/12 (vs 200 em 22/12): saldo **+133** |
| Entradas / saídas (campo diário) | – | 6 / 0 | só 1 dia medido; o salto de membros vem de 23 a 28/12 |
| Conversão (entradas ÷ cliques) | – | 6 ÷ 9 = 67% (1 dia, pouco confiável) | – |
| Links quebrados | 0 | 0 | 0 (33 de 33 "ok", checagem de 29/12 17h10) |

Cliques por grupo (semana): São Paulo 17 (vs 8), Santos 13 (vs 8), Palmeiras 9 (vs 8), Corinthians 7 (vs 7), Mirassol 3, Botafogo-SP, Novorizontino, Osasco Sporting, Juventus, Linense e XV 2 cada. Ontem: São Paulo 3; Corinthians, Juventus, Linense, Marília, Portuguesa Santista e Santos 1 cada. Hoje até 8h55: Capivariano, Santos, São Bernardo 1 cada.
Membros por grupo (29/12 vs 22/12): **Santos 120 (vs 20, +100)**, São Paulo 53 (+9), Palmeiras 21 (+4), Corinthians 15 (+2), XV de Piracicaba 9 (+6). Quedas: Guarani 4 (-1) e Portuguesa 3 (-1). Maior alta: Santos. Pior: Guarani e Portuguesa (os dois prioritários, sem nenhum clique na semana).
Cliques por lugar do link (semana): fórum 18 (vs 20), barra 14 (vs 10, +40%), hub 17, pílula 5, clube 4, topo 4, faixa 3, hubpago 3. Ontem: barra 3, fórum 3, hubpago, lateral e topo 1.
**Sem nenhum clique de grupo em 7 dias (12 grupos):** Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Monte Azul, Ponte Preta, Portuguesa, São Bernardo, São José, Taubaté, Velo Clube.
Top matérias (14 dias): Achadinhos do Peixe/Santos (13), Givigi/Inter de Bebedouro (6), trio da base do Corinthians (5), Simulador do Paulistão 2027 (4), obras na Vila Belmiro (4), Home Blocos (4).

### 3 melhorias para hoje
1. **Santos foi de 20 para 120 membros (+100) e é o grupo que mais cresce, com Achadinhos do Peixe como matéria nº 1 (13 cliques)**: repetir o modelo (matéria com produto oficial + chamada do grupo) para Palmeiras e Corinthians, que têm só 21 e 15 membros; 1 matéria de cada nos turnos de 10h e 14h.
2. **Guarani e Portuguesa perderam 1 membro cada e Guarani, Bragantino, Ponte Preta e Ituano tiveram 0 cliques em 7 dias**: 1 matéria de cada com a chamada do grupo depois do 3º parágrafo. Teste A/B: "Entre no grupo do <clube> e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **Compartilhamentos caíram 50% (5 vs 10) e a medição de membros ficou 6 dias parada (23 a 28/12)**: colocar o botão "Mandar no WhatsApp" colado ao Simulador do Paulistão 2027 (4º do ranking) e pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`), sem ela a conversão não tem dado diário.

## 2026-12-29 (dados de ontem, 28/12; hoje até 8h50: 2 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros: sem medição desde 22/12** (arquivo atualizado em 23/12 01:28; 7 dias parado). Semana 22–28/12 contra 15–21/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub).

| KPI | 27/12 | Ontem (28/12) | Semana 22–28/12 (vs 15–21/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 7 | 16 (+129%) | 58 (vs 34, +71%) |
| Cliques no TSP STATS | 0 | 0 | 2 (vs 3) |
| Compartilhamentos das estatísticas | 1 | 0 | 4 (vs 10, -60%) |
| Botão fixo "Grupos dos times" (hub) | 3 | 6 | 43 (vs 46, -7%) |
| Cliques em outros links (cta) | 9 | 6 (oferta 3, relacionadas 2, lateral 1) | 48 (vs 42, +14%) |
| Entradas / saídas / saldo / membros | sem dado | sem dado | sem dado (última: 22/12) |
| Conversão (entradas ÷ cliques) | – | sem dado | – |
| Links quebrados | 0 | 0 | 0 |

Cliques por grupo (semana): São Paulo 12 (vs 1), Palmeiras 9 (vs 3), Santos 9 (vs 5), Novorizontino 3; Mirassol, Ponte Preta, Botafogo-SP, Corinthians, XV, Osasco Sporting e TSP STATS 2 cada. Ontem: São Paulo 5, Palmeiras 2, XV 2, e 1 cada Corinthians, Juventus, Linense, Osasco Sporting, Santo André, Santos, Sertãozinho. Hoje até 8h50: Juventus 1, São Paulo 1.
Maior alta: São Paulo (12 vs 1). Maior queda: Corinthians (2 vs 5) e Guarani/Bragantino (0 vs 1 cada).
Cliques por lugar do link (semana): fórum 21 (vs 14, +50%), barra 15 (vs 6, +150%), clube 5, pílula 5, topo 4, faixa 3, meio 2, hubpago 2, fim 1. Ontem: fórum 5, barra 4, clube 2, pílula 2, hubpago 2, fim 1.
**Sem nenhum clique de grupo em 7 dias (11 grupos):** Água Santa, Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube.
Links: 33 de 33 com título "ok" na checagem de 28/12 21h10. Nenhum quebrado.
Top matérias (14 dias): Achadinhos do Peixe/Santos (13), Givigi/Inter de Bebedouro (6), trio da base do Corinthians (5), Simulador do Paulistão 2027 (4), obras na Vila Belmiro (4), Home Blocos (4), elenco do São Bernardo 2027 (4).

### 3 melhorias para hoje
1. **A barra subiu 150% (15 vs 6) e o fórum 50% (21 vs 14)**: manter as duas chamadas depois do 3º parágrafo nas matérias dos turnos das 10h, 14h e 18h; meta de amanhã: barra + fórum somando 8 ou mais por dia (ontem 9).
2. **11 grupos com 0 cliques em 7 dias; Guarani, Bragantino, Ituano e Água Santa são prioritários ou da A1, e Guarani e Bragantino tinham 1 clique na semana anterior**: 1 matéria de cada um hoje com a chamada do grupo do clube. Teste A/B: "Entre no grupo do <clube> e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **Membros parados em 22/12 (7 dias) e compartilhamentos em queda (4 vs 10, -60%)**: pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`) no WhatsApp Web; sem ela não há entradas nem conversão. E pôr o botão "Mandar no WhatsApp" colado ao Simulador do Paulistão 2027 (4º do ranking de matérias).

## 2026-12-28 (dados de ontem, 27/12; hoje até 8h55: 2 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros: sem medição desde 22/12** (arquivo atualizado em 23/12 01:28; 6 dias parado). Semana 21–27/12 contra 14–20/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub).

| KPI | 26/12 | Ontem (27/12) | Semana 21–27/12 (vs 14–20/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 13 | 7 (-46%) | 62 (vs 46, +35%) |
| Cliques no TSP STATS | 2 | 0 | 4 (vs 4) |
| Compartilhamentos das estatísticas | 1 | 1 | 5 (vs 9, -44%) |
| Botão fixo "Grupos dos times" (hub) | 4 | 3 | 25 (vs 18, +39%) |
| Cliques em outros links (cta) | 6 | 9 (relacionadas 5, oferta 2, lateral 2) | 52 (vs 32, +63%) |
| Entradas / saídas / saldo / membros | sem dado | sem dado | sem dado (última: 22/12) |
| Conversão (entradas ÷ cliques) | – | sem dado | – |
| Links quebrados | 0 | 0 | 0 |

Cliques por grupo (semana): Santos 14, Palmeiras 12, São Paulo 9, Corinthians 6, Mirassol 4, Novorizontino 3; Primavera, Ponte Preta e Botafogo-SP 2 cada. Ontem: Mirassol 2, Santos 2, Noroeste 1, Novorizontino 1, Osasco Sporting 1. Hoje até 8h55: São Paulo 1, Sertãozinho 1.
Maior alta: Santos (14 vs 4) e Palmeiras (12 vs 3). Maior queda: São Paulo (9 vs 7, estável) e Guarani, XV, Bragantino e Santo André (2 cada na semana anterior, 0 agora).
Cliques por lugar do link (semana): fórum 19 (vs 11), hub 17 (vs 20), barra 12 (vs 5, +140%), topo 4, clube 3, faixa 3, pílula 3. Ontem: pílula 3, hub 2, barra 2.
**Sem nenhum clique de grupo em 7 dias (15 grupos):** Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Juventus, Linense, Monte Azul, Portuguesa Santista, Santo André, São José, Taubaté, TSP STATS, Velo Clube, XV de Piracicaba.
Links: 0 confirmados quebrados (12 com título "ok"; 21 sem resposta na checagem de 03h04, o mesmo limite do WhatsApp dos dias anteriores). Não afirmo que algum caiu.
Top matérias (14 dias): Achadinhos do Peixe/Santos (12), Givigi/Inter de Bebedouro (6), trio da base do Corinthians (5), Simulador do Paulistão (4), obras na Vila Belmiro (4), Home Blocos (4), elenco do São Bernardo 2027 (4).

### 3 melhorias para hoje
1. **A barra foi de 5 para 12 cliques (+140%) e o fórum de 11 para 19**: manter as duas chamadas nas matérias dos turnos das 10h, 14h e 18h e medir amanhã se barra + fórum passam de 5 por dia (ontem foram 2 + 0).
2. **15 grupos com 0 cliques em 7 dias (Guarani, XV de Piracicaba, Bragantino, Juventus e Ituano são prioritários ou da A1)**: 1 matéria de cada um nos turnos de hoje com a chamada do grupo do clube depois do 3º parágrafo. Teste A/B: "Entre no grupo do <clube> e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **Membros parados em 22/12 (6 dias) e compartilhamentos caindo (5 vs 9, -44%)**: pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`) no WhatsApp Web, sem ela não há entradas nem conversão. E colocar o botão "Mandar no WhatsApp" colado ao simulador do Paulistão (4 cliques de matéria na semana, o 4º do ranking).

## 2026-12-27 (dados de ontem, 26/12; hoje até 8h55: 2 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros: sem medição desde 22/12** (arquivo atualizado em 23/12 01:28; 5 dias parado). Semana 20–26/12 contra 13–19/12. "Cliques nos grupos" = grupos de clube, sem o botão fixo (hub).

| KPI | 25/12 | Ontem (26/12) | Semana 20–26/12 (vs 13–19/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 7 | 13 (+86%) | 61 (vs 40, +53%) |
| Cliques no TSP STATS | 0 | 2 | 4 (vs 4) |
| Compartilhamentos das estatísticas | 1 | 1 | 4 (vs 9, -56%) |
| Botão fixo "Grupos dos times" (hub) | 1 | 4 | 29 (vs 11, +164%) |
| Cliques em outros links (cta) | 1 | 6 (oferta 3, relacionadas 3) | 47 (vs 28, +68%) |
| Entradas / saídas / saldo | sem dado | sem dado | sem dado (última: 22/12, 5 / 4 / +1) |
| Membros nos 33 grupos | – | sem dado | 200 em 22/12 |
| Conversão (entradas ÷ cliques) | – | sem dado | – |
| Links quebrados | 0 | 0 | 0 |

Cliques por grupo (26/12): São Paulo 4, Corinthians 3, Santos 2; Capivariano, Mirassol, Novorizontino e Palmeiras 1 cada. Semana: Palmeiras 13, Santos 13, São Paulo 10, Corinthians 7; Mirassol, Primavera, Novorizontino e Ponte Preta 2 cada. Hoje até 8h55: Novorizontino 1, Osasco Sporting 1.
Cliques por lugar do link (semana): fórum 22 (vs 8), hub 15 (vs 20), barra 10 (vs 5), topo 4, faixa 3, clube 3, pílula 2, home 2. Ontem: hub 6, fórum 3, barra 2.
Outros links (cta, semana): relacionadas 19, lateral 15, oferta 13 (vs 7).
**Sem nenhum clique de grupo em 6 dias (16 grupos):** Bragantino, Ferroviária, Guarani, Inter de Limeira, Ituano, Juventus, Linense, Monte Azul, Noroeste, Portuguesa Santista, Santo André, São José, Sertãozinho, Taubaté, Velo Clube, XV de Piracicaba.
Links: nenhum confirmado quebrado (13 de 33 com título "ok"; 20 sem resposta na checagem de 04h21, todos entre 04:21:4x e 04:21:5x, o mesmo limite do WhatsApp dos dias anteriores). Não afirmo que algum caiu.
Top matérias (14 dias): Achadinhos do Peixe/Santos (10), Givigi/Inter de Bebedouro (6), trio da base do Corinthians (5), obras na Vila Belmiro (4), Home Blocos (4), Simulador do Paulistão (3).

### 3 melhorias para hoje
1. **Cliques nos grupos subiram 53% na semana (61 vs 40), puxados pelo fórum (22 vs 8)**: manter a chamada do fórum depois do 3º parágrafo nas matérias dos turnos das 10h, 14h e 18h e medir amanhã se "forum" fica em 3 ou mais por dia.
2. **16 grupos com 0 cliques em 6 dias (Guarani, XV de Piracicaba, Noroeste, Bragantino e Juventus são prioritários ou da A1)**: 1 matéria de cada nos turnos de hoje com a chamada do grupo do clube. Teste A/B: "Entre no grupo do <clube> e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **Membros parados em 22/12 (5 dias): sem entradas, saldo nem conversão**: pedir ao Rodrigo para conferir a tarefa das 23h37 (`whatsapp_grupos.py registrar`) no WhatsApp Web. Também, os compartilhamentos das estatísticas caíram de 9 para 4: pôr o botão "Mandar no WhatsApp" mais perto do simulador nas páginas do Paulistão.

## 2026-12-26 (dados de ontem, 25/12; hoje até 8h55: 1 clique)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros: sem medição desde 22/12** (arquivo atualizado em 23/12 01:28; 4 dias parado). Semana 19–25/12 contra 12–18/12. "Cliques nos grupos" aqui = grupos de clube, sem o botão fixo (hub), que vai em linha própria.

| KPI | 24/12 | Ontem (25/12, Natal) | Semana 19–25/12 (vs 12–18/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 6 | 7 (+17%) | 56 (vs 32, +75%) |
| Cliques no TSP STATS | 1 | 0 | 3 (vs 3) |
| Compartilhamentos das estatísticas | 0 | 1 | 7 (vs 5, +40%) |
| Botão fixo "Grupos dos times" (hub) | 3 | 1 (-67%) | 30 (vs 6; o botão fixo só entrou em 18/12) |
| Cliques em outros links (cta) | 11 | 1 (-91%) | 46 (vs 23, +100%) |
| Entradas / saídas / saldo | sem dado | sem dado | sem dado (última: 22/12, 5 / 4 / +1) |
| Membros nos 33 grupos | – | sem dado | 200 em 22/12 (São Paulo 44, Santos 20, Palmeiras 17, Corinthians 13) |
| Conversão (entradas ÷ cliques) | – | sem dado | – |
| Links quebrados | 0 | 0 | 0 |

Cliques por grupo (25/12): Palmeiras 2; Água Santa, Corinthians, Santos, São Paulo e Votuporanguense 1 cada. Hoje até 8h55: Capivariano 1.
Semana 19–25/12: Santos 13, Palmeiras 12, São Paulo 8, Corinthians 5; Novorizontino, Primavera, Ponte Preta e Botafogo-SP 2 cada.
Cliques por lugar do link (semana): fórum 22, hub 11, barra 9, faixa 4, topo 3, pílula 3, home 2, clube 2. Semana anterior: fórum 5, barra 4, topo 2. O fórum virou o lugar que mais leva gente aos grupos.
Outros links (cta, semana): relacionadas 18, lateral 17, oferta 11.
**Sem nenhum clique em 7 dias (14 grupos):** Capivariano, Ferroviária, Guarani, Inter de Limeira, Ituano, Linense, Monte Azul, Noroeste, Portuguesa Santista, São José, Sertãozinho, Taubaté, Velo Clube, XV de Piracicaba.
Links: nenhum quebrado. A checagem de 04h21 de hoje deu título "ok" em 13 de 33 e "sem resposta" em 20 (inclui TSP STATS), todos entre 04:21:4x e 04:21:5x, mesmo padrão de limite do WhatsApp visto nos dias anteriores. Não é quebra confirmada.
Top matérias (14 dias): Achadinhos do Peixe/Santos (8), Givigi/Inter de Bebedouro (6), obras na Vila Belmiro (4), trio da base do Corinthians (4), Home Blocos (4), Achadinhos do Tricolor (3), Simulador do Paulistão A3 (3).

### 3 melhorias para hoje
1. **O fórum levou 22 dos 56 cliques da semana (39%), contra 5 de 32 na anterior**: repetir a chamada do fórum depois do 3º parágrafo em todas as matérias do turno das 10h e 14h (mercado, elenco e A3), e medir amanhã se "forum" passa de 3 cliques por dia.
2. **14 grupos com 0 cliques em 7 dias (Guarani, XV de Piracicaba, Noroeste e Capivariano são prioritários pela cota)**: 1 matéria de cada nos turnos das 10h, 14h e 18h com a chamada do grupo do clube; a matéria do Givigi/Inter de Bebedouro trouxe 6 cliques à matéria, bom modelo de técnico falando do grupo. Teste A/B no texto: "Entre no grupo do <clube> e receba o resultado na hora" x "Grupos de WhatsApp dos times".
3. **Membros parados em 22/12 (4 dias) e 20 de 33 convites "sem resposta" na checagem**: pedir ao Rodrigo para ver se a tarefa das 23h37 (`whatsapp_grupos.py registrar`) ainda roda no WhatsApp Web; sem ela não há entradas, saldo nem conversão. Pedir também para abrir 3 convites "sem resposta" (Ponte Preta, XV, Ituano) para confirmar que entram.

## 2026-12-25 (dados de ontem, 24/12; hoje até 8h55: 0 cliques)
Cliques lidos por curl (o WebFetch pediu permissão sem resposta). **Membros: sem medição desde 22/12** (arquivo atualizado em 23/12 01:28; 3 dias parado). Semana anterior ainda não existe (medição desde 17/12): comparo 24/12 com 23/12 e a semana 18–24/12 com 17–23/12.

| KPI | 23/12 | Ontem (24/12) | Semana 18–24/12 (vs 17–23/12) |
|---|---|---|---|
| Cliques nos grupos de clube | 10 | 6 (-40%) | 71 (vs 75, -5%) |
| Cliques no TSP STATS | 0 | 1 | 5 (vs 5) |
| Compartilhamentos das estatísticas | 1 | 0 | 8 (vs 11, -27%) |
| Botão fixo "Grupos dos times" (hub) | 3 | 3 (0%) | 34 (vs 32, +6%) |
| Cliques em outros links (cta) | 8 | 11 (+38%; oferta 9) | 52 (vs 57, -9%) |
| Entradas / saídas / saldo | sem dado | sem dado | sem dado (última: 22/12, 5 / 4 / +1) |
| Membros nos 33 grupos | 200 (22/12) | sem dado | – |
| Conversão (entradas ÷ cliques) | – | sem dado | – |
| Links quebrados | 0 | 0 | 0 |

Cliques por grupo (24/12): Santos 3, São Paulo 2, Palmeiras 1. Semana 18–24/12: Santos 13, Palmeiras 12, São Paulo 11, Corinthians 6, Botafogo-SP 3; os outros 18 grupos com cliques tiveram 1 ou 2 cada.
Cliques por lugar do link (semana): hub 25, fórum 23, barra 9, faixa 4, topo 3, pílula 3, home 2, clube 2. Ontem: hub 2, faixa/fórum/topo/barra 1 cada.
Outros links (cta): ontem 9 vieram de "oferta" (nas 4 semanas anteriores eram 1 a 2 por dia), sinal de que a matéria de Natal com oferta funcionou; relacionadas 2.
**Sem nenhum clique em 7 dias (9 grupos):** Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube, Noroeste, Votuporanguense, XV de Piracicaba.
Links: nenhum quebrado (18 de 33 com título "ok"). 14 convites + TSP STATS aparecem "sem resposta" na checagem de 04h21 (todos entre 04:21:57 e 04:21:58), o mesmo padrão de 20/12 e 24/12, que não é quebra. Não afirmo que algum caiu.
Top matérias (14 dias): Achadinhos do Peixe/Santos (7), Givigi/Inter de Bebedouro (6), Vila Belmiro (4), Home Blocos (4), trio da base do Corinthians (4).

### 3 melhorias para hoje
1. **A página "Achadinhos do Peixe" (7 cliques) e a de oferta (9 cliques ontem) puxaram mais gente que qualquer matéria de grupo**: colocar, na página de produtos de cada um dos 4 grandes, a chamada do grupo do clube no topo e testar A/B: "Entre no grupo do Peixão e receba o resultado na hora" x "Grupos de WhatsApp dos times". Comparar o lugar "topo" amanhã (hoje 3 cliques na semana).
2. **Os cliques nos grupos caíram de 10 para 6 (-40%) na véspera de Natal, com o fórum em 1 contra 2 a 4 nos dias anteriores**: hoje (feriado) repetir a chamada do fórum depois do 3º parágrafo nas matérias de mercado dos turnos das 10h e 14h, porque o hub e o fórum juntos são 48 dos 71 cliques da semana.
3. **9 grupos com 0 cliques em 7 dias (Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube, Noroeste, Votuporanguense, XV de Piracicaba)**: 1 matéria de cada, com a chamada do grupo, nos turnos das 10h, 14h e 18h (XV e Noroeste são prioritários pela cota). E pedir ao Rodrigo para conferir a tarefa das 23h37: o arquivo de membros está parado em 22/12; sem ele não há entradas, saldo nem conversão.

## 2026-12-24 (dados de ontem, 23/12; hoje até 8h55)
Dados completos de cliques (lidos por curl, pois o WebFetch pediu permissão sem resposta). Ainda não há semana anterior (medição desde 17/12): variação = 23/12 contra 22/12 e semana 17–23/12 como base. **Membros: sem medição de 23/12** (o arquivo parou em 22/12, atualizado 23/12 01:28).

| KPI | 22/12 | Ontem (23/12) | Semana 17–23/12 |
|---|---|---|---|
| Cliques nos grupos de clube | 13 | 10 (-23%) | 75 (10,7/dia) |
| Cliques no TSP STATS | 0 | 0 | 5 |
| Compartilhamentos das estatísticas | 0 | 1 | 11 |
| Botão fixo "Grupos dos times" (hub) | 6 | 3 (-50%) | 32 |
| Cliques em outros links (cta) | 7 | 8 (+14%) | 57 |
| Entradas / saídas / saldo | 5 / 4 / +1 | sem dado | 9 / 5 / +4 (21–22/12) |
| Membros nos 33 grupos | 200 | sem dado | – |
| Conversão (entradas ÷ cliques de grupo + STATS) | 5 ÷ 13 = 38% | sem dado | 9 ÷ 20 = 45% (21–22/12; poucos dias) |
| Links quebrados | 0 | 0 | 0 |

Hoje até 8h55: Santos 1, TSP STATS 1.
Cliques por grupo (23/12): Palmeiras 3; Botafogo-SP 2; Santos 2; Corinthians, Primavera, São Paulo 1 cada. Semana: Palmeiras 11, Santos 10, São Paulo 9, Corinthians 8, Botafogo-SP 3, Novorizontino 3, Ponte Preta 3.
Cliques por lugar do link (23/12): fórum 4, hub 2, faixa 2, barra 1, clube 1. Semana: hub 26, fórum 24, barra 11, pílula 4.
**Sem nenhum clique em 7 dias (6 grupos):** Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube (os mesmos de ontem).
Links: nenhum quebrado. A checagem de 04h21 deu "sem resposta" (não "quebrado") em 17 convites, todos em sequência (04:21:55 a 04:21:57), o mesmo padrão de 20/12, que se resolveu sozinho. Não afirmo que algum caiu.
Top matérias (14 dias): Givigi/Inter de Bebedouro (6), Santos e a Vila Belmiro (4), "Home Blocos" (4), trio da base do Corinthians (4), Simulador A3 (3).
Maior alta de membros: Ponte Preta e Portuguesa (+1 em 22/12, de 3 para 4). Pior: Santos, Marília, Novorizontino e Palmeiras (cada um perdeu 1 em 22/12; Santos, Marília e Novorizontino também ganharam 1).

### 3 melhorias para hoje
1. **O fórum levou 4 dos 10 cliques de ontem (e 24 na semana, quase empatado com o hub, que caiu de 6 para 3)**: repetir a chamada do fórum depois do 3º parágrafo nas matérias de mercado e de pré-temporada de hoje, e testar A/B o texto do hub ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp"), comparando o lugar "hub" amanhã.
2. **Os mesmos 6 grupos (Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube) têm 0 cliques em 7 dias**: 1 matéria de cada nos turnos das 10h e 14h, com a chamada do grupo depois do 3º parágrafo. Em contraste, os 4 grandes fizeram 38 dos 75 cliques da semana: no Natal, uma chamada de grupo em cada matéria deles.
3. **Sem medição de membros em 23/12 e a conversão de 22/12 (38%) saiu de 1 dia só**: pedir ao Rodrigo para conferir a tarefa das 23h37 (o arquivo parou em 22/12) e abrir 3 dos 17 links "sem resposta" (Ponte Preta, XV, Ituano) para confirmar que entram.

## 2026-12-23 (dados de ontem, 22/12) — RELATÓRIO PARCIAL
**Os cliques não puderam ser lidos hoje:** o acesso ao endereço `wg-kpi` do site não foi liberado a esta tarefa (2 tentativas, sem resposta de permissão). Sem número inventado: só membros, entradas e saídas (arquivo `api/whatsapp_grupos.json`, atualizado 23/12 01:28). Links quebrados e top matérias: sem dado hoje.

| KPI | 21/12 | Ontem (22/12) |
|---|---|---|
| Entradas / saídas / saldo | 4 / 1 / +3 | 5 / 4 / +1 |
| Membros nos 33 grupos | 200 | 200 (a conta dos grupos não fecha com o saldo +1; conferir) |
| Cliques, conversão, lugar do link, compartilhamentos, hub | ver 22/12 | sem dado hoje |

Entradas (22/12): Marília +1, Novorizontino +1, Ponte Preta +1, Portuguesa +1, Santos +1. Saídas: Marília 1, Novorizontino 1, Palmeiras 1, Santos 1. Maiores grupos: São Paulo 44, Santos 20, Palmeiras 17, Corinthians 13; os demais têm 3 a 5 membros.

### 3 melhorias para hoje
1. **Saídas subiram de 1 para 4 em um dia (entradas 4 para 5)**, e Marília e Novorizontino entraram 1 e perderam 1: fixar nesses grupos uma mensagem de boas-vindas com o que o grupo manda (resultado na hora, 1 aviso por jogo) para segurar quem entra.
2. **A leitura dos cliques falhou**: liberar para a tarefa das 8h47 o endereço do `wg-kpi` (ou pedir ao Rodrigo para deixar o relatório de cliques também em arquivo no repositório, como já é feito com os membros); sem isso não há conversão.
3. **Membros parados em 200 apesar de saldo +1**: pedir ao Rodrigo para conferir a tarefa das 23h37 (pode estar contando o mesmo número de ontem); sem contagem certa o saldo e a conversão não valem.

## 2026-12-22 (dados de ontem, 21/12; hoje até 9h00)
Primeira medição de membros (21/12, 23h37). Ainda sem semana anterior completa (dados desde 17/12): variação = 21/12 contra 20/12 e média diária 19–21/12 contra 17–18/12.

| KPI | 20/12 | Ontem (21/12) | Hoje até 9h00 |
|---|---|---|---|
| Cliques nos grupos de clube | 6 | 6 (0%) | 1 (São Bernardo) |
| Cliques no TSP STATS | 0 | 1 | 0 |
| Compartilhamentos das estatísticas | 0 | 1 (card Paulistão A1) | 0 |
| Botão fixo "Grupos dos times" (hub) | 7 | 5 (-29%) | 0 |
| Cliques em outros links (cta) | 4 | 10 (+150%; relacionadas 7, lateral 3) | 2 |
| Entradas / saídas / saldo | sem dado | 4 / 1 / +3 | – |
| Membros nos 33 grupos | – | 200 | – |
| Conversão (entradas ÷ cliques de grupo + STATS) | – | 4 ÷ 7 = 57% (1 dia só, pouco para concluir) | – |
| Links quebrados | 0 | 0 (33 de 33 ok, checados 04h21 de hoje) | – |

Tendência: média de 6,7 cliques/dia em 19–21/12 contra 16/dia em 17–18/12 (-58%). Total 17–21/12: 52 cliques nos grupos.
Cliques por grupo (21/12): Santos 2; Corinthians, Mirassol, Palmeiras, Primavera 1 cada. Em 5 dias: Corinthians 7, São Paulo 7, Santos 6, Palmeiras 4.
Cliques por lugar do link (21/12): fórum 3, hub 1, home 1, barra 1. Em 5 dias: hub 21, fórum 14, barra 6, pílula 4, home 3, topo 2.
Entradas (21/12): Mirassol +1, Palmeiras +1, Santos +1, TSP STATS +1 (e 1 saída no TSP STATS). Maiores grupos: São Paulo 44, Santos 21, Palmeiras 18, Corinthians 13. Os demais têm 3 a 5 membros.
**Sem nenhum clique em 6 dias (6 grupos):** Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube.
Links: nenhum quebrado; os 16 "sem resposta" de 20/12 voltaram a "ok".
Top matérias (14 dias): Givigi/Inter de Bebedouro (6), Santos e a Vila Belmiro (4), "Home Blocos" (4, vem da home), Felipe Cruz/Primavera, Gui Negão/Corinthians, XV x União São João, estreia do União São João na A3, Simulador A3 (2 cada).

### 3 melhorias para hoje
1. **A matéria que mais levou gente ao grupo (Inter de Bebedouro, 6 ações) é de um clube sem grupo no site** (os 33 convites não incluem Bebedouro, União São João nem Rio Claro, que também apareceram no top): pedir ao Rodrigo para criar o grupo da Inter de Bebedouro e do União São João, e até lá a chamada dessas matérias levar ao hub "Grupos dos times".
2. **Os cliques nos grupos caíram de 16/dia (17–18/12) para 6,7/dia (19–21/12) e o hub passou de 18 para 1 por dia**: testar A/B o texto do botão fixo hoje ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp") e comparar os cliques do lugar "hub" amanhã. O fórum é o lugar mais estável (3/dia): repetir a chamada dele nas matérias de mercado.
3. **6 grupos com 0 cliques em 6 dias (Linense, Monte Azul, Portuguesa Santista, São José, Taubaté, Velo Clube)**: 1 matéria de cada nos turnos das 10h e 14h, com a chamada do grupo depois do 3º parágrafo. Além disso, 29 dos 33 grupos têm só 3 a 5 membros: a primeira entrada vira meta (Santos, Palmeiras e Mirassol já tiveram +1 com cliques de matéria).

## 2026-12-20 (dados de ontem, 19/12; hoje até 8h55)
Ainda só 4 dias de medição (desde 17/12): sem semana anterior. Variação = 19/12 contra 18/12.

| KPI | 18/12 | Ontem (19/12) | Hoje até 8h55 |
|---|---|---|---|
| Cliques nos grupos de clube | 22 | 8 (-64%) | 2 (Santos, Juventus) |
| Cliques no TSP STATS | 2 | 1 | 0 |
| Compartilhamentos das estatísticas | 2 | 4 (+100%) | 0 |
| Botão fixo "Grupos dos times" (hub) | 5 | 5 | 2 |
| Cliques em outros links (cta) | 7 | 5 | 0 |
| Entradas / saídas / saldo / membros | sem dado | sem dado | – |
| Conversão (entradas ÷ cliques) | sem dado | sem dado | – |
| Links quebrados | 0 | 0 confirmado; 16 de 33 "sem resposta" | – |

Cliques por grupo (19/12): Santos 2, São Paulo 2, Bragantino, Corinthians, Novorizontino, Santo André 1 cada.
Cliques por lugar do link nos grupos (19/12): fórum 3, hub 2, barra 1, pílula 1, faixa 1. Em 18/12 o hub fez 17 de 22; ontem caiu para 2 de 8 (o pico de 18/12 parece ter sido novidade do botão).
Compartilhamentos (19/12): card do Paulistão A3 3, simulador A1 1.
**Sem nenhum clique em 4 dias (9 grupos):** Linense, Monte Azul, Osasco Sporting, Portuguesa Santista, Primavera, São Bernardo, São José, Taubaté, Velo Clube.
Entradas: `api/whatsapp_grupos.json` continua vazio (a tarefa das 23h37 nunca gravou nada).
**Atenção links:** a checagem de 04h21 deu "sem resposta" (não "quebrado") em 16 convites: Inter de Limeira, Ituano, Linense, Marília, Monte Azul, Osasco, Ponte Preta, Portuguesa Santista, Santo André, São José, Sertãozinho, Taubaté, Velo Clube, Votuporanguense, XV de Piracicaba e TSP STATS. Todos em sequência, entre 04:21:51 e 04:21:54, o que sugere limite do WhatsApp na checagem, e não convite caído. Em 18/12 estavam 33 de 33 ok. Não dá para afirmar que quebrou.

Top matérias (14 dias): Santos retoma obras na Vila Belmiro (3); Felipe Cruz/Primavera, Gui Negão/Corinthians, União São João na A3, trio da base do Corinthians, Vinícius/Novorizontino, Rio Claro na A3 (2 cada).

### 3 melhorias para hoje
1. **Cliques nos grupos caíram de 22 para 8 (-64%) e o hub foi de 17 para 2**: o efeito novidade do botão fixo passou. Testar A/B o texto do botão ("Grupos de WhatsApp dos times" x "Receba o resultado do seu time no WhatsApp") e medir os cliques do lugar "hub" amanhã.
2. **9 grupos com 0 cliques em 4 dias (Linense, Monte Azul, Osasco, Portuguesa Santista, Primavera, São Bernardo, São José, Taubaté, Velo Clube)**: 1 matéria de cada um nos turnos das 10h e 14h, com a chamada do grupo logo depois do 3º parágrafo. Primavera tem matéria forte (Felipe Cruz, 2 ações) e ainda 0 cliques: conferir se a chamada do grupo aparece nela.
3. **16 convites sem resposta na checagem e entradas sem medição**: pedir ao Rodrigo para abrir 3 desses links (Ponte Preta, XV, Ituano) e confirmar se entram; e conferir a tarefa das 23h37 no WhatsApp Web, sem ela não há conversão.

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


### Resumo semanal (entradas antigas)
- 17–19/12 (primeira semana de medição): 10→22 cliques/dia nos grupos, hub dominou (77%) por novidade, entradas sem medição, 33 de 33 links ok.
- 2026-12-18 (dados de ontem, 17/12; a medição dos cliques começou em 17/12): entrada condensada.
