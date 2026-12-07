# Especial Copa Intercontinental 2026 (07/12/2026, regra do Thiago)

- Home: bloco especial com 6 matérias: **3 do Palmeiras + 1 do Toluca + 1 do Mamelodi Sundowns + 1 do PSG** (os que seguem na disputa).
  Configuração em api/especial.json: `rivais` (só quem está vivo; tire o eliminado depois de cada jogo) e `por_rival: 1`.
  Clube de fora sem matéria: a vaga fica com o Palmeiras. Nunca matéria de clube que não participa (ex.: Palhinha/Francana).
- Matéria de clube de fora: título COMEÇA com o nome do clube e dois-pontos ("Toluca: ...", "Mamelodi Sundowns: ...", "PSG: ...").
- Tabela: base `intercontinental` (dados/jogos/intercontinental.json + `previstas` em dados/competicoes.json).
- Escudo do PSG: a Wikipédia não entrega (http 404). Enviar à mão em Ferramentas → Escudos dos clubes.

## Rotina pendente (bloqueada pela checagem automática em 07/12; criar só quando o Thiago disser "pode criar")
Nome: "Intercontinental: notícias dos adversários do Palmeiras (2 por dia, 07 a 16/12)". Agenda: CRON_TZ=America/Sao_Paulo 37 9,17 7-16 12 *.
Texto: igual ao da rotina do Grêmio (trig_01XnggPCJbZUrpPHyAWE1cJx), trocando o clube: até 09/12 Toluca (uma execução pode ser Mamelodi ou PSG);
de 09/12 à noite a 12/12 o Mamelodi (se o Palmeiras passou); de 12/12 à noite a 16/12 o PSG. "clube": "palmeiras", "campeonatos": ["intercontinental"],
título começando com o nome do adversário e dois-pontos, 2 fontes aceitas (inclui Récord, Mediotiempo, TUDN, L'Équipe, Le Parisien, TimesLIVE, SuperSport, CAF, FIFA),
foto oficial do clube/FIFA ou Commons livre, Chefe de Redação + aplicar_revisao.py, commit, push, avisar-site.
