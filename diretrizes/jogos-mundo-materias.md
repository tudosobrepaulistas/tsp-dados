# Jogos do mundo: destaques, pré-jogo e pós-jogo (01/12/2026, regra do Thiago)

- Home: os **12 mais badalados** (os 12 primeiros da lista do `destacar`), com escudo clicável (página do time/seleção).
- Página /campeonato/futebol-internacional/ mostra **só os 12 a 20 jogos em destaque** do dia. Os demais jogos ficam
  nas páginas dos campeonatos (/campeonato/<liga>/, bloco "Jogos de hoje"), e a página internacional lista
  "Outros jogos por campeonato" com link para cada liga.
- Escolha dos destaques (todo dia, depois de gravar a agenda com `pelo_mundo.py jogos`):
  `python3 ferramentas/pelo_mundo.py destacar --data AAAA-MM-DD --jogos "Casa x Fora" ...` (de 12 a 20 jogos; os 12 PRIMEIROS são os mais badalados e vão para a home).
  Prioridade: jogo com paulista do Radar, grandes da Europa (Real, Barça, City, Liverpool, Bayern, PSG, Inter, Milan,
  Juventus...), Libertadores/Sul-Americana, mata-mata de copa, clássicos, seleções. Horários espalhados no dia.
- O que falta escrever: `python3 ferramentas/pelo_mundo.py materias`.
  - **PRÉ**: uma matéria por jogo em destaque, publicada até 1 hora antes do início (de preferência na manhã do jogo).
    Conteúdo: data, hora de Brasília, onde assistir, momento dos times, desfalques e prováveis escalações (só com fonte),
    gancho paulista se houver. Nada de apostas.
  - **PÓS**: 45 minutos depois do fim (início + 2h40). Placar no título ou no subtítulo, autores dos gols só com fonte.
    Grave antes o placar: `pelo_mundo.py resultado --data D --casa X --fora Y --placar 2x1 --fontes URL [URL2]`.
- Item da Máquina (`maquina.py adicionar`): campos de sempre (tipo "noticia", revisão do Chefe de Redação, foto de jogo
  conferida) e mais:
  `"jogo_mundo": "AAAA-MM-DD|slug-casa|slug-fora"` (a chave que `materias` mostra) e `"jm_tipo": "pre"` ou `"pos"`.
  Não precisa de "clube". A liga e "futebol-internacional" entram sozinhas; a matéria NÃO vai para a home.
  No site, o card do jogo mostra o link do pré-jogo e, depois do jogo, o do pós-jogo (plugin TSP Máquina 1.9.1, tema 1.16.8).
- Fontes: as de sempre (CLAUDE.md, regra 2 e 3) e as estrangeiras de diretrizes/internacional.md. Sem fonte, não escreve.

## Agenda do dia (0h04) e horários (01/12/2026, regra do Thiago)
- Toda noite (22h47) a tarefa monta a agenda de AMANHÃ, escolhe os destaques e escreve a matéria
  **"AGENDA DE JOGOS PELO MUNDO - QUARTA - 02 DEZ 2026"**, agendada para **0h04**: `pelo_mundo.py agenda-materia --data D`
  gera o rascunho só com os dados da agenda (hora, competição, jogo, onde assistir); falta foto de jogo e Chefe.
  Item da Máquina com `"agenda_mundo": "AAAA-MM-DD"`. O bloco da home ganha o link "Agenda completa do dia".
- **Pré-jogo** de cada destaque (onde assistir, escalações e momento das equipes) antes do início: tarefa de hora em hora.
- **Pós-jogo 45 min depois do fim** (início + 2h40): a tarefa da noite cria uma tarefa única para cada horário de término
  (o card troca o link para "Veja como foi"). A tarefa de hora em hora pega o que sobrar.

## Pré-jogo completo: foto do último confronto e estatísticas (02/12/2026, pedido do Thiago)
- **Foto:** de preferência a foto do ÚLTIMO CONFRONTO entre as duas equipes (lance do jogo), tirada de matéria de veículo
  aceito ou do site oficial de um dos clubes, com o crédito do fotógrafo/agência exatamente como a fonte publica
  ("Foto: Fulano/Getty Images", "Foto: Fulano/Chelsea FC"). Abra e confira a foto; `foto.mostra` diz o jogo e o ano
  ("lance de Chelsea x Crystal Palace, Premier League 2025/26"). Sem foto do último confronto: foto de jogo recente de um
  dos dois times, com crédito. Nunca arte, escudo, montagem ou print de TV. Sem foto nenhuma, a matéria fica rascunho e
  ninguém vê: evite ao máximo.
- **Estatísticas entre as equipes (H2H):** H2 "Retrospecto do confronto": último jogo (data, competição, placar, gols),
  números gerais (vitórias de cada lado e empates) só com 2 fontes que batam ou o site oficial da liga/clube, e os últimos
  5 confrontos em tabela quando houver fonte. Número da base do TSP = recorte (regra 16).
- **Contexto:** H2 "Momento das equipes" (posição na tabela, últimos 5 resultados, artilheiro, desfalques) e "O que está em
  jogo" (briga por título, vaga europeia, rebaixamento, mata-mata), sempre com fonte e com nossas palavras.
- Rascunho de pré-jogo que ficou sem foto: `python3 ferramentas/maquina.py trocar-foto ID --url ... --credito ... --fonte ... --mostra ... --publicar` publica na hora.

## Fotos autorizadas (02/12/2026, regra 25 do CLAUDE.md) — SUBSTITUI a seção de foto acima
- Pré-jogo / onde assistir: foto do ESTÁDIO onde o jogo acontece (Wikimedia Commons com licença livre: crédito
  "Foto: <autor>/Wikimedia Commons (CC BY-SA 4.0)", ou site oficial do clube mandante). foto.mostra: "Estádio X, casa do Y".
- Pós-jogo: foto do site/rede oficial de um dos clubes ou da liga, com o crédito que eles publicam; sem isso, o estádio.
- Nunca foto de agência (AFP, Getty, Reuters, EFE...) nem de jornal/portal (Lance!, ge, ESPN...).

## Foto do pós-jogo (regra do Thiago, 08/12/2026: "feio deixar o estádio como foto do pós")
- O PÓS-JOGO leva foto DAQUELE jogo, divulgada oficialmente, nesta ordem:
  1. site ou rede oficial de um dos dois clubes (ou da liga) com a foto do jogo, crédito que eles publicam;
  2. quadro do vídeo oficial de melhores momentos do clube ou da liga no YouTube (`https://i.ytimg.com/vi/ID/maxres2.jpg`,
     sem arte nem texto por cima; crédito "Reprodução/YouTube <canal oficial>"), conferido com Read.
- Estádio no pós-jogo só como foto PROVISÓRIA, quando o clube ainda não publicou nada: o item vai com "foto_provisoria": true e
  entra em maquina/fotos_a_trocar.json. Assim que o clube publicar, troque: `python3 ferramentas/maquina.py trocar-foto ID --url ...
  --credito ... --fonte ... --mostra ... --publicar`.
- Pré-jogo e "onde assistir" continuam podendo usar o estádio (regra 25).
