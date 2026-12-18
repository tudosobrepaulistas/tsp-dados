# KPIs da máquina de leads (WhatsApp + TSP STATS)

Mantém só as últimas 14 entradas; as antigas viram 1 linha de resumo por semana.
Fonte: site (`wg-kpi`) e `api/whatsapp_grupos.json` (medição das 23h37).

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
