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

Extra (14/12, 11h15 — esta execução): grave com "publish_at": "". Regra 31: a matéria vai como RASCUNHO para um redator validar;
capricho total mesmo assim. Sem foto nova conferida, "foto_pendente" é aceito (o `adicionar` põe foto provisória do clube).
Às 07h13 e 07h55 de hoje as rotinas registraram "sem pauta" para vários clubes (leia api/maquina-avisos.json: motivo e
sugestão de cada um). NÃO repita o que já está no site: procure fato NOVO de 13/12 à noite ou de 14/12 (site oficial do clube,
Instagram/X oficial via WebSearch, YouTube oficial, jornal da cidade, ge regional, Lance!, Gazeta, UOL, ESPN), e use as linhas da
diretrizes/cotas.md "Nada de sem pauta fácil" (mercado.py listar --dias 30, calendário 2027, elenco 2027, técnico/comissão, base,
vídeo do canal oficial). A1 não aceita evergreen; A2 aceita (1 por clube a cada 14 dias, tema novo).
Commons: API com pausa de 8 s e User-Agent "TSP-Maquina/1.0 (https://tudosobrepaulista.com.br)"; images.futebolinterior.com.br bloqueado no shell.
Limites: título <= 100, meta_title <= 65, meta_desc <= 160. Regra 30: só o clube personagem. Nada da seção 9-A do compliance.
Use o diretório de rascunho /tmp/claude-0/ para fotos baixadas.

Atualização 11h15: o Commons está limitando o shell (HTTP 429): use WebSearch/WebFetch para achar a página do arquivo, ou fotos do
site oficial do clube / i.ytimg.com de vídeo oficial (`curl` funciona para i.ytimg.com e www.youtube.com/feeds/videos.xml?channel_id=ID;
canais em maquina/clubes.json, campo youtube). Feed de vídeos é o melhor atalho para notícia nova de clube pequeno.
www.santosfc.com.br está bloqueado no shell. A4 aceita evergreen (1 por clube a cada 14 dias, tema novo; veja `historico`).
Matéria de feminino profissional: `clube` = slug do time feminino (ex.: "ferroviaria-feminino", "palmeiras-feminino"; confira os slugs em maquina/clubes.json).
