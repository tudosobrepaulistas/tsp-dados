# Cotas diárias (regra do Thiago, 07/12/2026 às 15h52 — VALE ESTA; as de baixo são histórico)

| Bloco | Por dia |
|---|---|
| **4 grandes (Palmeiras, Corinthians, Santos, São Paulo)** | **4 matérias da MÁQUINA de cada um (16)**, fora as da redação humana. Faltou = 🚨 URGENTE (aviso ao Thiago e e-mail ao Vinicios Cotrim, vinicioscotrim@tudosobrepaulista.com.br, pelo Gmail tudosobrepaulistas@gmail.com) |
| Paulistão A1 (12 clubes) | 2 de cada; **Guarani, Mirassol, Botafogo-SP e Bragantino: 2 a 3** |
| Paulistão A2 | **Ponte Preta, XV de Piracicaba, Ituano, Santo André, Inter de Limeira e São José: 3**; os demais 1 a 2 |
| Paulistão A3 | 1 a 2 de cada |
| Paulistão A4 | 1 de cada |
| Futebol feminino profissional | 3 a 6 no total |
| Copinha (antes do torneio) | 6 no total |
| Base masculina + feminina | 8 no total |

O primeiro número é o MÍNIMO (o `cotas` cobra); o segundo é o ideal, só com notícia boa (sem encher de texto parecido: o Google
pune matéria quase igual, diagnóstico de SEO de 22/11). Ordem: 4 grandes → A1 → A2 (os de 3 primeiro) → A3 → A4 → base → Copinha → feminino.
`python3 ferramentas/maquina.py cotas` mostra o que falta agora e imprime 🚨 URGENTE quando os grandes estão atrás; `maquina.py grandes` aponta o grande mais atrasado.

## Nada de "sem pauta" fácil (regra do Thiago, 08/12/2026)
Em 07/12 as rotinas registraram "sem pauta" para dezenas de clubes e quase nada subiu. A partir de agora:
- **Foto não é motivo para parar.** Sem foto nova, mande "foto_pendente" com a descrição: o `adicionar` sobe a matéria com foto
  PROVISÓRIA autorizada do clube (arquivo do site, mesmo repetida, ou banco de imagens) e anota em maquina/fotos_a_trocar.json;
  a redação troca a foto no site depois. Só não sobe se o clube não tiver nenhuma foto autorizada: então ponha uma no banco
  (`banco_imagens.py`, escudo/estádio do Commons ou do site oficial) e tente de novo.
- **Falta de notícia do dia não é "sem pauta"** em nenhum bloco (A1 inclusive). Use, nesta ordem: Mercado da Bola (`mercado.py
  listar --dias 30`: reforço, saída, renovação, técnico), calendário 2027 (estreia, sequência, primeiro clássico), elenco 2027
  (quem fica, quem chega), técnico e comissão, base do clube, história/ídolos/estádio (evergreen, uma por clube e sem repetir tema:
  `maquina.py historico CLUBE`). Os 4 grandes sempre têm notícia do dia: procure no site oficial, nas redes e em ge, UOL, Lance!, ESPN.
- "Sem pauta" só vale depois de tentar todas essas linhas para aquele clube, e o resumo diz qual linha falhou.

## Economia de modelo (regra do Thiago, 07/12/2026: "diminua a inteligência nas protocolares, mesma qualidade")
- **Protocolares** = nota oficial, anúncio de reforço/renovação/saída, agenda e horário de jogo, convocação, resultado simples de base,
  matérias de A3, A4 e base, Guia da Copinha com pauta pronta. Nelas, a sessão principal só escolhe a pauta e a foto; o TEXTO é
  escrito por um subagente com `model: "sonnet"` e o Chefe de Redação também roda com `model: "sonnet"`. As regras (2 fontes, foto
  autorizada, compliance, aplicar_revisao.py) são as mesmas: a qualidade não muda, só o custo.
- **Ficam no modelo forte (opus)**: matérias dos 4 grandes que não são protocolares (bastidores, análise, coletiva com falas), tema
  sensível (seção 9-A do manual de compliance), apuração com fontes que discordam e a Intercontinental.
- Busca: WebSearch "standard" primeiro; "extended" só quando a primeira vier fraca.

# Cotas diárias (regra do Thiago, 07/12/2026 — VALE ESTA; as seções antigas abaixo ficam só como histórico)

Contando redação + Máquina, todo dia:

| Bloco | Mínimo por dia |
|---|---|
| **Três grandes fora o Palmeiras (Corinthians, Santos, São Paulo)** | **4 de CADA um** — faltou = **URGENTE**: avisar o Thiago (resumo começando com 🚨 URGENTE) e o Vinicios Cotrim por e-mail (vinicioscotrim@tudosobrepaulista.com.br, pelo Gmail tudosobrepaulistas@gmail.com) |
| Palmeiras | especial da Copa Intercontinental (3 por dia no especial; rotina dos 4 grandes + rotina da Intercontinental) |
| Paulistão A1 (os outros 12 clubes) | **2 de CADA clube** |
| Paulistão A2 (16) | **2 de CADA clube** |
| Paulistão A3 (16) | **2 de CADA clube** |
| Paulistão A4 (16) | **1 de CADA clube** (por enquanto) |
| Futebol feminino | 8 |
| Clubes sem divisão | 8 |

Ordem de execução: três grandes → A1 → A2 → A3 → A4 → feminino → base → sem divisão. `python3 ferramentas/maquina.py cotas` mostra
o que falta agora (a meta de cada clube cresce ao longo do dia: 8h → 0, 21h → cheia) e imprime 🚨 URGENTE quando os grandes estão atrás.
Qualquer problema na cobertura (cota que não fecha, site fora, matéria com erro): o Vinicios Cotrim precisa dar atenção especial às matérias.

# Cotas diárias por bloco da home (regra do Thiago, 11 e 12/11/2026)

Todo dia o site precisa ter, **contando redação + Máquina**:

| Bloco | Mínimo por dia | Como |
|---|---|---|
| 4 grandes | 1 a cada 1h30 (8h às 23h) | tarefa própria (`diretrizes/grandes.md`) |
| Mirassol + Bragantino | **2 de cada** | 1 de cada até 12h e a 2ª de cada até 18h |
| Série B (paulistas) | **2 de cada clube** | |
| Clubes prioritários: Guarani, Ponte Preta, XV de Piracicaba, Portuguesa, Bragantino, Novorizontino, Mirassol, Botafogo-SP e Comercial (Ribeirão Preto) | **2 de cada**, em qualquer divisão | regra de 14/11/2026: vale qualquer autor; 1 até 12h e a 2ª até 18h. Os que já estão em Mirassol + Bragantino ou na Série B contam lá |
| Futebol feminino | **8** | variando entre as 8 equipes do Paulistão Feminino |
| Paulistão A1 (clubes fora das Séries A e B) | **8** | |
| Paulistão A2 | **8** | o clube há mais tempo sem matéria primeiro |
| Paulistão A3 | **8** | idem |
| Paulistão A4 | **8** | idem |
| Clubes sem divisão | **8** | idem |
| Base (masculina e feminina) | **4** | categoria no título: Sub-20, Sub-17, Sub-15... |

Se a redação não fez, a Máquina faz. A Máquina nunca passa da conta: só completa o que falta.

## Passo a passo (tarefa "Cotas do dia": 11h43, 17h43 e 21h43)

1. `python3 ferramentas/maquina.py cotas`. Ele conta o que saiu hoje no site e diz quanto falta **agora**
   (a meta cresce ao longo do dia; às 21h vale a meta cheia). Se disser "tudo em dia", termine.
2. Ordem: Mirassol + Bragantino → Série B → clubes prioritários → base → A1 → A2 → A3 → feminino → A4 → sem divisão.
   No máximo **14 matérias por execução**. Em cada bloco use os clubes listados, na ordem (o mais esquecido primeiro),
   e PRIMEIRO as pautas que aparecem embaixo de cada um (abra os links).
3. Conteúdo, nesta ordem: notícia das últimas 48h confirmada em 2 fontes → coletiva/nota oficial com link →
   (só A2, A3, A4, sem divisão e feminino) evergreen bem apurado dentro dos limites do `adicionar`
   (estádio, ídolos, títulos, rivalidades, como o clube está hoje para 2027). Mirassol, Bragantino, Série B e A1
   (Guarani e Portuguesa incluídos): só notícia ou coletiva. XV de Piracicaba e Comercial seguem a regra da divisão deles. Base: jogos, convocações, renovações e destaques das categorias, confirmados.
4. Mesmas regras de sempre (`diretrizes/maquina.md`): foto real com crédito, olhada (Read), `foto.mostra` honesto;
   fontes no rodapé; nada inventado; nada de apostas; sem repetir assunto (`maquina.py historico CLUBE`).
5. Horário: `"publish_at"` = agora + 5 min, somando 3 min a cada matéria seguinte (dois itens não podem ter o mesmo
   horário). Mirassol/Bragantino na execução das 11h43: `publish_at` 12:00 e 12:03; na das 17h43: 18:00 e 18:03.
6. Depois de cada matéria: `python3 ferramentas/maquina.py adicionar /tmp/materia.json`, commit
   ("máquina: cota - <bloco> - <clube> - <assunto>") e push. No fim: `python3 ferramentas/maquina.py avisar-site`.
7. Sem notícia nem evergreen possível para um clube: `maquina.py sem-pauta CLUBE --motivo ... --sugestao ...` e passe ao próximo.
8. Resumo: placar de cada bloco no fim (rode `cotas` de novo) e o que não deu e por quê.

## Prioridades de 19/11/2026 (pedido do Thiago)
- **Paulistão A4 é prioridade**: 8 matérias por dia, sempre logo depois de Mirassol + Bragantino. O A4 ficou 2 dias sem matéria (17 e 18/11): não pode se repetir.
- **Paulistão A1 (clubes de férias)**: o bloco da home precisa mostrar os 10 clubes (Botafogo-SP, Capivariano, Ferroviária, Guarani, Juventus, Noroeste, Novorizontino, Portuguesa, Primavera e São Bernardo): **1 matéria de cada clube por dia** (regra de 24/11/2026), nos horários 08:00, 09:40, 11:20, 13:00, 14:40, 16:20, 18:00, 19:40, 21:20 e 22:00 (um clube por horário).
- **A2 e A3: equilíbrio**. A ferramenta conta as matérias de cada clube nos últimos 7 dias (redação + Máquina) e mostra primeiro os clubes com menos cobertura. Não escreva sobre o clube que a redação já cobriu bem enquanto houver clube do mesmo bloco com 0 ou 1 matéria na semana.
- Ponte Preta continua no bloco do **Paulistão A2**.
- Ordem de execução: Mirassol + Bragantino → A4 → clubes prioritários → A1 → A2 → A3 → base → feminino → sem divisão.

## Regras de 22/11/2026 (Thiago)
- **Paulistão A1 (10 clubes de férias): no mínimo 2 matérias de cada clube por dia.**
- **Futebol feminino: no mínimo 8 matérias por dia (profissional).** REGRA FIXA (29/11/2026): todo jogo de time feminino paulista
  tem resultado na base (`tsp.py jogo-passado`), painel (`dados/painel_feminino.json`) e pós-jogo no MESMO dia, até 2h depois do fim.
  Se só uma fonte aceita confirmar o placar, nova conferência a cada 30 min (ge, Gazeta, Lance!, Terra, UOL, FPF, site/redes do clube,
  Futebol Interior); depois de 3 tentativas, avise no resumo. Nunca deixar o jogo sem resultado de um dia para o outro sem aviso.

## Regras de 24/11/2026 (Thiago)
- **Base feminina é BASE, nunca feminino profissional (29/11/2026, regra do Thiago).** Copinha Feminina, Sub-20, Sub-17... do feminino
  vão para o bloco "Categorias de base" (tema 1.15.7): o título leva "Copinha Feminina" ou "Sub-20" (o `adicionar` recusa sem isso) e a
  matéria conta na cota da base. Nunca entra no bloco "Futebol Feminino", que é só do time profissional.
- **Clubes sem divisão: 6 textos atemporais por dia** pelas buscas mais feitas de cada clube (`dados/pautas_evergreen.json`, comando `maquina.py evergreen`). Ver `diretrizes/evergreen.md`.

## Regras de 24/11/2026, à tarde (Thiago: "a máquina não entrou em ação")
- **Paulistão A1: 1 matéria de cada um dos 10 clubes por dia**, uma por horário: 08:00, 09:40, 11:20, 13:00, 14:40, 16:20, 18:00, 19:40, 21:20 e 22:00.
- **Mirassol e Bragantino: 2 por dia cada (12h e 18h)**, sem exceção.
- **Sem foto conferida não é mais motivo para a matéria ficar parada.** O `adicionar` usa sozinho a foto de arquivo do clube (a mais recente de outra matéria do TSP, com o crédito original do fotógrafo ou do clube) e a matéria é publicada. Só fica como rascunho se não existir nenhuma foto de arquivo.
- **"Sem pauta" é o último recurso.** Antes de desistir de um clube, passe por TODOS os do bloco e use os formatos permitidos (notícia, coletiva, nota oficial, vídeo do canal oficial, Mercado da Bola, e evergreen onde a diretriz permite).

### Foto de arquivo sem repetir (24/11/2026, Thiago: "três fotos repetidas e que não conecta com a matéria")
- A foto de arquivo só vem de matéria marcada **só** com aquele clube, com a foto enviada para aquela matéria e legenda sem outro clube.
- Cada foto usada fica em `maquina/fotos_usadas.json` e **nunca** é usada de novo. Sem foto nova que sirva, a matéria fica rascunho para o redator.

## Novas metas de 10/12/2026 (regra do Thiago)

- **Times de férias** (Segunda Divisão/Bezinha e clubes sem divisão, grupo `sem_divisao`): **pelo menos 4 por dia**, cada uma de um clube diferente, o mais esquecido primeiro.
- **Base feminina:** **5 por dia**, variadas (clubes e categorias diferentes). Título com "feminino/feminina" e a categoria (Sub-20, Sub-17...). Na home, o bloco tem 5 espaços: 1 grande, 1 médio e 3 menores.
- **Base masculina:** 8 por dia (separada da feminina).
- **Feminino profissional:** mínimo de 3 por dia, e a falta vira 🚨 URGENTE no placar (o Thiago cobrou dois dias sem feminino).
- **A4:** 1 por clube por dia. Com 8 ou mais clubes sem matéria, vira 🚨 URGENTE.

## Matéria de vídeo x matéria de texto (13/12/2026, regra do Thiago: "colocou como vídeo, porém é matéria; isso não pode mais acontecer")
- O site (tema 1.30.0) só põe nos blocos "Vídeos · ..." e só mostra o botão de play quando a matéria TEM o vídeo (YouTube ou reel) E o
  título TERMINA em "assista" ("...; assista" ou "...: assista"). Isso é exclusivo do item de vídeo.
- Matéria de texto (desdobramento, repercussão, entrevista com vídeo no meio) NUNCA termina o título em "assista": continua matéria,
  mesmo com o vídeo incorporado.

## Coletivas em vídeo (10/12/2026, regra do Thiago)

São 4 por dia de CADA divisão: A1 (os 16 da A1, Palmeiras incluído, todas as competições masculinas profissionais), A2, A3, A4 e feminino.
O padrão é o bloco escuro "Coletivas" da home. Cada matéria traz o vídeo da coletiva ou entrevista mais recente do clube, com o canal citado no texto.

1. Ache o vídeo no canal OFICIAL do clube, da FPF ou do veículo que transmitiu (YouTube), com no máximo 3 dias. Confira o título pelo oEmbed:
   `https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=ID&format=json`. O título e o autor (canal) dizem de quem é.
2. Item `tipo: "video"`, com `video: {"id": "ID", "canal": "Nome do canal"}` e `coletiva_divisao: "A1" | "A2" | "A3" | "A4" | "feminino"`.
   A 1ª fonte é o próprio vídeo.
3. Título no padrão: "Clube: <quem> dá coletiva/entrevista após/antes de <fato>; assista". O texto resume as falas em discurso indireto, e as aspas só podem ser
   frases curtas que estejam no vídeo ou numa matéria que o cite. Diga o canal: "no canal oficial do clube no YouTube (TV Xxx)".
4. Foto: a miniatura do próprio vídeo, `https://i.ytimg.com/vi/ID/sddefault.jpg` (nunca maxresdefault, porque sai cinza em vídeo novo), com o crédito `Foto: Reprodução/YouTube <Canal>`.
5. Não achou vídeo novo da divisão? Passe para o próximo clube da divisão. Não invente nem repita um vídeo que já tem matéria (a ferramenta recusa).
6. **Blocos "Vídeos · <divisão>" sempre cheios (13/12/2026, regra do Thiago: "preciso dos últimos vídeos desses 16 clubes"):** quando a
   divisão não tiver coletiva de até 3 dias, vale o ÚLTIMO vídeo do canal oficial de cada clube que ainda não está no bloco, de qualquer
   tipo (entrevista, coletiva, bastidores, apresentação, treino, pré-temporada), um por clube, até o bloco ter 5. Não vale transmissão de jogo
   da base nem shorts. Vídeo com mais de 7 dias leva a data no título ou no lide ("em vídeo de 19/11") e nunca é tratado como novidade.
   Clube sem canal cadastrado: ache o canal oficial (link no site oficial do clube) e grave com `maquina.py youtube-canal SLUG URL`.
   Placar: `python3 ferramentas/maquina.py cotas`, linha "Coletivas em vídeo".

## Desdobramento de coletivas (13/12/2026, regra do Thiago; refeita às 14h)

Pedido do Thiago: todo vídeo de coletiva ou entrevista do canal oficial de um clube rende PELO MENOS 5 matérias na semana.
Ferramenta: `python3 ferramentas/coletivas.py` (leia o topo do arquivo).

1. **Transcrição primeiro:** abra o vídeo no navegador (painel do app Claude), clique em "Mostrar transcrição" e copie o texto do painel.
   Grave com `python3 ferramentas/coletivas.py transcricao ID < texto.txt` (fica em `maquina/transcricoes/ID.txt`). É legenda automática:
   aspas só com as palavras da transcrição (corrija pontuação e maiúsculas); trecho duvidoso vira paráfrase fora das aspas.
   Sem navegador (sessão sem o app aberto): a coletiva fica `aguardando_transcricao` em `maquina/coletivas_semana.json`.
2. **Plano:** `python3 ferramentas/coletivas.py plano ID --clube SLUG` dá os horários e as fotos.
3. **Matéria 1, a GERAL:** sobre o vídeo, tipo `video`, título terminado em "assista", foto = `maxresdefault` do vídeo. **Publica direto.**
4. **Matérias 2 a 5, os DESDOBRAMENTOS:** um tema forte e diferente em cada (mercado/reforços, elenco, planejamento/calendário,
   estilo de jogo, torcida/estádio, história pessoal, meta da temporada, frase forte), tipo `coletiva` com
   `"desdobramento": {"video": ID, "n": 2..5, "agendar_em": "..."}` (o `plano` imprime pronto). Vídeo no meio do texto
   (`{"p": "https://www.youtube.com/watch?v=ID"}`), canal citado, foto = print do vídeo (`maxres1`, `maxres2`, `maxres3`; o 4º repete um quadro, porque miniatura e `sddefault` costumam ser arte do clube),
   crédito `Foto: Divulgação/<Clube> (reprodução do vídeo oficial)`. Ficam em **RASCUNHO com revisão humana**; quando o redator clica em
   Publicar, a matéria fica **agendada** sozinha para o horário marcado (plugin TSP Máquina 2.0.0). Vale R$ 2,50 ao redator.
5. **Agenda:** `2+2` (2 no dia seguinte e 2 no outro, 10h entre as do mesmo dia: 08h e 18h) quando o clube joga nos próximos 4 dias;
   senão `1x4` (1 por dia, 4 dias seguidos, 24h entre uma e outra, nunca menos de 18h). Forçar: `--plano 2+2` ou `--plano 1x4`.
6. **Chefe de Redação:** confere as aspas contra `maquina/transcricoes/ID.txt` (diga isso no pedido a ele) e o resto contra as fontes.
7. **Regra 30:** marca só o clube de quem falou. Antes de cada uma: `maquina.py ja-tem "palavras"` (não repetir ângulo nem foco).
8. **Controle:** registre a coletiva e as 5 pautas (tema, data, status) em `maquina/coletivas_semana.json`.
