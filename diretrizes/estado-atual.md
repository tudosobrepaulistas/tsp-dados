# Estado atual do TSP (passa-bastão de 28/11/2026, 1h)

Leia isto no começo de uma conversa nova, junto com CLAUDE.md. Atualize ao fim de cada conversa longa.

## Versões no ar
- Tema tsp-nova-era 1.14.0 · plugin tsp-jogos 1.9.6 (ver atualizacoes/versoes.json; outra sessão também publica: sempre confira a versão antes e trabalhe em cima do zip mais novo).
- Instalação quando o atualizador demora: wp-admin → enviar o zip (Chrome do Thiago, já logado) → "Substituir instalado pelo enviado".
- Dados do feminino: depois de mudar dados/painel_feminino.json, `tsp.py calcular` e, se tiver pressa, Ferramentas → TSP · Jogos → "Ler a base agora".

## O que foi feito nesta conversa (27-28/11)
- Home: cobertura especial (api/especial.json, inc/especial.php): 6 matérias (2 grandes + 4) alternando clube e rival, só o jogo da fase atual (CSS mostra só "Final"). Ativa até 29/11 6h. Para outro jogo: editar api/especial.json.
- Clubes de fora acompanhados (página /times/<slug>/, fora dos blocos paulistas): tsp_clubes_fora() em inc/especial.php. Hoje: Estudiantes (escudo em api/escudos/estudiantes.png). Matéria com o nome no título ganha a marcação sozinha.
- Menu "Internacional" por continente (inc/internacional.php e diretrizes/internacional.md): 7 ligas + "Outras ligas" por continente; matérias internacionais fora da home.
- Menu do computador em duas linhas; simulador entre os grandes e Mirassol/Bragantino; faixa discreta de grupos de WhatsApp em cada bloco da home.
- Feminino com abas (Copa Paulista Feminina, Paulistão Feminino com chave completa, Copinha F com grupos e jogos).
- Tanabi: elenco 2027 com 19 nomes (dados/mercado.json). Figurinhas FEITAS (28/11): 18 no ar (ChatGPT do Chrome "Browser 1" + mercado.py figurinha). Petterson Martins sem figurinha (arte do clube marcada como "Conteúdo de IA").

## Conversa de 28/11 (madrugada): Radar Paulistas pelo mundo
- Tema 1.14.0 INSTALADO e conferido no ar em 28/11 1h20 (radar, ficha, faixa da home, página internacional).
  Atenção: há 2 Chromes conectados; o logado no wp-admin e no ChatGPT é o "Browser 1" (select_browser).
- Base: dados/pelo_mundo.json (7 jogadores, 6 países), ferramentas/pelo_mundo.py, diretrizes/pelo-mundo.md.
- As 2 tarefas agendadas do Radar (diária 7h37 e semanal domingo 15h43) foram BLOQUEADAS pela checagem automática ao
  criar: os textos estão em diretrizes/pelo-mundo.md; criar quando o Thiago autorizar.
- Figurinhas do Tanabi: 18 feitas e publicadas em 28/11 (commit a324a08). Tema no ar: 1.15.0 (campinho estilo Sofascore).

## Tarefas agendadas criadas nesta conversa
- trig_01A2VcAh3xFuCWVEwEviRxAB: 3 matérias do Estudiantes ("duelo de narrativas"), 28/11 0h37 (única).
- trig_011QJw23FB2uXr1KTa2MC59v: dia da final, 2 Palmeiras + 1 Estudiantes, 28/11 5h41 (única).
- trig_016n5CESaHbBetteoRBpEdmR: pós-jogo da final (placar com 2 fontes + 6 de repercussão), 28/11 19h41 (única).
- trig_01EL4G7n4SH5X3wao1wP1NaM: Copinha F, resultados nos grupos, todo dia 23h53 até 12/12 (apagar depois).
- Anteriores e que seguem: Confrontos 72h, Guia da Copinha 2027, Mercado da Bola, 4 grandes, temporada, intenções, ranking de clubes etc. (list_triggers).

## Pendências (em ordem)
1. Radar "Paulistas pelo mundo": FEITO em 28/11 (tema 1.14.0, diretrizes/pelo-mundo.md, 7 jogadores). Falta crescer a base (rotina agendada) e conferir no ar.
2. Máquina escrever matéria internacional (hoje exige clube paulista): só depois do Radar.
3. (feito 28/11) Figurinhas do Tanabi. Pendentes: fotos dos cards do Radar (Thiago escolhe: fotos dele ou escudo+bandeira), escudo do Aliança-GO, plano oGol/Transfermarkt jogador a jogador (aguarda ok), rotinas do Radar (só com "pode criar").
4. Desligar o especial depois da final (ate já é 29/11 6h; nada a fazer) e voltar a manchete normal.
5. Antigas: 21 matérias em espera sem foto; 2 rascunhos velhos da estreia da Copinha feminina (m0a93e83ce0a8, m394d142fe7fd) não devem sair; divergência Sub-17 fem SP (virada x empate) antes de liberar ma020dad7e5f8 e md1dc3306767e; páginas /sobre/ e /expediente/ (faltam foto, bio e redatores); futebol brasileiro de outros estados no início dos estaduais.

## 28/11/2026 (madrugada)
- Radar "Paulistas pelo mundo": figurinhas de Estêvão, Endrick, Luís Guilherme, Sorriso e Weverton (fotos enviadas pelo Thiago; comando novo `pelo_mundo.py figurinha ID --img --ref`). Faltam Martinelli (a foto enviada era imagem feita por IA, da TNT) e Jhon Jhon (sem foto).
- Escudo do Aliança-GO enviado à mão no painel (Ferramentas → Escudos dos clubes).
- oGol, times da A1 à A4: 121 jogadores ganharam números de 2026 e carreira (conferidos pelo clube de 2026/2027). 110 sem página achada no oGol e 27 com página que não bateu com o clube: ficam para conferência manual, um por um.
  O oGol passou a devolver páginas de outros jogadores no fim da leitura (proteção contra robô): NÃO repetir leitura em sequência; só uma página por vez, à mão.
- Radar: Thiago mandou os links do oGol de 6 jogadores; números da temporada 2026/27 (por competição) e carreira gravados com `pelo_mundo.py numeros --json` (fonte = página do oGol, só números). Tema 1.15.1 no ar: card mostra "Temporada 2026/27: J · G · A" e a ficha tem as tabelas. Jhon Jhon ainda sem link do oGol e sem foto.


## 02/12/2026: Paulistão A2 2027 montado (regulamento e tabela da FPF enviados pelo Thiago)
- 16 clubes e os 120 jogos da 1ª fase em dados/jogos/paulistao_a2.json (status da competição: aguardando). Rodadas 1 a 14 sem horário
  (sem_hora, status TBD no site) e sem estádio; rodada 15 (20/03) às 15h, estádio a definir. Fonte de calendário: campo `fonte_calendario`
  (não conta como fonte de resultado). Quando a FPF publicar a tabela detalhada: `tsp.py remarcar ID --data "AAAA-MM-DD HH:MM"`.
- Guia/intenções de busca do torneio (resumo, fórmula, regras, datas, 15 perguntas com resposta de até 55 palavras) em
  dados/competicoes.json → paulistao_a2.guia (sai em api/tsp.json). O tema ainda não lê esse campo (pendente).
- Mata-mata (quartas 7 e 14/4, semi 21 e 28/4, final 5 e 12/5): cadastrar com `--fase` e `--grupo` quando os classificados saírem.

## 03/12/2026: Manual de Compliance (enviado pelo Thiago, v1.1 em diretrizes/compliance.md)
- `ferramentas/compliance.py`: check C00–C12 em toda matéria da Máquina; detector de temas sensíveis (3,2% da fila iria para análise).
- `ferramentas/aplicar_revisao.py`: aplica a revisão do Chefe, grava o parecer de compliance e o selo do texto. Substitui o /tmp/plantao/aplicar.py.
- `ferramentas/teste_compliance.py`: T01–T15 do manual (18/18 passaram).
- Plugin TSP Máquina 1.9.4: tema sensível fica rascunho, só administrador publica, aviso "⚖️ Análise humana" no painel, registro de decisões,
  caixa "Check de compliance" no editor. Enquanto não instalar: a Máquina tira a foto da matéria sensível, e o plugin antigo a deixa como
  rascunho "esperando foto" (risco: um redator pôr foto e publicar). **Pendência: instalar o 1.9.4.**
- Fora do check: matérias dos redatores humanos, páginas de dados, Mercado da Bola, versão por clube.

## 03/12/2026 (tarde)
- Matéria do Mirassol corrigida no mesmo endereço (ficou na Série A pelos PONTOS, 44 x 43 do Botafogo; cartões só decidiram 15º x 16º com o Grêmio), com nota de correção.
- Tabela: `competicoes[].desempate_oficial` (ordem oficial quando pontos, vitórias, saldo e gols empatam). Série A: Mirassol 15º, Grêmio 16º.
- Série A 2026 completa: 380 jogos na base, batendo com a tabela oficial nos 20 times. Fechamento em `ferramentas/fechamento.py serie_a`
  (12 seções na página /campeonato/brasileiro-serie-a/; cartões com fonte em dados/fechamento/serie_a.json — ranking final completo de cartões
  ainda sem fonte que bata).
- Especial Copa do Brasil (api/especial.json): de 04/12 12h a 07/12 12h, Palmeiras x Grêmio (final 06/12 16h, Mané Garrincha). Grêmio virou
  clube de fora acompanhado (página /times/gremio/). A partir de 04/12 12h a home troca o bloco da Série A pelo Paulistão A1: 4 grandes +
  "Demais clubes" (os outros 12). Tema 1.20.1 (atualiza sozinho; se não, instalar o zip). Plugin Máquina 1.9.4 também pendente de instalação.
- 04/12 11h40: tema 1.20.2 instalado. Home SEM tabelas do Brasileirão, "Jogos de hoje no mundo" e "Paulistas pelo mundo" (pedido do Thiago);
  essas páginas ficam ligadas pelo rodapé de todo o site (coluna "Pelo mundo": futebol internacional, paulistas pelo mundo, cada liga, Libertadores)
  e pelos sitemaps (tsp-mapa-pelo-mundo.xml cobre jogadores e /clube-mundo/). Plugin Máquina 1.9.4 já está instalado (13 matérias seguradas em 04/12,
  quase todas por "riscos" leves apontados pelo Chefe — avaliar se só riscos graves devem segurar).
- 05/12 16h30: tela escura no celular = card de matéria com "bet" no endereço (ex.: ...-sportingbet-...). Um filtro fora do tema
  (provável plugin TSP Estruturas) apaga todo <a> com "bet" no href; o card se desmontava e o "véu" escuro cobria a tela. Tema 1.21.2:
  no corpo da página esses links viram /?p=ID (redireciona) e o véu fica preso ao card. Tema 1.21.3: especial com 6 matérias
  (1 destaque + 2 médias + 3 menores), n=6 em api/especial.json. Instalação direta pelo upload (fetch do zip no painel) quando o atualizador demora.

## 05/12/2026 16h40 — Regras de imagem com IA (Thiago)
- Matéria de redator humano pode usar imagem de IA (ele se responsabiliza); Máquina continua sem IA como foto. Regra 25 (a/b/c) no CLAUDE.md.
- Estádio de pré-jogo: melhorar com IA só a partir de foto autorizada, crédito "Autor/licença · foto editada".
- Figurinhas Botafogo-SP: ainda NÃO feitas; Chrome conectado em 05/12. Falta Thiago dizer quem é quem nas 8 fotos (Derek já tem referência).
- Lote 1 de atletas incompletos pedido ao Thiago (links oGol): Cesar Michelon, Lucas Zanella, Tiago Gomes, Romarinho, Ricardo Friedrich,
  Cesinha, Pedro Felipe, Wesley Dias, Sander, Richard Alexandre. 265 incompletos no total.

## 06/12/2026 — Masculino separado do feminino
- Final Copa Paulista Feminina (05/12): Corinthians 1x2 Santos, Santos campeão; painel atualizado. Regra 19: pós-jogo e painel juntos.
- Confronto Corinthians x Novorizontino mostrava jogos femininos (mesmo id de time). Plugin TSP Jogos 1.9.8: `tsp_jogos_masc()` tira fem_* e base_*
  de confronto, dossiê, números do time, forma, campinho, recorte e últimos/próximos sem liga. Mundo: não há competição feminina nos dados.
- Derek e Bruno José: nascimento, números 2026 e carreira gravados (oGol). Figurinhas: falta o Chrome com o ChatGPT logado (Browser 2 está deslogado).

## 06/12/2026 — Especial pré-jogo ao vivo da final (Grêmio x Palmeiras)
- Tema 1.21.4: "fixo" em api/especial.json (matéria destaque do especial) e título do especial numa linha. Tema 1.21.5: /wp-admin/?tsp_reler=especial.json força releitura.
- Máquina 1.9.5: "atualiza": ID → fila 'atualiza_texto' (mesmo endereço, Chefe + compliance a cada versão; tema sensível não atualiza).
- Matéria m5a6602132b2d (post 551442) /materia/gremio-x-palmeiras-ao-vivo-pre-jogo-final-copa-do-brasil/: 7 versões 14h20→15h55, fixo no especial.
- Depois de 07/12 12h o especial sai do ar sozinho ("ate"); tirar "fixo" ou trocar quando houver outro especial.

- 06/12 19h35: matéria m377d5f7f9c24 (Leila Pereira após a final da Copa do Brasil) publicada com quadro da TV Globo, crédito "Foto: Reprodução/TV Globo", por autorização expressa do Thiago só para esta matéria (exceção à regra 25; nada de logo removido). Fora disso a regra 25 continua valendo.
- 06/12 noite (penta do Palmeiras): tema 1.21.7 (especial.json "fora_home": IDs fora da home; fixo = pós-jogo da redação 551471; ao vivo 551442 fora da home) e Máquina 1.9.7 (bloco {"link": {antes, texto, url}} só para tudosobrepaulista.com.br; maquina.py aceita). Ao vivo virou "Como foi Grêmio 1x2 Palmeiras" com link ao pós-jogo. Publicadas/agendadas: Leila (falas, foto Reprodução/TV Globo autorizada), 5 da festa (Arias com foto; Abel 13 títulos, penta, viagem ao Catar, prêmio = rascunhos sem foto), apurações (títulos da Leila, Abel e as quedas, mata-matas 7x7 com o Grêmio = rascunhos; Gómez 15 títulos e gringos desde 2022 = com foto).

## 07/12/2026 tarde — Especial Copa Intercontinental e nova ordem da home (tema 1.22.0)
- Base: competição `intercontinental` (formato mata, status ativa) e 5 clubes novos em dados/times.json: psg 900112, toluca 900113,
  mamelodi_sundowns 900114, al_ahli 900115, auckland_fc 900116 (escudo pela Wikipédia; se não vier, Ferramentas → Escudos dos clubes).
  Jogos: Al-Ahli 1x0 Auckland (26/08, Jidá), Mamelodi 2x1 Al-Ahli (19/09, Pretória), Toluca x Palmeiras (09/12 14h, Jassim bin Hamad, id 91001004).
  Copa Challenger (12/12 14h, Mamelodi x vencedor) e Final (16/12 13h, Ahmad bin Ali, PSG x vencedor) estão em `competicoes[].previstas`
  (novo em tsp.py: fase prevista com vaga "Vencedor do..."). **Quando o Dérbi acabar:** `jogo-novo` da Copa Challenger com os dois clubes
  (fase "Copa Challenger"); a prevista some sozinha. Idem para a Final depois de 12/12.
- api/especial.json: de 07/12 14h a 17/12 12h, "Copa Intercontinental 2026". Formato novo `rivais` (5 clubes), `rival_max` 2 (4 do Palmeiras
  + 2 dos de fora), `tabela: true` (todos os jogos em lista, jogo do Palmeiras destacado), `busca: "Intercontinental"` (matéria do torneio sem
  clube marcado entra no especial). Tudo do torneio sai dos outros blocos. Desenho: 1 grande + 2 ao lado + 3 menores (`tsp_layout_seis`).
- Clubes de fora acompanhados (tsp_clubes_fora): psg, toluca, mamelodi-sundowns, al-ahli, auckland-fc (página /times/<slug>/; matéria com o nome
  no título ganha a marcação).
- Home no modo Paulistão (inc/home-paulistao.php), ordem do Thiago: especial (6) → os três grandes SP/Corinthians/Santos (2 de cada = 6) →
  A1 demais (8) → A2 (8) → feminino profissional (4) → A3 (8) → A4 (8) → Guia da Copinha (6) → Times de férias (Bezinha e sem divisão, 6) →
  base masculina → base feminina. Coletivas e Mercado da Bola ficaram no fim (fora da lista dele; perguntar se ficam).
- Base feminina saiu da lista Sub-20 masculina (tsp_base_ids) e ganhou bloco próprio com o painel da Copinha F.
- 07/12 14h10: tema 1.22.4 instalado. Especial = 3 do Palmeiras + 1 de cada clube vivo (Toluca, Mamelodi, PSG) — `por_rival` (diretrizes/intercontinental.md).
  Matéria do torneio só por palavra no TÍTULO (1.22.3; a da Palhinha/Francana entrou pelo texto). Ainda não há matérias de Toluca/Mamelodi/PSG no site:
  a rotina dos adversários foi bloqueada ao criar (texto em diretrizes/intercontinental.md). Escudo do PSG falta (enviar à mão).
- 07/12 14h20 (Thiago: "pode criar, você tem autonomia para tocar a redação"): cotas novas em `maquina.py cotas` e no topo de diretrizes/cotas.md
  (Corinthians/Santos/São Paulo 4 de cada por dia = URGENTE; A1 12 clubes, A2, A3: 2 de cada; A4: 1 de cada; COTA a4 = 16). `cotas` imprime 🚨 URGENTE.
  Escudo do PSG enviado à mão (anexo 551662). **Bloqueado pela checagem automática** (precisa o Thiago fazer ou aprovar no app): criar a rotina dos
  adversários da Intercontinental (texto em diretrizes/intercontinental.md), mudar a rotina "Cotas do dia" (trig_01T4yUmqYbrSnV1RJXZbzk6t) para
  de hora em hora 8h43–21h43 com o prompt novo, e disparar rotinas na hora. E-mail ao Vinicios: sem conector de e-mail (Gmail) e sem o endereço dele.

## 08/12/2026 (madrugada)
- Tema 1.24.0: aba "Números dos jogos" em lista por dia com mapa de calor, filtro por time e ordenação; páginas
  /numeros-dos-jogos/<escanteios|cartoes|gols|ambas-marcam|primeiro-tempo>/ com ranking e filtro personalizado (só estatística).
- Escudos Levante, Alavés, Villarreal (api/escudos-mundo/); artilharia LaLiga (EFE, rodada 15).
- Bundesliga 2026/27 criada (rodadas 1 a 14, tabela conferida com a oficial). Regra 28 (ligas internacionais, `noticia_mundo`, `cotas-mundo`).
- Regra 29 (fotos de agência proibidas) + tema 1.25.0 (travas e pergunta "De onde veio esta foto?"). Varredura: 1.845 mídias
  com crédito de agência e 1.825 matérias publicadas que as usavam → viraram RASCUNHO (lista em dados/compliance/). Arquivos de
  mídia ainda no servidor: apagar só com OK do Thiago.

## 10/12/2026 (madrugada)
- Tema 1.27.1: miniatura da TSP Exclusiva em sddefault (maxres sai cinza em vídeo novo); escudo reserva (clube principal ou Wikipédia) para nenhum time ficar sem logo; faixas de escudos só com clubes com logo, os com mais matérias em 7 dias primeiro; base feminina com 5 espaços (grande, médio, 3 menores); `inc/times-variantes.php` cria o time de base/feminino (Sub-20, Feminino, Feminino Sub-17...) na 1ª matéria publicada e liga a matéria a ele no lugar do clube principal.
- Escudo do Brasilis FC (enviado pelo Thiago) no time 58186 (mídia 552202; arquivo api/escudos-clubes/brasilis.png).
- Cotas novas (maquina.py cotas): férias 4/dia, base feminina 5/dia, base masculina 8/dia, coletivas em vídeo 4 por divisão (`coletiva_divisao`), feminino e A4 viram 🚨 URGENTE. Diretriz em cotas.md.
- Alerta diário 12h aos redatores (Neila, Cotrim, Jhonatan): `ferramentas/alerta_redatores.py` + tarefa agendada "Alerta de pós-jogo aos redatores (12h)" (só envia em dia com jogo de clube paulista).
- Tema 1.28.x: matéria "AGENDA DE JOGOS PELO MUNDO" mostra cards (escudo, competição, hora, onde assistir) com forma dos times: últimos 5 e últimos 5 como mandante/visitante, com data, hora e placar (só jogos registrados com fonte: api/ligas.json + placares de jogos_mundo; recorte, regra 16). H3 por jogo, resposta direta (AEO) e ItemList de SportsEvent. Escudos que faltam: `dados/escudos_mundo.json` ("escudos" = arquivo direto; "wiki" = título da Wikipédia em outra língua) e, no site, /wp-admin/?tsp_escudos_mundo=1 baixa na hora.

## 13/12/2026 (madrugada)
- Mamelodi 0x0 Palmeiras (5x4 pên.) registrado. Especial: tabela com pênaltis + resumo + próximo jogo (tema 1.28.8/1.28.9); sai da home 14/12 12h (Palmeiras volta aos 4 grandes).
- ATENÇÃO: o site estava no tema 1.29.1 (origem desconhecida, não está no repo) e foi sobrescrito pela 1.28.8. Thiago avisado; se restaurar a 1.29.1, reinstalar por cima a versão atual.
- Tema 1.29.2: aba de vídeos abaixo do especial (especial.json "coletivas"). 1.29.3: blocos "Vídeos · ..." (sem "Coletivas"). 1.29.4: um vídeo do YouTube por matéria, no meio (inc/video-meio.php). 1.29.5: fotos enquadradas pelo rosto.
- Foco das fotos: `python3 ferramentas/foco_fotos.py --n 60` depois de publicar (grava api/foco_fotos.json; commit + /wp-admin/?tsp_reler=foco_fotos.json).
- Tema no ar: 1.30.1. 1.29.6: vídeos por clube principal; Palmeiras/rivais fora dos blocos de vídeo com especial. 1.29.7: Copinha F encerrada mostra mata-mata. 1.29.8: "fixo" do especial vale com rivais (fixo=553077). 1.29.9: foco pelo topo da cabeça. 1.30.0: bloco de vídeo/play SÓ para título terminado em "assista" + vídeo/reel. 1.30.1: mínimo de 4 vídeos por bloco (busca até 120 dias).
- Regras novas no CLAUDE.md/diretrizes: regra 30 (marcar só o clube do personagem); cotas.md: blocos de vídeo com o último vídeo oficial de cada clube (data no título se > 7 dias), "Matéria de vídeo x matéria de texto", "Desdobramento de coletivas" (maquina/coletivas_semana.json; várias esperam transcrição da redação: Ituano, Marília, Botafogo-SP, Bragantino F).
- Especial Intercontinental: sai 14/12 12h; 6 pautas do Thiago (pênaltis 2026, mundiais 5 participações, Gómez/F. Anderson, Carlos Miguel, 12 jogos desde 1999, balanço 2026) na fila 07:01–11:45 de 13/12; aba "Vídeos · Intercontinental" = ids 553079, 553081, 553083, 552999.
- Copinha F: Ferroviária campeã (4x0 Fluminense, 12/12); pós-jogo + 4 matérias + Anderson de Oliveira (cargo a confirmar: fontes dizem técnico "Anderson Clayton").
- foco_fotos.py: 1.507 fotos analisadas (951 com rosto); rodar `python3 ferramentas/foco_fotos.py --n 200` depois de publicar (threads ok). Ajuste manual em api/foco_fotos.json → "manual".
- Escudo Ferroviária: enviado à mão (Ferramentas → Escudos), versão quadrada com fundo branco.
- (13/12 tarde: técnico da Ferroviária resolvido = Anderson Clayton.) Pendente: vídeos A3/A4 (União São João, São Caetano, Grêmio São-Carlense, América) na revisão do Chefe; tema 1.29.1 de origem desconhecida foi sobrescrito (Thiago avisado).

## 13/12/2026 (tarde)
- Conferido: tema no ar 1.30.1 (igual ao repo). Cotas 12h48: faltavam 53 (A4 🚨 12 clubes).
- A4: nenhuma notícia nova de 7 dias nos 12 clubes; evergreen bloqueado (14 dias por clube; Lemense 11h30 e Barretos 15h já na fila). `sem-pauta` registrado para os 12, com sugestão à redação. Thiago avisado (URGENTE).
- Pautas da Ponte Preta (19 reforços) e Portuguesa Santista já estavam publicadas; guias de Copinha de Botafogo-SP e Juventus já existem (27/11).
- foco_fotos.py --n 200: +67 fotos (994 com rosto de 1.574); site relido.
- 13h30 (Thiago): REGRA 31. A Máquina não publica nada; tudo em rascunho para o redator validar + pôr foto (R$ 2,50). Plugin TSP Máquina 1.9.8 instalado: 14 agendadas da Máquina viraram rascunho (só ficaram agendadas 4 da Neila). Pagamento novo no TSP Relatório 1.10.0 (instalado): própria R$ 5,50 (até 10/dia), Máquina R$ 2,50, teto R$ 70/dia e R$ 2.035/fechamento; fechamento passa a 11→10 (o de 10/11 foi até 10/12 para não perder o dia 10). MEI (R$ 85 acima de R$ 1.000) mantido. Comunicado aos redatores: https://claude.ai/artifact/26jbcBzsiHHPiKQYn2jqxy
- 13h50 (Thiago): ESTOQUE e EXCEÇÕES. Máquina 1.9.9 + relatório 1.11.0 instalados.
  - Estoque: máx. 100 matérias da Máquina esperando redator (site: /wp-json/tsp-maquina/v1/estoque; às 13h47 = 40) e até 25 novas por turno de 4h; `cotas` mostra e o `adicionar` recusa. Prioridade: 4 grandes → feminino → A1 → A2 → A3 → A4 → base, o mais carente primeiro.
  - Publicam direto: coletiva/vídeo do clube (print do vídeo, crédito Divulgação) e pré-jogo (intenções raio-x/escalações/onde assistir, 4 dias antes; a Máquina pode melhorar com `atualiza`). Confrontos: 4 dias antes.
  - Pós-jogo de clube paulista é do redator: menu ⚽ Pós-jogos (api/posjogos.json, gerado no `tsp.py calcular`), pegar/soltar/atribuir, status LIVRE/NO PRAZO/ATRASADO/PUBLICADO, prazo = fim estimado (início + 1h55; base + 1h40) + 30 min, bônus R$ 0,50 no prazo (fora do teto). Máquina só com "pedido": true.
  - MEI só acima de R$ 1.000.
  - Técnico da Ferroviária (Copinha F): Anderson Clayton (nome da escalação). Matéria 553143 corrigida (texto, título, SEO, FAQ, tag) com o novo `maquina.py corrigir`.
  - Comunicado atualizado com o quadro de pós-jogos.
- 14h10 (Thiago): COLETIVAS = 5 MATÉRIAS. Cada vídeo de coletiva/entrevista: 1 geral (publica direto) + 4 desdobramentos (rascunho com revisão humana; ao publicar, o plugin TSP Máquina 2.0.0 agenda sozinho no horário marcado). Agenda: 2+2 (08h e 18h, 10h no mesmo dia) se o clube joga em até 4 dias, senão 1 por dia às 10h (≥18h). Ferramenta `ferramentas/coletivas.py` (plano + transcricao). Transcrição: painel "Transcrição" do YouTube lido no navegador do app (funciona), gravada em maquina/transcricoes/. Fotos: quadros maxres1/2/3 do vídeo (miniatura e sddefault costumam ser arte do clube: não valem).
  - Piloto: Rio Branco, coletiva de Carlos Corrêa (5aLTR2rr5VY): 4 desdobramentos revisados pelo Chefe e no site como rascunho (ids 553332, 553334, 553336, 553338) para 14, 15, 16 e 17/12 às 10h07.
  - Pendente: aplicar às outras coletivas da semana (São Bento/Marcelo Cordeiro é um vídeo curto de 1 min: rende menos).

## 14/12/2026
- 00h20 (Thiago): JOGOS DO MUNDO SÓ COM ESCUDO E PÁGINA DO TIME. `pelo_mundo.py destacar` recusa jogo sem escudo (dados/escudos_mundo.json, "escudos" ou "wiki") e sem ficha (dados/clubes_mundo.json); mínimo agora 6 jogos. Tema 1.31.0: jogo cujo escudo não carregou some da página (nunca mais a inicial); agenda em cards fechados, mesma altura, forma só com 3+ jogos registrados, "pelo/pela" certo. Escudos (nome da Wikipédia) para 14 times de hoje: Obolon, Epitsentr, Kerala Blasters, Punjab, Karpaty, Kryvbas, Gaziantep, Kifisia, Piast, Zagłębie, Eldense, Andorra, Sochaux, Montpellier.
  - Pendente: fichas (página do time) dos times de hoje; o `destacar` de amanhã só passa com elas.

### 14/12/2026 00h50 — escudos que faltavam
- Escudos dos sites oficiais em `dados/escudos_mundo.json` → "escudos": Kerala Blasters, Punjab (punjabfc.com), Epitsentr (fcepicentr.com.ua), Kifisia (kifisiafc.gr) e Obolon (o servidor do TSP não baixa de fc.obolon.ua; usado o arquivo obolon.png do site oficial do Epitsentr).
- Agenda de 14/12 no ar com os 13 jogos e 0 iniciais.
- Pendente: fichas (`clubes_mundo.py adicionar`) dos times dos próximos dias; sem ficha, o `destacar` recusa o jogo.

### 17/12/2026 01h20 — economia, tema 1.32.0 e final feminina
- Tarefas agendadas: 4 turnos de 20 matérias (10h/14h/18h/22h, 8 grandes + 12 demais, pós internacional como extra), conferência 3x/dia (pré-temporada: só final feminina), onde assistir internacional 4 dias antes com estatística (9h23/15h23), vídeos 2x/dia em todas as divisões; 16 tarefas pausadas (4 vencidas + redundantes); quase tudo em Sonnet. Regras 32 a 34 no CLAUDE.md.
- Tema 1.32.0 INSTALADO: grades sem espaço vazio, vídeos 1+4 (completa com vídeos até 365 dias), Copinha F só em /campeonato/copinha-feminina/.
- Final do Paulistão Feminino (ida): Palmeiras 1x1 Ferroviária gravado (base + painel) e pós-jogo publicado (553892, foto provisória).
- Pendente: plugin com limite dos redatores (15/dia, 8 em 7h, 10 agendadas); filtros das matérias de estatística; Mercado da Bola por lista enviada pelo Thiago.
- 17/12/2026: TSP Exclusiva #177 (Adriano Rodrigues, técnico do ECUS; clube "ecus", NÃO é o União Suzano) em dados/exclusiva.json, destaque na home entre A1 e A2 até 24/12 20h; 10 matérias atemporais na fila (18/12 a 14/01, de 3 em 3 dias, 11h40, rascunho com análise do Thiago; foto sugerida = quadro do vídeo do TSP). Tema 1.44.1: página do jogo usa o escudo da Wikipédia (wk_c/wk_f do jogos_prob.json) quando falta o escudo; Newcastle em api/escudos-mundo/ (enviado pelo Thiago). 59 páginas /jogo/ conferidas com os dois escudos.
- 18/12/2026: tema 1.45.0, página do jogo: Momento dos times com bolinhas (verde V, amarelo E, vermelho D) e filtros que recalculam (últimos 3/4/5/6/8/10/todos; mandante em casa x visitante fora, os dois em casa, os dois fora, geral). Dados: hist_c/hist_f em api/jogos_prob.json (probabilidades.py exportar), placar na ótica de cada time.
- 18/12/2026: tema 1.46.3, blocos de vídeo da home sempre com 5 (1 destaque + 4): matérias de vídeo de 3 dias + vídeos novos dos canais oficiais (inc/videos-canais.php; diagnóstico admin: /wp-admin/index.php?tsp_vc_teste=1). Canais da A1 cadastrados: 10 de 16.
- 18/12/2026: tema 1.46.6, Tabela e Jogos do Paulistão na home com a mesma altura (jogos rolam por dentro). Links dos 33 grupos de WhatsApp conferidos no navegador em 18/12 01h: todos abrem o grupo certo. O checador do site (2x/dia) fica 'sem resposta' porque o WhatsApp bloqueia o servidor; conferência confiável = navegador.
- 18/12/2026: tema 1.47.0, /forum/ virou página de destino dos grupos (tráfego pago): herói com busca do time, 4 grandes em destaque, TSP STATS, demais 28 em A-Z, 3 passos, perguntas (FAQPage). Visita com utm_/gclid/fbclid conta clique como posição 'hubpago' no painel Cliques WhatsApp. 33 links conferidos de novo às 02h40.
- 18/12/2026: tema 1.48.1, página dos grupos em /grupos-de-whatsapp-dos-times-paulistas/ (e /<clube>/), 301 do /forum/ mantendo utm; JSON-LD CollectionPage+ItemList(32+STATS)+BreadcrumbList+FAQPage; resposta rápida visível; sitemap tsp-mapa-forum.xml com os novos endereços. Tópicos do fórum continuam em /forum/topico/.
- 18/12/2026: tema 1.49.3 — liga do mundo sem a lista redundante "Tudo sobre os próximos jogos"; cards da rodada em 5 + 5 (3 colunas abaixo de 960px, 2 no celular). Banner de compartilhamento dos clubes no ar (1.49.2: escudo lido em qualquer formato; /?tsp_og_clube=slug).
- 19/12/2026: tema 1.49.5 — "Leia também" de matéria sem clube (ex.: ligas do mundo) só traz matérias da mesma categoria (campeonato → série → categoria).
- 19/12/2026: tema 1.50.1 — painel Desempenho (medição própria, inc/medicao.php; tabelas tsp_m_vis, tsp_m_cli, tsp_m_conv, tsp_m_rec); Shopee leu 419 conversões (R$ 1.271,21 em 30 dias). Botões de compartilhar levam utm. TSP Relatório 1.12.0: períodos 24h, ontem, 7, 15, 30 dias e fechamentos passados.
- 19/12/2026: TSP Relatório 1.13.0 — 4 ciclos, 8 por ciclo, 8 agendadas, 16 por dia (próprias + Máquina); página Ritmo da redação (comparação entre redatores, ciclos, horas, maior lote; hora do trabalho = meta tsp_feito_em desde 19/12).
- 19/12/2026: Paulistão A3 2027 na base (120 jogos da tabela FPF, 15 times novos em dados/times.json, guia com regulamento; campeão 2026 Portuguesa Santista). Simuladores A1/A2/A3 (TSP Jogos 1.9.11): chaveamento do mata-mata (A1 jogo único + pênaltis; A2 ida/volta + pênaltis; A3 ida/volta, decide a melhor campanha), card em imagem da classificação (Compartilhar/Baixar card), textos de busca + FAQPage; página /simulador-paulistao-a3/ criada; chamada do simulador nas páginas do Paulistão (tema 1.50.4). Config em dados/simulador/*.json (campo mata).
- 19/12/2026: **Guia da Copinha 2027** (tema 1.52.0, inc/copinha.php; dados api/copinha.json por ferramentas/copinha.py, roda no `tsp.py calcular`). Página /campeonato/copinha/ com 10 abas (Jogos dia a dia, Grupos, Seu time, Chaveamento, Onde assistir, Ingressos, Sedes com histórico 2022-2026, Campeões, Regulamento, Perguntas), botão "Ver todas as abas", FAQPage + SportsEvent; bloco da home com jogos do dia e atalhos. Copinha conferida com o serviço oficial da FPF (Tabela.aspx): horários, TV e números dos jogos corrigidos; escudos oficiais da FPF (dados/copinha/fpf_clubes.json). Histórico das sedes: dados/copinha/historico_sedes_2022_2026.json.
- 19/12/2026: base da FPF 2026 (Sub-11 a Sub-20, masc. e fem., ~5.300 jogos) baixada no navegador do Thiago (localStorage da aba futebolpaulista.com.br, chaves fpf_<camp>_<cat>_<ano>) e em ~/Downloads/tsp-fpf-base-2026.json.gz. Resumo por competição já na base (dados/fpf_base/resumo_2026.json -> ferramentas/fpf_base.py -> api/base_fpf.json) e na home (tema 1.53.1: abas Sub-11 a Sub-17 masc. e Sub-12 a Sub-20 fem., notícias + competições da FPF). Falta: jogos completos de cada competição no repositório (precisa do acesso à pasta Downloads) para páginas de classificação por fase e estatísticas por time.
- 19/12/2026 (tema 1.56.0): Copinha com 32 grupos em 4x8, notícias por grupo (título com nome dos clubes), simulador até a final (aba Simulador), link do canal Paulistão em cada jogo (campo 'yt' no jogo vira 'assista aqui'), 9 dúvidas de ingresso. Pendente (etapas): guia turístico das sedes, história completa dos campeões, elencos/campinho por clube, páginas dos 128 clubes Sub-20, monitoramento diário dos 128.
- 19/12/2026 (madrugada): coletiva Léo Mendes (BoumR9QYrBI, Guerreiras TV): 1 geral + 7 desdobramentos (rascunhos 19-20/12), transcrição em maquina/transcricoes; melhores momentos da ida (RfFIVLT_Gc4, publica direto); Bruno Proton "tricampeonato" (fonte Dibradoras/Instagram, só texto, sem embed; rascunho). Horário da volta: Dibradoras diz 15h, Palmeiras 15h30 (base mantém 15h30).
- Tema 1.57.0: especial da final aceita tudo dos 2 finalistas desde 14/12 (coletivas, repercussão) + canal Guerreiras TV (UCoLllad4hG7OzhLLmm5cArA); Vídeos A1 = só os 12 (sem grandes), janela 21 dias. Faltam canais oficiais: Guarani (site não linka), Juventus, Noroeste, Portuguesa, Primavera, Capivariano; Corinthians com RSS vazio.
- Tema 1.58.0: Mercado da Bola em tarja única acima da A2 (20 mais recentes + rodízio horário de 40, sorteio com peso no navegador, rola sozinha a cada 5 s).
- Pendente: figurinhas dos elencos femininos (Ferroviária, Palmeiras) com foto oficial, crédito "Foto: Divulgação".
- 22/12/2026 · Tema 1.61.0 (REGRA INEGOCIÁVEL do Thiago: todo bloco/objeto visual da matéria alinhado em celular, tablet e computador): blocos encaixados no texto (TSP STATS, ofertas, Telegram, WhatsApp, simulador, agenda) usam `tsp_apos_paragrafo()` / `tsp_p_fins()` (inc/componentes.php), que só contam parágrafos SOLTOS — nunca dentro de cartão, tabela, lista, caixa ou figura. Bloco novo que entra no texto: use essas funções, nunca `stripos($html, '</p>')`.
- Tema 1.60.0: especial feminino com 8 (final + campanha); quadradinhos do simulador no celular; Copinha: troca de grupo por ouvinte único (#grupo-N) e simulação nos 32 grupos. TSP Máquina 2.0.1: corrige "Unknown column edit_date" ao publicar desdobramento agendado.
- 22/12/2026 · Tema 1.61.2: card do jogo (/tsp-card/pre-AAAA-MM-DD-casa--fora.jpg) também para jogos de liga fora da agenda do dia (busca nas rodadas de api/ligas.json). Antes dava 404 para pré-jogo feito com dias de antecedência → matéria sem foto → rascunho. Pré-jogo publica direto (Thiago, 22/12: "já pode publicar direto o pré-jogo"). Escudo do Brighton cadastrado (site oficial do clube). Fulham x Brighton e Ipswich x Brentford (26/12) publicados com o card. Tema 1.61.1: link de post do Instagram sozinho no parágrafo volta a virar embed.
- 22/12/2026 · ESCUDOS (regra 45): auditoria de 222 times com escudo vindo da Wikipédia → 162 conferidos (lista em maquina/auditoria/), Premier League e Championship com o escudo oficial da liga, Eintracht (site oficial), Brighton (arquivo enviado pelo Thiago, api/escudos-mundo/brighton.png). Tema 1.62.0/1.62.1: card só com escudo conferido, sem inicial, sem imagem de artigo; pós-jogo também pelas rodadas das ligas. Corrigidos: Fulham x Brighton (26/12) e Brighton x Everton (pré, 13/12). PENDENTE: ~28 pré/pós antigos (9 a 14/12) com inicial no lugar do escudo (Kifisia, OFI, Gaziantep, Karpaty, Kryvbas, Kerala, Punjab, Obolon, Epitsentr, Alianza Lima, Universitario, Cambuur, Trabzonspor, Groningen, Auckland City, Wellington, Zürich, Grasshoppers, Bolton, Wrexham, Arminia, Al-Ahli, Çorum, Amedspor, Al-Kholood, Union Saint-Gilloise, OFI, Jagiellonia, Riga, Hapoel Beer Sheva, Viktoria Plzen, seleções sub-17) e Brighton x Monaco (pré e pós).

- 24/12/2026: TSP Exclusiva #178 (Renato Peixe, técnico do Linense; vídeo kPdCuW729Ps, 1:01:07) em dados/exclusiva.json, destaque na home até 31/12 20h (29 capítulos/cortes, 4 perguntas); transcrição em maquina/transcricoes/kPdCuW729Ps.vtt; 11 matérias atemporais na fila (25/12 a 24/01, de 3 em 3 dias, 11h10, rascunho; foto = quadro do vídeo). Capítulo 4:10 sem a palavra do patrocínio de jogos (regra 39).
- 26/12/2026: escudo do Tottenham = arquivo enviado pelo Thiago com contorno branco (api/escudos-mundo/tottenham.png), em ligas e escudos_mundo.json; card de Tottenham x Brighton (29/12) refeito e posto como destacada no rascunho 555277 (mídia 555342). Dica: depois de push, o tsp_reler pode pegar a versão velha do GitHub (cache de 5 min); repetir após 5 min.
- 26/12/2026 (Thiago: 6 matérias do #178 de 2 em 2 dias): agendadas no site às 11h10 em 27/12 (tabela, 555051), 29/12 (centenário, 555053), 31/12 (elenco, 555057), 02/01 (Squadra, 555059), 04/01 (Copa Paulista, 555061) e 06/01 (recado, 555069), com a foto do vídeo como destacada (origem 'propria'). Ficam em rascunho: 555055 (15 mantidos), 555063 (gestão), 555065 (balanço), 555067 (respaldo). 555049 (223 jogadores) já publicada.

## 27/12/2026 (madrugada)
- Paulistão A4 2027 na base: 112 jogos da 1ª fase (Grupos 1 e 2, tabela básica oficial da FPF, notícia 33726, PDF lido no navegador). 12 clubes novos em dados/times.json. Regulamento: 4 de cada grupo às quartas (1ºG1 x 4ºG2...), último de cada grupo cai.
- painel_comp.py: competição com `grupo` gera `grupos` (uma tabela por grupo). Tema 1.63.x: home da A4 com as 2 tabelas lado a lado e os 4 jogos de cada grupo embaixo (simulador por grupo); base com 8 matérias por aba; bloco "Vídeos · Os quatro grandes" abaixo dos grandes (vazio enquanto o feed RSS do YouTube der erro 503; volta sozinho). Diagnóstico dos blocos de vídeo no código da home (comentário `tsp-videos`, só administrador).
- Nova tarefa agendada: "Blocos de vídeo da home: conferir e completar todos" (todo dia, 7h13).

## 28/12/2026
- Regra 46 (texto natural, só futebol) e 47 (Copinha 2027: 40 matérias/dia até 11/01, tudo em rascunho para o Thiago publicar).
- TSP Relatório 1.14.0: redatores no máximo 15 matérias por dia (feitas + agendadas) e 5 agendadas.
- Tema 1.63.3 a 1.65.0: blocos de vídeo só completos (1+4), abas da base do maior para o menor e só com clubes (seleções fora), abas da base feminina consertadas, conferência dos convites de WhatsApp em rodízio (10 por hora; antes o WhatsApp recusava o servidor), Copinha logo abaixo do Paulistão A1 com contagem regressiva.
- Tarefa "Turno de matérias" com o bloco ★ Copinha (10 por turno) de 28/12 a 11/01; depois volta ao normal sozinha.
- Pendente: contagem de membros dos grupos parada desde 22/12 (Chrome/WhatsApp Web do computador fora do ar às 23h37); propostas do TSP STATS sem resposta; tabelas da base 2027 quando a FPF publicar.
