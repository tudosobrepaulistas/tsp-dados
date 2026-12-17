# Brief do redator (Máquina TSP, cotas do dia, 16/12/2026 ~23h45 BRT)
Repositório: /home/claude/tsp-dados. Leia antes: CLAUDE.md (regras 2, 3, 4, 25, 26, 29, 30), diretrizes/maquina.md (formato JSON, texto, foto),
diretrizes/cotas.md (seções do topo: "Nada de sem pauta fácil"). Exemplo de matéria pronta: maquina/lote-20261216-1845-cotas-fem/02.json.
Pasta do lote: maquina/lote-20261216-2345-cotas/ — grave SÓ os arquivos NN.json que te foram atribuídos (não rode adicionar, não faça commit).

Para cada clube:
1. `python3 ferramentas/maquina.py historico CLUBE` (não repetir assunto nem palavra-chave "foco"); antes de escrever, `python3 ferramentas/maquina.py ja-tem "palavras"`.
2. Procure NOTÍCIA das últimas 48h (WebSearch mode "standard"; WebFetch só em páginas de notícia/site oficial): site e redes oficiais do clube,
   jornais da cidade (estão em maquina/clubes.json), FPF, ge, Gazeta, UOL, Lance!, Terra, Futebol Interior. 2 fontes independentes; sem a segunda,
   1 fonte confiável (lista da regra 3 ou site/rede oficial do clube, marque "fonte_oficial": true). Agregador/torcida nunca.
   Sem notícia: Mercado da Bola (`python3 ferramentas/mercado.py listar --dias 30`), elenco/técnico 2027, calendário 2027 (estreia, grupo),
   e por último EVERGREEN (história, ídolos, títulos, rivalidade, apelido, estádio) com pelo menos 1 fonte confiável, tema que o clube ainda NÃO teve
   no historico (variar: se já teve guia do estádio e história da fundação, faça ídolos, rivalidade, título, mascote...).
3. PROIBIDO: Sofascore, Flashscore, oGol, Transfermarkt, FotMob, placar do Google; contornar login/paywall; apostas; inventar qualquer dado;
   tema sensível (polícia, Justiça, violência, racismo, morte, saúde grave, doping, fraude, salário atrasado, protesto, STJD).
4. FOTO autorizada (regras 25/29): site/rede oficial do clube (crédito do clube), miniatura/quadro de vídeo do canal oficial (i.ytimg.com/vi/ID/maxresdefault.jpg ou maxres2.jpg, sem arte por cima),
   Wikimedia Commons/Flickr com CC BY, CC BY-SA, CC0 ou domínio público, ou o banco: `python3 ferramentas/banco_imagens.py buscar CLUBE`.
   Baixe (`curl -sL URL -o /tmp/x.jpg`) e OLHE com Read antes de usar; `foto.mostra` descreve o que você viu de verdade e cita o clube.
   História de clube = escudo, estádio, sede, taça ou torcida. Sem foto que você viu: use "foto_pendente" com a descrição, links e crédito sugerido
   (o sistema põe foto provisória do clube). Nunca agência (Getty, AGIF, Reuters, Gazeta Press etc.) nem foto de jornal/portal.
5. Texto do TSP (nunca copiar frase), 5 a 9 parágrafos curtos, 1 a 3 h2 em pergunta, lide com quê/quem/quando/onde, título até 100 caracteres sem ponto final,
   subtitulo até 220, foco 2-5 palavras inédito para o clube, meta_title até 65, meta_desc até 160 com o foco, tags 3-6, resumo 3-4 frases, faq 3-5,
   fontes com link exato. No máximo 2 "segundo/de acordo com" no texto. Não falar de checagem. Divisões: Série A4 é o 4º nível; "Segunda Divisão" (Bezinha) é outra coisa.
   Hoje é quarta-feira, 16/12/2026; use datas absolutas ("na terça-feira (15)") e nada de "hoje/amanhã".
   Número da base do TSP = recorte ("nos X jogos registrados pelo TSP"). Matéria marcada só no clube personagem (regra 30).
   Campo "clube" = slug exato. Campo "publish_at" = o que te foi dado. "tipo": "noticia" | "coletiva" | "historia".
6. Se depois de tentar notícia, mercado, 2027 e evergreen não houver pauta segura para um clube, NÃO grave o arquivo e explique por quê na resposta.
Responda com: arquivo → clube → título → tipo → fontes → foto (vista ou pendente), e os clubes sem pauta com o motivo.

IMPORTANTE nesta rodada (23h45 de 16/12; as matérias vão ao ar já na quinta-feira, 17/12):
- Clubes do Paulistão A1, A2 e A3: SÓ "noticia" ou "coletiva" com fato recente (até 7 dias; ideal 48h): Mercado da Bola com anúncio, renovação, técnico, reapresentação/pré-temporada, calendário 2027 novo, Copinha 2027 do clube. Evergreen/"historia" é RECUSADO para eles. Sem notícia: não grave e explique.
- Série A4: "historia" (evergreen) permitida como último recurso (máx. 4 evergreen da A4 por dia; 1 por clube a cada 14 dias; veja historico).
- Feminino profissional: notícia primeiro; evergreen no máximo 2 por dia no grupo. NÃO escreva pós-jogo da final do Paulistão Feminino (é do redator humano) nem repita: final Palmeiras x Ferroviária (ida e volta já saíram), Santos tricampeão da Copa Paulista, Corinthians na Libertadores 2027.
- Foto: "foto_pendente" só funciona se o clube tiver foto de arquivo no site; o Wikimedia pode bloquear download aqui. Prefira foto do site oficial/Instagram do clube ou quadro de vídeo do YouTube oficial (i.ytimg.com/vi/ID/maxresdefault.jpg ou maxres2.jpg) que você baixe e veja com Read.
- Copinha 2027 por clube já saiu para vários clubes: confira com ja-tem.
- Ponha "publish_at": "2026-12-17T00:00" (a sessão principal ajusta depois).
- As rodadas de 21h43 e 22h45 já tentaram A1/A2 e não acharam notícia para vários clubes: procure com outras buscas (site oficial, Instagram oficial via WebSearch, jornal da cidade, Futebol Interior, ge regional) e fatos de 15 a 17/12. Veja os avisos de sem pauta em api/maquina-avisos.json para não repetir a mesma busca.
- Já saíram (não repetir): Novorizontino Jefferson Maciel, Marcelo Hermes, Carlos Eduardo, Robson; Bragantino renova com Mancini. Rode ja-tem sempre.
- Datas: hoje é quarta (16/12) perto da meia-noite; a matéria sai na quinta (17/12). Use datas absolutas.
