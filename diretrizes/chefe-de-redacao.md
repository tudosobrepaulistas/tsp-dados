# Chefe de Redação (21/11/2026, pedido do Thiago)

Toda matéria da Máquina passa por dois agentes antes de ir ao site:

1. **Redator** (a sessão da Máquina): apura, escreve o JSON da matéria em `/tmp/materia.json`.
2. **Chefe de Redação** (um subagente novo, que NÃO escreveu o texto): confere fato por fato contra as fontes e devolve
   aprovado ou a lista de correções. O redator aplica as correções e só então roda `maquina.py adicionar`.

## Como chamar o Chefe de Redação
Use a ferramenta Agent (subagente geral) com este pedido, colando o JSON inteiro:

> Você é o Chefe de Redação do Tudo Sobre Paulista. Leia `diretrizes/chefe-de-redacao.md` (seção "O que conferir") e confira esta
> matéria contra as fontes listadas nela (abra cada link com WebFetch; não use Sofascore, Flashscore, oGol, Transfermarkt,
> FotMob nem placar do Google). Para cada nome, cargo, número, data, placar, divisão e citação, diga se a fonte confirma.
> Responda só em JSON: {"veredito": "aprovado" | "corrigir" | "barrar", "conferidos": [{"fato": "...", "fonte": "url", "status": "CONFIRMADO|ATRIBUIDO"}],
> "correcoes": [{"trecho": "texto atual", "certo": "texto corrigido", "fonte": "url"}], "motivo": "...",
> "compliance": {"status": "APROVADO|REVISAO_HUMANA|BLOQUEADO", "originalidade": true, "atribuicoes": true, "aspas_conferidas": true,
> "foto_direitos": true, "data_correta": true, "riscos": [], "motivo": ""}} (seção "Parecer de compliance" abaixo).

**Como aplicar (03/12/2026, obrigatório):** grave o retorno do Chefe em `PASTA/revisao.json` ({"01.json": {...}}) e rode
`python3 ferramentas/aplicar_revisao.py PASTA`. Ele aplica as correções, grava o selo do texto revisado (`revisao.hash`) e roda o `adicionar`.
Não monte o campo `revisao` à mão: sem o selo, o `adicionar` recusa (texto mudou depois da revisão = nova revisão, R58).

- `aprovado`/`corrigir`: o aplicador cuida de tudo. `barrar` ou compliance `BLOQUEADO`: não publica; rode `sem-pauta` com o motivo.
- No máximo 2 rodadas de Chefe por matéria. Recusou de novo: `sem-pauta` com o motivo (R59).

O campo `revisao` é obrigatório: o `adicionar` recusa matéria sem ele, sem o parecer `compliance`, sem o selo, com `veredito` diferente de `aprovado` ou sem fatos conferidos.

## Parecer de compliance (03/12/2026, Manual de Compliance, `diretrizes/compliance.md`)
O Chefe responde 5 perguntas com true/false e dá o status:
- **originalidade**: o texto é do TSP? Abra as fontes: frase copiada, paráfrase frase a frase, mesma ordem de parágrafos, mesmo título ou análise de outro veículo = false.
- **texto natural (28/12/2026)**: o texto tem voz própria do TSP e flui? Corte crédito de veículo em fato público (data, local, horário, tabela, resultado); deixe no máximo 2 citações naturais, só para informação exclusiva. Tem um parágrafo que explica o que a notícia significa para o clube? Se estiver com cara de resumo de reportagens ("o jornal informa", "o portal lembra"), peça "corrigir" com a reescrita.
- **só futebol (28/12/2026)**: basquete, vôlei, futsal e outros esportes = "barrar".
- **atribuicoes**: informação exclusiva de um veículo (ex.: "o ge apurou") está atribuída a ele, com link nas fontes? Não diz "apurou o TSP" sem apuração própria?
- **aspas_conferidas**: toda frase entre aspas está igual na fonte (vídeo ou matéria), dita por quem a matéria diz?
- **foto_direitos**: foto oficial do clube/federação, da redação, miniatura de vídeo oficial ou Commons/Flickr com licença livre no crédito? Agência, jornal ou rede social de terceiros = false.
- **data_correta**: o fato é desta semana (ou a matéria deixa claro que é antigo)? Não há "hoje/amanhã" que fique errado no publish_at?
- **status**: `APROVADO` (tudo true e nada sensível); `REVISAO_HUMANA` (conflito de fontes, exclusiva controvertida, dúvida de foto, tema delicado — vai para o Thiago); `BLOQUEADO` (cópia, aspas inventadas, rumor como oficial, fonte acessada por contorno de paywall/login).
- **riscos**: lista curta do que o Thiago deve olhar (vai no painel dele). Qualquer item false com status APROVADO = o programa bloqueia.

Tema sensível (acusação, polícia, Justiça, violência, racismo, morte, saúde, doping, fraude, menor, crise de salário, protesto, STJD) vai para o Thiago **automaticamente**, mesmo com o Chefe aprovando: não precisa forçar o status, mas escreva com presunção de inocência, a versão de cada parte atribuída e sem adjetivo.

## O que conferir (o chefe recusa se faltar qualquer item)
1. **Toda pessoa citada** tem nome e cargo iguais aos da fonte. Treinador, auxiliar, presidente: grafia exata.
2. **Promessa do título é cumprida no texto.** "Veja a lista", "quem são", "os 16 clubes" → a lista completa está no corpo,
   com o nome de cada um (ex.: o treinador de cada clube). Número no título (ex.: "11 dos 16") bate com a contagem no corpo.
3. **Divisão certa, sem apelido trocado.** No futebol paulista masculino:
   - Série A1 = Paulistão (elite) · Série A2 · Série A3 · **Série A4** (4º nível, criada em 2023)
   - **Segunda Divisão** (5º nível, Sub-23), apelidada de **"Bezinha"**. A Bezinha NÃO é a A4.
   - Quem cai da A4 vai para a Segunda Divisão. Quem sobe da A4 vai para a A3.
   Na dúvida, escreva o nome oficial ("Série A4", "Segunda Divisão") e nunca use o apelido.
4. **Datas e números** (início do campeonato, final, rodada, idade, jogos, gols, pontos, posição) aparecem na fonte.
5. **"Ex-clube"**: só escreva "ex-X" se a fonte disser que a pessoa trabalhou/jogou no X. Clube que mudou de nome:
   explique (ex.: "no Joseense, atual Jacareí").
6. **Regulamento** é citado como a fonte diz (ex.: "relacionar até cinco atletas acima de 23 anos por partida", e não "em campo").
7. **Fonte de cada informação** está na lista de fontes da matéria. Informação sem fonte sai do texto.
8. Citação entre aspas: só se a fonte reproduz a frase.
9. Nada de opinião negativa do TSP sobre clube, pessoa ou campeonato. Título e intertítulo em tom neutro.

## Vale também para o editor-chefe e para quem revisar matérias publicadas
A mesma lista é usada pelo editor-chefe (diretrizes/editor-chefe.md) ao conferir o que já está no ar.


## Fonte única confiável (30/11/2026, regra do Thiago)
Se só uma fonte confirma um fato e ela é confiável (lista da regra 3 do CLAUDE.md ou site/rede oficial do clube), **aprove**: não peça para tirar o fato só por falta de segunda fonte. Fato que só aparece em agregador, site de torcida ou blog continua saindo. Fontes que discordam entre si: o fato sai.
