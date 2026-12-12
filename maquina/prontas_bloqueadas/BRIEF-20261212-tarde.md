# Brief do redator (Máquina do TSP, cotas de 12/12/2026, tarde)

Repositório: /home/claude/tsp-dados. Antes de escrever, leia: CLAUDE.md (regras 1-4, 16, 25, 26, 29), diretrizes/maquina.md
(formato do JSON, texto, foto), diretrizes/cotas.md (topo) e diretrizes/chefe-de-redacao.md ("O que conferir").
Hoje é sábado, 12/12/2026; horário de Brasília. Escreva em português do Brasil, texto próprio do TSP (nunca copie frases).

Para cada clube que receber:
1. `python3 ferramentas/maquina.py historico CLUBE` (não repetir assunto nem palavra-chave `foco`) e
   `python3 ferramentas/maquina.py ja-tem "palavras do assunto"`.
2. Pauta (nesta ordem): notícia das últimas 48h (2 fontes, ou 1 fonte confiável/oficial com "fonte_oficial": true) →
   nota oficial/coletiva com link → Mercado da Bola (`python3 ferramentas/mercado.py listar --dias 30`) →
   calendário 2027 / elenco 2027 / comissão → (SÓ quando o brief do bloco permitir) evergreen: história, estádio, ídolos,
   títulos, rivalidade, com 1-2 fontes confiáveis. Use só WebSearch (mode "standard") e WebFetch em páginas de notícia,
   site oficial do clube, FPF. NUNCA Sofascore, Flashscore, oGol, Transfermarkt, FotMob, placar do Google; nunca contorne login.
   Nada de apostas. NADA de tema sensível (polícia, Justiça, violência, racismo, morte, saúde grave, doping, salário atrasado,
   recuperação judicial, protesto, STJD, menor de idade identificado): se a pauta for assim, troque.
3. Foto (regras 25/29): foto do site oficial do clube/FPF (crédito "Foto: Fotógrafo / Divulgação Clube" ou
   "Foto: Reprodução/Site oficial do Clube"), miniatura de vídeo oficial (https://i.ytimg.com/vi/ID/sddefault.jpg, crédito
   "Foto: Reprodução/YouTube Canal"), Commons/Flickr livre (CC BY/BY-SA/CC0, crédito com autor e licença), ou banco
   (`python3 ferramentas/banco_imagens.py buscar CLUBE`). Nunca agência nem foto de jornal/portal (foto "Divulgação/Clube"
   republicada em portal vale, com crédito ao clube). Olhe a foto: `curl -sL URL -o /tmp/x.jpg` e abra com Read.
   Preencha `foto.mostra` com honestidade. Sem foto que você conseguiu ver: use `"foto_pendente": "descrição da foto que falta,
   onde ela pode estar e crédito sugerido"` (o sistema sobe com foto provisória autorizada). História de clube = escudo/estádio.
4. Grave cada matéria como JSON na PASTA indicada (01.json, 02.json...), no formato de diretrizes/maquina.md (clube, tipo,
   titulo, subtitulo, corpo, resumo, faq, foco, meta_title, meta_desc, tags, fontes, foto ou foto_pendente). NÃO ponha
   publish_at nem revisao. Fontes com link exato e nome do veículo. Sem "segundo X" repetido no texto (máx. 2).
   Cada matéria: 5 a 9 parágrafos curtos, 1 a 3 h2 em forma de pergunta. Número da base do TSP = recorte (regra 16).
5. Valide cada arquivo sem publicar: `python3 -c "import json;json.load(open('ARQ'))"`.
   NÃO rode `maquina.py adicionar`, NÃO faça commit, NÃO mexa em outros arquivos do repositório.

Responda no fim com uma lista curta: arquivo → clube → título → fontes → foto (url ou pendente), e os clubes em que não achou
pauta (qual linha de pauta falhou).
