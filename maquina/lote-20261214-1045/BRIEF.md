# Brief do redator (Máquina TSP, cotas do dia 14/12/2026, ~06h45 de Brasília)
Repositório: /home/claude/tsp-dados. Leia ANTES: CLAUDE.md (regras 1-4, 25, 29, 30), diretrizes/maquina.md (formato do JSON,
texto, foto) e diretrizes/compliance.md seção 9-A (temas sensíveis: NÃO escreva sobre eles).
Para cada clube que te foi dado, escreva UMA matéria em JSON no arquivo indicado (formato de diretrizes/maquina.md; veja um
exemplo pronto em maquina/lote-20261213-1845/01.json). NÃO rode `adicionar`, NÃO faça commit.

Apuração:
- `python3 ferramentas/maquina.py historico CLUBE` (não repita assunto nem palavra-chave `foco`), e
  `python3 ferramentas/maquina.py ja-tem "palavras do assunto"` (nada repetido nas últimas 48h).
- Pauta, nesta ordem: notícia das últimas 48-72h (reforço, renovação, saída, técnico, calendário/pré-temporada, nota oficial)
  confirmada em 2 fontes (ou 1 fonte confiável: veículo da regra 3 do CLAUDE.md, jornal da cidade ou site/rede oficial do clube,
  com "fonte_oficial": true); coletiva/vídeo oficial com link; Mercado da Bola (`python3 ferramentas/mercado.py listar --dias 30`).
  Só para A2/A3/A4 (não A1): sem notícia, evergreen bem apurado (ídolos, títulos, rivalidade, estádio, apelido), tema ainda
  não usado pelo clube (ver historico), com fonte confiável.
- Use só WebSearch e WebFetch em páginas de notícia/site oficial. Proibido: Sofascore, Flashscore, oGol, Transfermarkt, FotMob,
  Soccerway, placar do Google, agregadores, contornar login. Nada de apostas. Nunca invente nome, data, número, fala.
- Aspas só com a frase exata da fonte. Fontes no rodapé (campo `fontes`, link exato), no máximo 1-2 "segundo/de acordo com".
- `clube` = slug do clube personagem (regra 30). Use os slugs dados.

Foto (regra 25/29): 1) `python3 ferramentas/banco_imagens.py buscar CLUBE`; 2) foto do site/rede oficial do clube publicada
com a notícia (crédito "Foto: Nome/Clube" ou "Foto: Divulgação/Clube"); 3) Wikimedia Commons com CC BY/CC BY-SA/CC0.
Nunca agência, jornal, Google Imagens, print de rede social. BAIXE (`curl -sL URL -o /tmp/claude-0/xx.jpg`) e OLHE com Read
antes; `foto.mostra` diz honestamente o que aparece (cite o clube). Matéria sobre pessoa = foto da pessoa; história do clube =
escudo/estádio/torcida/taça. Sem foto conferida: use "foto_pendente" com a descrição da foto que falta e onde achar.

Responda no final, curto: para cada arquivo, clube, título, tipo, fontes e foto (ou foto_pendente). Se um clube realmente
não tiver pauta possível depois de tentar todas as linhas, diga "SEM PAUTA: clube — motivo — sugestão" e não grave arquivo.

Extra (20h45): regra 31 — a matéria vai como rascunho para um redator; mesmo assim, capricho total. Sem foto nova conferida,
"foto_pendente" é aceito (o `adicionar` põe foto provisória do clube). Nas sessões anteriores de hoje vários clubes ficaram
"sem pauta" (veja api/maquina-avisos.json): tente linhas NOVAS (site oficial, Instagram oficial via WebSearch, jornal da cidade,
mercado.py, calendário 2027 da FPF, elenco 2027, técnico). Commons pela linha de comando está bloqueado: use WebFetch.

Extra (22h): Commons responde, mas limita (HTTP 429): use a API com pausa de 8 s entre chamadas e miniaturas de tamanho padrão
(500px/960px) com User-Agent "TSP-Maquina/1.0 (https://tudosobrepaulista.com.br)". images.futebolinterior.com.br está bloqueado no shell.
Escreva o arquivo com "publish_at": "" (a sessão principal acerta). Lembre a regra 30 (só o clube personagem) e que título <= 100,
meta_title <= 65, meta_desc <= 160 caracteres. Rode `python3 ferramentas/maquina.py historico CLUBE` ANTES de escolher o tema.

Extra (14/12, 06h45): grave com "publish_at": "". Matéria dos 4 GRANDES: só notícia NOVA (13 ou 14/12) que o site ainda não tem
(rode historico e ja-tem; o site cobriu muito em 11-13/12). Nada de tema da seção 9-A (Justiça/liminar, polícia, salário

Extra (14/12, 07h45 de Brasília): a execução das 07h13 já registrou "sem pauta" para Santos, São Paulo, Primavera, São Bernardo,
Ferroviária, Juventus e Portuguesa (veja os motivos em api/maquina-avisos.json). NÃO repita a mesma busca: procure fato NOVO
publicado desde 13/12 à noite e use as linhas que ainda não foram tentadas:
- Coletivas/vídeos (cotas.md, seções "Coletivas em vídeo" e "Blocos Vídeos ... sempre cheios"): o ÚLTIMO vídeo do canal oficial do
  clube no YouTube (entrevista, apresentação de reforço, bastidores, pré-temporada; não shorts, não transmissão de jogo de base),
  que ainda não tenha matéria (`ja-tem` com o ID e o tema). Ache pelo WebSearch e confira título e canal pelo oEmbed via WebFetch:
  https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=ID&format=json . Item `tipo: "video"`,
  `"video": {"id": "ID", "canal": "Nome do canal"}`, `"coletiva_divisao": "A1"` (ou "feminino"), título terminando em "; assista",
  1ª fonte = o vídeo; foto = https://i.ytimg.com/vi/ID/sddefault.jpg com crédito "Foto: Reprodução/YouTube <Canal>". Aspas só de
  frase que esteja na descrição do vídeo ou numa matéria que o cite; senão, só paráfrase do que título/descrição dizem.
  Vídeo com mais de 7 dias: data no lide ("em vídeo publicado em 19/11"), nunca como novidade.
- Mercado: `python3 ferramentas/mercado.py listar --dias 30` (movimento do clube ainda sem matéria própria).
- Calendário 2027, elenco 2027, técnico/comissão, base do clube (Copinha 2027), com fonte.
Tudo com fontes aceitas e nada repetido (historico + ja-tem). publish_at "". Se mesmo assim não houver nada, responda SEM PAUTA com a
linha que falhou em cada tentativa.
