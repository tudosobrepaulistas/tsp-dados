# Brief do redator (Máquina TSP, cotas do dia 13/12/2026, ~22h00 de Brasília)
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

Extra (22h50, esta execução): 
- PROIBIDO nesta rotina também usar oGol como fonte de números (nem "levantamento do TSP no oGol").
- O `adicionar` recusa: corpo com menos de 5 parágrafos {"p"}, mais de 2 "segundo o/de acordo com" (use NO MÁXIMO 1), título > 100.
- Já vistos hoje como "sem pauta" (api/maquina-avisos.json): não insista no mesmo ângulo; procure linha nova (site oficial,
  Instagram oficial via WebSearch, jornal da cidade, mercado.py listar --dias 30, calendário 2027, elenco, técnico, vídeos).
- História (evergreen) tem trava de 1 por clube a cada 14 dias: Inter de Limeira, Santo André, São José, Jabaquara, Desportivo
  Brasil, Vocem, Colorado, ECUS, Jacareí, Lemense, Taquaritinga, Independente e Tanabi estão BLOQUEADOS para história.
- Item de VÍDEO (tipo "video", regra de diretrizes/cotas.md "Coletivas em vídeo"): {"tipo":"video","video":{"id":"ID","canal":"Nome do canal"},
  "coletiva_divisao":"A1|A2|A3|A4|feminino"}, 1ª fonte = https://www.youtube.com/watch?v=ID, foto = https://i.ytimg.com/vi/ID/sddefault.jpg
  com crédito "Foto: Reprodução/YouTube <Canal>", título terminando em "; assista". Sem transcrição (não há navegador): descreva só o
  que o título e a descrição do vídeo dizem (oEmbed + feed https://www.youtube.com/feeds/videos.xml?channel_id=UC...), sem aspas
  inventadas; complete com contexto confirmado (divisão, grupo, estreia 2027) com fonte. Vídeo com mais de 7 dias: data no lide.
