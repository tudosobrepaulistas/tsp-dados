# Base de jogos do TSP (Tudo Sobre Paulista)

Esta é a base própria de jogos do tudosobrepaulista.com.br: calendário, resultados, gols, classificação e artilharia
das competições com clubes paulistas. O site lê `api/tsp.json` a cada 15 minutos (plugin TSP Jogos).
O dono é jornalista e leigo em programação: qualquer resumo para ele é curto, em português simples.

**Começo de conversa nova:** leia `diretrizes/estado-atual.md` (o que foi feito, versões, tarefas agendadas e pendências).

## Como a base é mantida
- `dados/competicoes.json`: competições acompanhadas e o status (ativa, verificar, aguardando, encerrada).
- `dados/times.json`: times. `slug_tsp` = endereço do clube no site (só clubes paulistas; os outros ficam "").
- `dados/jogos/<competicao>.json`: os jogos. Nunca edite à mão: use `python3 ferramentas/tsp.py ...` (veja `--help` no topo do arquivo).
- `dados/base/<competicao>.json`: classificação de partida (foto oficial numa data de corte). Jogos encerrados depois do corte somam por cima.
- Depois de qualquer mudança: `python3 ferramentas/tsp.py calcular` e `python3 ferramentas/tsp.py validar`, depois commit e push no main.

## Regras do jornalista (valem sempre)
1. **Nunca inventar** placar, gol, data, horário ou estádio. Não confirmou? Não registra.
2. **Resultado com 2 fontes independentes** que digam o mesmo placar. **Se não achar a segunda (30/11/2026, regra do Thiago):**
   1 fonte confiável basta (veículo da lista da regra 3 ou site/rede oficial do clube; na ferramenta, `--oficial` para site
   de clube). Agregador, site de torcida e placar de busca nunca valem, nem sozinhos. Fontes que DISCORDAM: regra 8.
   Autores e minutos dos gols: só os que as fontes confirmam; na dúvida, registre só o placar.
3. **Fontes aceitas** (matérias jornalísticas e comunicados): ge, UOL Esporte, ESPN (notícias), Lance!, Gazeta Esportiva,
   CNN Brasil, Terra, Estadão, Folha, O Globo, Agência Brasil, sites e redes oficiais dos clubes,
   notícias da CBF, da FPF e da Conmebol, e os grandes jornais regionais (Diário do Nordeste, O Povo, O Popular,
   Estado de Minas, Gazeta do Povo, Zero Hora, Correio, Jornal do Commercio e equivalentes de cada estado).
   Placar de busca do Google e de agregadores não vale como fonte. Calendário e horários: comunicados oficiais e matérias que os citam.
4. **Proibido:** copiar ou raspar bancos de dados de estatística (Sofascore, Flashscore, oGol, Transfermarkt, FotMob,
   APIs da ESPN ou de qualquer site), contornar bloqueio, login ou antirrobô. Use só WebSearch e WebFetch em páginas de notícia.
5. **Horário de Brasília** sempre (UTC-3).
6. **Jogo atrasado ou ainda rolando:** `ocorrencia ID --status atrasado` (ou em_andamento) e nova conferência em 30 min.
7. **Suspenso, adiado ou cancelado:** `ocorrencia` com `--obs` dizendo o que aconteceu (ex.: "Suspenso aos 30 do 2º tempo
   por falta de luz; CBF decide a continuação") e, se houver, `--parcial 1x0 --minuto 75`. Não conta na tabela.
8. **Fontes discordam** (uma diz um placar, outra diz outro): não registra; nova conferência em 30 min. Depois de 3 tentativas sem acordo, deixa como está e avisa no resumo.
9. **Temporada completa (09/11/2026):** além do que está abaixo, a base guarda TODOS os jogos oficiais da temporada dos
   times das Séries A e B (estaduais, Nordestão, Copa do Brasil, continentais), com escalações, para as páginas de time e
   jogador. Regras de fonte iguais (2 fontes no placar). Como fazer: `diretrizes/temporada.md`.
   **O que acompanhar:** em competição de pontos corridos (Série A, Série B, Paulistão A2/A3/A4) registre **todos** os jogos
   da rodada (a tabela depende disso). Em mata-mata, só os jogos com clube paulista. Em fase de grupos, todos os jogos
   dos grupos que têm clube paulista.
10. Commit em português: "resultado: Santos 1x2 Palmeiras (serie_a)", "calendário: rodada 34 da Série B", etc.
11. **Cotas diárias por bloco (12/11/2026):** Mirassol e Bragantino 2 matérias por dia cada (12h e 18h), Série B 2 por clube,
    feminino 8, A1 8, A2 8, A3 8, A4 8, sem divisão 8, base 4, contando redação + Máquina. **Clubes prioritários (14/11/2026):** Guarani, Ponte Preta, XV de Piracicaba, Portuguesa,
    Bragantino, Novorizontino, Mirassol, Botafogo-SP e Comercial (RP) têm no mínimo 2 matérias por dia cada, em qualquer divisão e de qualquer autor. Se a redação não fizer, a Máquina completa:
    `python3 ferramentas/maquina.py cotas` e `diretrizes/cotas.md`.
12. **Nota das matérias (14/11/2026):** todo dia às 23h59 o site dá nota de 0 a 10 a cada matéria de redator (veracidade, lide,
    clareza, profundidade, português, SEO, AEO, GEO), com ranking e relatório por redator. Roda no site, sem custo: `diretrizes/notas.md`.
    Os apontamentos do editor-chefe derrubam a nota da matéria: aponte com cuidado (só com 2 fontes).
12. **Texto do redator (14/11/2026):** quando a matéria de redator precisar, o Editor SEO corrige o texto no mesmo endereço
    e SEMPRE aponta ao redator os erros que ele cometeu (campo `erros`): a correção não tira a responsabilidade dele.
    Como fazer: `diretrizes/editor-seo.md`, seção "Correção do texto do redator".
13. **Mercado da Bola 2027 (14/11/2026):** contratações, saídas e renovações dos clubes paulistas, 1 vez por dia, com
    `python3 ferramentas/mercado.py` (`diretrizes/mercado.md`). Só negócio fechado (oficial ou acertado), 2 fontes (clube pequeno:
    1 matéria que relata o anúncio oficial). Transfermarkt: só referência. **oGol (15/11/2026, liberado pelo Thiago):** vale como fonte dos números do card
    (jogos, minutos, gols, assistências, clubes de 2026 e nascimento), lendo a página de cada jogador, sem raspagem em massa.
    Contratação e saída continuam exigindo as fontes de sempre. Escudos de clubes de fora do site: `dados/escudos_extra.json`.
14. **Pessoas (22/11/2026):** página e matéria de jogador, treinador, comissão e dirigente seguem `diretrizes/pessoas.md`
    (SEO com H1/H2/H3 e entidades ligadas; AEO com resposta de até 55 palavras logo abaixo de cada pergunta; GEO com datas,
    métricas e tabelas; dado que falta = "Em atualização"). Sofascore, oGol, Transfermarkt e Soccerway são só referência de formato.
15. **Confrontos (25/11/2026):** todo jogo futuro de competição com clube paulista (mesmo entre dois clubes de fora) tem a página
    /confronto/ completa **4 dias antes** (13/12/2026; era 3), respondendo TODAS as intenções de busca (data, hora, local, onde assistir, árbitro,
    ingressos, tabela, momento, estatísticas, artilheiros, técnicos, escalações, desfalques, retrospecto geral com 2 fontes,
    maiores vitórias, jogos marcantes). Como fazer: `diretrizes/confrontos.md`. Nada de apostas.
16. **Recorte, não total (25/11/2026, regra do Thiago):** a base ainda está recebendo as rodadas anteriores. Todo número
    calculado pela base (campanha, artilheiros, últimos jogos, aproveitamento com/sem jogador, técnico, confronto) diz
    explicitamente que é um recorte: "nos últimos 12 jogos registrados pelo TSP (de 05/10 a 22/11)". Nunca "na temporada"
    nem "na carreira" para número da base. Vale para páginas (TSP Jogos 1.9.2 / tema 1.9.7), matérias da Máquina (raio-x,
    pré e pós-jogo) e cards do Mercado da Bola. Número oficial (tabela da CBF/FPF) ou de matéria com fonte não é recorte.
17. **Paulistas pelo mundo (28/11/2026, regra do Thiago):** monitorar 20 atletas por dia que saíram de clubes paulistas
    (todas as divisões) de 2023 a 2027 para o exterior; é a base para atualizar clube atual e liga. Só vai ao site quem
    tem figurinha E dados (clube com 2 fontes, números da temporada e carreira). Como fazer: `diretrizes/pelo-mundo.md`.
18. **Onde assistir com link (28/11/2026, regra do Thiago):** jogo transmitido pela Federação Paulista (canal Paulistão no
    YouTube, Paulistão Play) leva SEMPRE o link da transmissão do jogo no YouTube, no lide e na linha "Onde assistir"
    (texto do link: "assista aqui" / "link da transmissão"). Confira o título do vídeo antes (oEmbed do YouTube:
    https://www.youtube.com/oembed?url=<link>&format=json) e só use o link se o título trouxer os dois clubes. Os demais
    canais (Globo, SporTV, Premiere, ESPN, Disney+, CazéTV, Prime etc.) vão só pelo nome, sem link.
    Achar o link: `python3 ferramentas/youtube_fpf.py achar "Clube A" "Clube B"` (lê a página de transmissões do
    canal @paulistao; jogo já disputado = vídeo "JOGO COMPLETO").
    **02/01/2027 (Thiago):** TODO pré-jogo/onde assistir com transmissão da FPF leva o link oficial do jogo DENTRO da matéria (parágrafo só
    com o link = player do YouTube, logo depois do lide) e o aviso: "A transmissão é oficial da Federação Paulista de Futebol (FPF) e acontece
    direto no canal Paulistão, no YouTube. O Tudo Sobre Paulista não tem nenhum envolvimento com a transmissão." O `achar` lê a lista inteira do canal.

19. **Feminino (29/11/2026, regra do Thiago):** todo jogo de time feminino paulista tem resultado na base, painel e pós-jogo no mesmo
    dia (05/12/2026: o pós-jogo e o painel `dados/painel_feminino.json` são atualizados JUNTOS; matéria publicada sem painel atualizado é falha), e o feminino profissional tem no mínimo 8 matérias por dia. **Base feminina (Copinha F, Sub-20 F) é base:** vai para
    "Categorias de base", nunca para o bloco do feminino profissional (`diretrizes/cotas.md`).
    **Masculino x feminino x base (06/12/2026, regra do Thiago):** página de confronto, números de time e clube do mundo contam SÓ o masculino
    profissional (plugin TSP Jogos 1.9.8 tira `fem_*` e `base_*`). Competição feminina ou de base sempre com chave própria (`fem_...`, `base_...`), inclusive no mundo.
20. **Foto de história de clube (29/11/2026):** escudo, mascote, estádio, sede, taça ou torcida; nunca um jogador qualquer (`diretrizes/maquina.md`).
21. **Paulistão A3 e A4 (29/11/2026):** no mínimo 8 notícias por bloco por dia (pode agendar), com veículos locais. Catálogo de fontes: `diretrizes/fontes-a3-a4.md`.
22. **Jogos do mundo (01/12/2026, regra do Thiago):** a página Futebol internacional mostra só os 10 a 20 jogos em destaque do dia, cada um
    com o pré-jogo mais recente e, 45 min depois do fim, o pós-jogo, escritos pela Máquina todo dia. Os demais jogos ficam nas páginas dos
    campeonatos. Como fazer: `diretrizes/jogos-mundo-materias.md`. Escudos que faltam: `pelo_mundo.py sem-escudo` e `dados/escudos_mundo.json`.
23. **Página pilar dos clubes do mundo (01/12/2026, regra do Thiago):** /clube-mundo/<slug>/ com ficha, elenco (site oficial), títulos, rivais,
    estádio, história, brasileiros, estatísticas (recorte do TSP), FAQ e jogos, para ser indexada nas buscas sobre o clube. Só com fonte;
    oGol e Transfermarkt nunca. Como fazer: `diretrizes/clubes-mundo.md` e `ferramentas/clubes_mundo.py`.
24. **Central das ligas e jogador completo (02/12/2026, regra do Thiago):** cada liga do mundo (começando pela Premier League) tem rodada a rodada
    com placar e fontes, classificação, próximos jogos com onde assistir e artilharia/assistências/cartões (`ferramentas/ligas.py`). A página do
    jogador tem nome completo, nascimento, pé, altura, contrato, características e soma da carreira (`pelo_mundo.py perfil`). Só com fonte.
25. **Só foto autorizada (02/12/2026, regra do Thiago):** nada de foto de agência (AFP, Getty, Reuters, EFE etc.) ou de jornal/portal.
    Vale: foto do site oficial do clube/federação/liga (com o crédito que eles publicam; rede social só por embed, regra 29), foto da redação ou enviada pelo
    Thiago, miniatura dos vídeos do próprio TSP e foto com licença livre do Wikimedia Commons (autor + licença no crédito).
    Pré-jogo / onde assistir: pode usar sempre a foto do ESTÁDIO onde o jogo acontece.
    Também vale Flickr com licença livre (CC0, domínio público, CC BY, CC BY-SA; nunca NC/ND). **04/12/2026 (Thiago):** foto oficial do
    clube com crédito "Divulgação/Clube" vale mesmo republicada num portal (ex.: Futebol Interior); o crédito vai para o clube. Foto do
    repórter/fotógrafo do próprio portal continua proibida. Em história de clube, foto de escudo vale (regra 20). Toda foto autorizada achada vai
    para o BANCO DE IMAGENS (`python3 ferramentas/banco_imagens.py`, `dados/banco_imagens.json`): antes de procurar foto, `buscar`.
    **05/12/2026 (Thiago), imagem com IA:** (a) matéria de REDATOR HUMANO pode usar imagem gerada com IA: o redator se responsabiliza;
    não apagar nem trocar (recomendação: legenda/crédito "Imagem gerada com IA"). A Máquina continua proibida de usar imagem de IA como foto.
    (b) Figurinhas: retrato feito com IA a partir de foto oficial, com aviso transparente no rodapé ("Montagem com IA · ilustrativa").
    (c) Estádio no pré-jogo/onde assistir (estádio de fora do Brasil ou foto ruim): pode melhorar a imagem com IA (luz, nitidez,
    enquadramento) sem mudar o estádio, mas SÓ partindo de foto que já é autorizada (oficial do clube/estádio ou Commons/Flickr livre)
    e com crédito "Autor/licença · foto editada". "Reprodução" não autoriza foto de terceiros, nem redesenhada.
26. **Pauta → foto → matéria (02/12/2026, regra do Thiago):** antes de escrever, ache a foto autorizada (regra 25) que MOSTRA o fato
    da pauta (jogo histórico = foto daquele jogo ou do clube na época; nunca foto genérica que não representa o fato).
    **08/12/2026 (Thiago: "subir tudo e trocar fotos no site"):** sem foto nova, a matéria SOBE com foto provisória autorizada do
    clube ("foto_pendente" → o `adicionar` usa arquivo do site, mesmo repetido, ou o banco de imagens) e entra em
    maquina/fotos_a_trocar.json para a redação trocar. Falta de foto não é mais motivo para "sem pauta" (diretrizes/cotas.md). **"Neste dia"/efeméride:** nada de derrota de
    clube paulista para time de fora do estado (o item leva `efemeride.resultado` e `efemeride.adversario_paulista`).
    Matéria da Máquina publicada que precisa sair do ar: `maquina.py despublicar ID --motivo "..."` (plugin Máquina 1.9.3+).
27. **Manual de Compliance (03/12/2026, regra do Thiago):** toda matéria da Máquina passa pelo check de compliance (C00–C12) com parecer
    do Chefe de Redação e selo do texto revisado: `python3 ferramentas/aplicar_revisao.py PASTA` (nunca monte `revisao` à mão). Acusação,
    polícia, Justiça, violência, racismo, morte, saúde sensível, doping, fraude, menor, crise de salário, protesto e STJD vão como RASCUNHO
    para o Thiago analisar (plugin Máquina 1.9.4+; só administrador publica). Testes: `python3 ferramentas/teste_compliance.py`. Manual: `diretrizes/compliance.md`.
28. **Ligas internacionais em alta (08/12/2026, regra do Thiago):** com os nacionais parados, pré e pós-jogo de todo jogo dos principais
    clubes das ligas internacionais e notícias diárias desses clubes por liga (4 nas grandes, 2 nas menores), modelo econômico.
    Item com `noticia_mundo`; placar: `python3 ferramentas/maquina.py cotas-mundo`. Como fazer: `diretrizes/jogos-mundo-materias.md`, seção "Ligas internacionais".
29. **Direitos de imagem, bloqueio total (08/12/2026, regra do Thiago; Lei 9.610/98; vale para Máquina E redatores humanos):**
    proibido foto de Google Imagens, de outros portais/blogs, baixada de rede social (print, download, reupload) e de agência ou
    banco pago sem licença comprada (Getty e acervos, AP, Reuters, AFP, EPA, EFE, Xinhua, Anadolu, IMAGO, Alamy, Shutterstock,
    Zuma, NurPhoto, Sipa, DPPI, Icon Sport, PA, Imagn, Mexsport, Télam, AGIF, Gazeta Press, Folhapress, Agência O Globo,
    Estadão Conteúdo, Lancepress, Fotoarena, Brazil Photo Press, FramePhoto, Código19, Futura Press, Raw Image, Staff Images,
    Magnum etc.; lista em `ferramentas/fotos_proibidas.py`). Embed da Getty também é proibido (site com anúncios).
    **Ordem permitida:** (1) assessoria oficial: sala de imprensa/Media Hub, Flickr oficial da FPF, dos clubes e entidades,
    material de Divulgação; (2) embed do post oficial (X/Instagram) do clube, atleta ou competição, sem baixar o arquivo;
    (3) Wikimedia Commons/Flickr com CC BY, CC BY-SA ou domínio público; (4) Unsplash/Pexels/Pixabay só para foto genérica
    (bola, gramado, estádio) ou arte própria com fundo livre + escudo em contexto jornalístico.
    **Crédito:** `Foto: Fotógrafo / Divulgação Clube` (ou `Foto: Rodrigo Corsi / Paulistão`); `Foto: Autor / Wikimedia Commons (CC BY-SA 4.0)`;
    `Foto: Autor / Unsplash`. Não recortar patrocinador, não mudar o contexto, não usar foto editorial em publicidade e **não
    aplicar IA generativa sobre foto real de terceiros** (suspende a letra c da regra 25; a letra b, figurinhas feitas a partir da foto de
    divulgação dos clubes, continua valendo: 08/12/2026, Thiago, "precisamos ter nosso próprio banco de imagens").
    **Pauta e matéria geradas para a redação** terminam com o bloco "📸 Sugestão Segura de Imagem" (fonte exata, legenda pronta,
    alerta de competição internacional sem acervo aberto → embed oficial ou arte própria). No site: tema 1.25.0 recusa imagem
    com metadado de agência e não deixa publicar matéria com foto/crédito de agência. Manual: `diretrizes/compliance.md`, seção "Imagens".
    **Como conseguir a foto (08/12/2026, Thiago):** (a) jogos das divisões de acesso, Copa Paulista, Copinha e feminino com transmissão
    da FPF: print de um LANCE do jogo na transmissão oficial da FPF (canal Paulistão no YouTube / Paulistão Play; a federação permite),
    crédito `Foto: Reprodução / Paulistão (FPF)`; (b) clubes: assessoria e fotógrafos parceiros que autorizaram; (c) futebol
    internacional: pré e pós-jogo com o CARD DO JOGO do TSP (`https://tudosobrepaulista.com.br/tsp-card/pre-AAAA-MM-DD-slug-casa--slug-fora.jpg`,
    `pos-` com o placar já gravado; slugs de `api/jogos_mundo.json`; crédito `Arte: TSP`), onde assistir com a foto do estádio;
    (d) jogador: Wikimedia Commons pelo nome → foto oficial do clube (elenco/Divulgação) → embed do post oficial → card com escudo.
    O aviso ao redator no site traz só a proibição e esse guia prático.
    **Jogos paulistas (08/12/2026):** o card também serve como foto PROVISÓRIA de pré e pós-jogo das divisões de acesso, base e feminino
    (`/tsp-card/pre-j<ID do jogo na base>.jpg` ou `pos-j<ID>.jpg`); a matéria entra em `fotos_a_trocar` até ter o print do lance da FPF ou
    a foto do clube. A redação humana monitora a Máquina e concentra energia nos grandes clubes.
30. **Categoria = personagem da matéria (13/12/2026, regra do Thiago):** a matéria é marcada SÓ no clube do personagem
    (técnico, jogador, dirigente) ou do clube que é o assunto. Clube só citado no texto não entra (ex.: Élio Sizenando,
    técnico do Capivariano, falando da Ponte Preta = só Capivariano). Vários clubes só em assunto de vários clubes de verdade
    (sorteio, tabela, regulamento, rodada). Vale para Máquina, redação e Editor SEO (`reescrita.clubes`).

31. **A Máquina não publica nada (13/12/2026, regra do Thiago):** toda matéria da Máquina (notícia, pós-jogo, vídeo, mundo, versão
    por clube) vai como RASCUNHO. Um redator valida o texto, analisa a foto sugerida (fica na Biblioteca de Mídia, anexada à matéria,
    não como destacada) ou põe outra autorizada e publica; ele vira o autor. Plugin TSP Máquina 1.9.8: agendadas viraram rascunho,
    troca de foto não publica, `atualiza` em matéria publicada é recusado, `publicar-rascunhos` desligado.
    **Pagamento dos redatores (fechamento de 11 a 10, a partir de 11/12/2026):** matéria própria (pauta que a Máquina não escreveu)
    R$ 5,50; matéria da Máquina validada com foto R$ 2,50. Referência diária R$ 55 (10 próprias, 22 da Máquina ou misto); teto
    R$ 70 por dia e R$ 2.035 por fechamento (370 × 5,50 ou 814 × 2,50). Passou do teto, a matéria não soma valor. MEI (R$ 85) só acima de R$ 1.000. Plugin TSP Relatório 1.11.0.
    **Estoque (13/12/2026):** no máximo 100 matérias da Máquina esperando redator e até 25 novas por turno de 4h (`maquina.py cotas`
    mostra; o `adicionar` recusa). Prioridade: 4 grandes → feminino → A1 → A2 → A3 → A4 → base, o clube mais carente primeiro.
    **Exceções que publicam direto:** coletiva e vídeo do clube (treino, entrevista; foto = print do vídeo, crédito `Foto: Divulgação/Clube
    (vídeo oficial)`) e pré-jogo (raio-x, escalações, onde assistir; 4 dias antes, página pilar que a Máquina melhora com `atualiza`).
    **Pós-jogo é do redator:** quadro de pós-jogos (menu ⚽ Pós-jogos, `api/posjogos.json` gerado pelo `tsp.py calcular`); prazo = fim do
    jogo + 30 min; status LIVRE / NO PRAZO / ATRASADO / PUBLICADO; bônus R$ 0,50 no prazo. A Máquina só faz pós-jogo com `"pedido": true`
    (Thiago ou Vinicius decidem o que ninguém pegou).
    **Coletivas e entrevistas em vídeo (13/12/2026):** cada vídeo rende 5 matérias: 1 GERAL (publica direto) + 4 DESDOBRAMENTOS
    (rascunho com revisão humana, agendados: 2+2 com 10h no mesmo dia, ou 1 por dia com 18h ou mais). Aspas só da transcrição do
    YouTube lida no navegador (`maquina/transcricoes/`). **20/12/2026 (Thiago):** mais profundidade (perfil com números e fonte, cada tema da
    fala em H2 de pergunta, contexto do clube) e desdobramentos de 2 em 2 dias quando o clube não joga logo (`--plano 2d`, 5 matérias). Como fazer: `ferramentas/coletivas.py` e `diretrizes/cotas.md`.

32. **Turnos, redatores e economia (16/12/2026, regra do Thiago):** a Máquina escreve em 4 turnos por dia (10h, 14h, 18h, 22h),
    20 matérias por turno: 8 dos 4 grandes (2 de cada) e 12 das demais equipes, de A1 até os clubes sem divisão, sempre o clube há mais
    tempo sem notícia primeiro. Pós-jogo internacional é EXTRA do turno seguinte (jogo terminou às 17h → sai no turno das 18h; às 19h →
    no das 22h). Pré-temporada: sem jogo dos paulistas; só a final do Paulistão Feminino é monitorada.
    **Redatores (19/12/2026, substitui a regra de 16/12; TSP Relatório 1.13.0):** 4 ciclos (Manhã 08h–12h59, Tarde 13h–20h59, Noite 21h–01h59,
    Madrugada 02h–07h59); no máximo 8 matérias num mesmo ciclo (passou, o site agenda para o próximo ciclo com vaga), no máximo 5 agendadas
    e 15 por dia (feitas + agendadas), próprias e da Máquina (28/12/2026, Thiago: vale para Vinicius Cotrim e todos os redatores; quem quiser
    fazer mais agenda para o dia seguinte; TSP Relatório 1.14.0). Pós-jogo livre. Relatório: Relatório → ⏱️ Ritmo da redação. Tarefas agendadas escrevem com o modelo mais leve (Sonnet); revisão forte só nos 4 grandes.
33. **Onde assistir internacional com estatística (16/12/2026, regra do Thiago):** o foco internacional é o ONDE ASSISTIR 4 dias antes,
    com os números dos dois times calculados pela Central das ligas (recorte, regra 16): vitórias/empates/derrotas, ambos marcam,
    mais de 0,5 gol no 1º tempo, mais de 1,5 / 2,5 / 3,5 gols, média de gols marcados e sofridos, jogos sem sofrer gol, escanteios e cartões.
    É estatística pura: PROIBIDO falar de aposta, palpite, odd, mercado, bet, dica ou casa de apostas. A matéria terá filtros (tema).
34. **Vídeos (17/12/2026, regra do Thiago):** todo bloco de vídeos da home tem 1 destaque + 4 menores. A Máquina transforma em matéria
    de vídeo ("...: assista") as entrevistas e coletivas dos canais oficiais de TODAS as divisões, pelo menos 1 por clube por dia quando
    o clube publicar, A1 primeiro (4 grandes + os outros 12). Grades da home nunca deixam espaço em branco (tema 1.32.0).
    **18/12/2026 (tema 1.46):** cada bloco de vídeos da home mostra matérias de vídeo dos últimos 3 dias e completa até 5 com os vídeos
    mais novos (até 10 dias) dos CANAIS OFICIAIS dos clubes (RSS do YouTube, 1 por clube; canais em maquina/clubes.json, `maquina.py youtube-canal`).
    Faltam canais da A1: Guarani, Portuguesa, Juventus, Noroeste, Capivariano e Primavera (cadastrar só o canal linkado no site oficial).
35. **Probabilidades e TSP STATS (17/12/2026, regra do Thiago):** o painel das ligas calcula probabilidade pelo modelo de Poisson
    (gols esperados = média da liga × ataque do mandante em casa × defesa do visitante fora, e vice-versa; amostra pequena puxada para
    a média da liga), com simulador, filtro de 1 a 38 jogos, destaques do jogo e a conta explicada. Nunca odd: sempre probabilidade.
    Toda matéria tem a chamada do grupo TSP STATS depois do 3º parágrafo ("Quer ver as estatísticas do <clube>?"), além do painel das ligas.
    Ligas do mundo: atualização 1 vez por dia de madrugada (4h41). Competições paulistas: atualizam a cada resultado gravado na base.
36. **Probabilidades em todo onde assistir; Packball não (17/12/2026, regra do Thiago):** toda matéria de onde assistir (mundo e,
    quando houver jogo, paulistas com liga na base) leva a seção "Probabilidades de X x Y" gerada por
    `python3 ferramentas/probabilidades.py jogo --liga CHAVE --casa A --fora B --html` (mesma conta do painel, com a explicação e o
    TSP STATS). Só probabilidade: nunca odd, aposta, palpite, mercado ou casa. **Packball:** os termos de uso proíbem copiar dados e
    extração sistemática; não baixar, raspar nem copiar de lá (só referência visual de formato, como Sofascore e oGol).
    **18/12/2026:** toda matéria de onde assistir de liga do mundo linka a página do jogo (`/jogo/<liga>/<casa>-x-<fora>/`, chave em
    api/jogos_prob.json) com o texto "tudo sobre <Casa> x <Fora>: probabilidades, momento e confronto direto".
37. **Grupos de WhatsApp medidos (17/12/2026, regra do Thiago: "tudo tem que ser medido"):** cliques (contador próprio do tema 1.36.0,
    painel "Cliques WhatsApp"), link quebrado (o site confere os 33 convites 2x/dia) e membros/entradas/saídas (tarefa diária 23h37 no
    WhatsApp Web do Rodrigo → `ferramentas/whatsapp_grupos.py registrar` → api/whatsapp_grupos.json). Links dos 32 clubes conferidos em
    17/12 (tema 1.35.1). Nunca "Redefinir link" sem trocar no site no mesmo dia. Funil: doc do projeto claude/funil-grupos-whatsapp.md.
38. **Máquina de leads (17/12/2026, regra do Thiago):** painel das ligas no tema 1.38.0 = modelo Dixon-Coles (força de ataque/defesa com
    todos os jogos, peso maior aos recentes, vantagem de casa da liga), 5 indicadores que mais se destacam com contexto (classificação,
    forma, ranking de ataque/defesa, onde assistir; campo opcional `contexto` + `contexto_fonte` no jogo da rodada), botão "Mandar no
    WhatsApp" com o link do jogo e do TSP STATS, combinação com probabilidade real (placares em comum; escanteios/cartões independentes),
    compartilhar filtro, convite ao TSP STATS e botão fixo "Grupos de WhatsApp dos times" em todas as páginas (leva a /grupos-de-whatsapp-dos-times-paulistas/; o antigo /forum/ redireciona com 301 desde 18/12/2026, tema 1.48).
    Relatório diário de KPIs e 3 melhorias às 8h47 (diretrizes/kpis-leads.md). `probabilidades.py` usa o mesmo modelo.
    Matéria (tema 1.39.0): lateral com o grupo do clube + TSP STATS; tabela e simulador do Brasileirão só de abril a novembro; caixa do
    fim leva ao grupo do clube; o contador mede também Telegram, ofertas, achadinhos, relacionadas, lateral e links do texto ("cta").
39. **Padrão das competições (17/12/2026, regra do Thiago; tema 1.40):** toda página de competição = classificação → "Estatísticas da
    <competição>" (12 cards em pares: ambas marcam sim/não, mais/menos de 0,5 no 1º tempo, de 1,5/2,5/3,5 no jogo e de 0,5 no 2º tempo,
    só jogos concluídos) → (ligas do mundo) onde assistir da próxima rodada com os 6 indicadores de cada jogo + simulador de vários jogos
    ("qual a chance de tudo isso acontecer?") → "Notícias da <competição>" (1 grande + 2 médias + 5 menores + Ver todas).
    Dados: api/painel_comp.json, gerado por `ferramentas/painel_comp.py` no fim de `tsp.py calcular` e `ligas.py gerar`.
    Home: Paulistão A1/A2 (e A3/A4 quando a FPF divulgar e a tabela entrar na base) com classificação (A-Z antes do 1º jogo) e rodada
    navegável. Matéria: fora da temporada do Brasileirão, a lateral mostra o próximo jogo e a tabela do Paulistão do clube.
    Nunca usar palavra de aposta: é "simulador", "chance", "probabilidade".
    **18/12/2026 (Thiago: "não use a palavra apostas pra nada"):** nem para negar ("sem apostas", "não é aposta", "nada de apostas"
    nas regras dos grupos): a palavra não aparece em NENHUM texto do site, matéria, chamada ou mensagem de WhatsApp (tema 1.47.1). Diga só
    "estatística" e "probabilidade". A trava interna que barra conteúdo de aposta continua.
40. **Só com 100% dos dados + raio-x (18/12/2026, regra do Thiago; tema 1.41.0):** número só é publicado quando TODOS os jogos da amostra
    têm o dado (1º/2º tempo = placar do intervalo; escanteios; cartões). Faltou um jogo → o indicador some (painel, cards, combinação,
    simulador e matérias) com o aviso "só publicamos com 100% dos dados". Raio-x do confronto (página da liga, #raio-x): filtros por time
    (casa/fora/geral, rodadas de-até, últimos N, contra os 5/10 primeiros ou últimos), placares que formam o número, gráfico jogo a jogo,
    média, mediana, desvio, confiabilidade (variação ≤35% alta, ≤70% média; poucos jogos = "amostra pequena"), faixa provável (Wilson 90%)
    e índice de dispersão (Poisson ≈ 1). Matérias de onde assistir seguem a mesma regra: indicador sem 100% dos dados não entra.
41. **Probabilidade TSP (18/12/2026, regra do Thiago; tema 1.42):** toda probabilidade publicada (painel, cards, matérias) é a média
    ponderada de 5 leituras: casa/fora (peso 5), geral (4), últimos 5 casa/fora (3), últimos 5 geral (2) e gols esperados do modelo
    Dixon-Coles (6, o único que ajusta pela força dos adversários e pela vantagem de casa). Cada leitura junta os jogos dos dois times e soma
    3 jogos na média real da liga (amostra pequena não exagera). Vitória/empate/derrota somam 100%. "Como chegamos" mostra a tabela das 5
    leituras e a conta. Tabela de placares, combinação e simulador usam o modelo. `probabilidades.py` (padrão: temporada toda) faz a mesma conta.
42. **Paulistão no padrão tabela + jogos e simulador (17/12/2026, regra do Thiago; tema 1.43 / TSP Jogos 1.9.10):** home e competições
    mostram "Tabela" (escudo, P J V E D GP GC SG %, 8 primeiros às quartas em azul, 2 últimos em vermelho, A-Z até o 1º jogo) e "Jogos"
    (rodada navegável, siglas e escudos, link de cada jogo para a página /confronto/ = onde assistir + escalações + retrospecto).
    Simuladores: /simulador-paulistao/ (A1) e /simulador-paulistao-a2/ (`dados/simulador/paulistao_a1.json`, `paulistao_a2.json`), com
    "Mandar no WhatsApp" + TSP STATS. Onde assistir do Paulistão: só quando FPF/emissora confirmar (regra 18); até lá, a página do
    confronto já está no ar e é enriquecida 4 dias antes (tarefa de confrontos). "Como chegamos" mostra o que aconteceu puro (8 de 8 = 100%)
    e o valor na conta com o ajuste de amostra.
43. **Página do jogo (18/12/2026, regra do Thiago; tema 1.44.0):** cada jogo dos próximos 14 dias das ligas do mundo tem a página
    `/jogo/<liga>/<casa>-x-<fora>/` (indexável, com SportsEvent + FAQPage) respondendo todas as buscas da partida: onde assistir (com fonte),
    horário e local, Probabilidade TSP com "como chegamos", indicadores (só com 100% dos dados), momento, últimos jogos, escalações (só com
    fonte; senão "Em atualização"), confronto direto, perguntas, notícias e outros jogos da liga. Dados: api/jogos_prob.json, gerado por
    `probabilidades.py exportar` no fim de `ligas.py gerar` (4h41). A página da liga lista os links ("Tudo sobre os próximos jogos") e
    cada cartão tem o botão para a página. Jogos paulistas continuam na página /confronto/ do plugin TSP Jogos.
44. **Medição de desempenho (19/12/2026, regra do Thiago; tema 1.50):** wp-admin → "Desempenho" (só administrador) mede sessões, visualizações,
    leituras (75% do texto), origem (orgânico, Discover, Google Notícias, IA, WhatsApp, Telegram, redes, pago, e-mail, campanha, outros sites,
    direto), todos os cliques que saem do site (Shopee, ML, Amazon, WhatsApp...) e os blocos internos, com lugar do clique, por campeonato, time,
    matéria, página e aparelho, comparando com o período anterior. Receita: Shopee automática de hora em hora (conversionReport da API de
    afiliados, ligada ao clique pelo horário); ML, Amazon, AdSense e outros lançados à mão no painel. Começou em 19/12/2026 (antes só há receita).
    Link de matéria mandado em grupo de WhatsApp leva `?utm_source=whatsapp` (sem isso conta como Direto). Equipe logada e robôs não contam; nada de dado pessoal.

45. **Escudos sempre certos (22/12/2026, regra do Thiago: "jamais pode sair assim, todos os escudos têm que sair da forma correta"):**
    card do jogo e qualquer arte só usam escudo CADASTRADO e CONFERIDO: site oficial da liga ou do clube (Premier League:
    resources.premierleague.com/premierleague25/badges/<id>.png), arquivo próprio em api/escudos-mundo/ ou arquivo do escudo
    conferido um a um na auditoria (maquina/auditoria/escudos_aprovados_20261222.json). NUNCA a imagem principal de um artigo
    da Wikipédia (saiu a foto da cidade de Brighton) e nunca a inicial do time num círculo. Sem os dois escudos conferidos, o card
    não existe (tema 1.62.0 devolve 404) e o pré-jogo espera: cadastre o escudo (`ligas.py time --escudo` e dados/escudos_mundo.json).

46. **Texto natural e só futebol (28/12/2026, regra do Thiago):** matéria com voz do TSP, fluida e reflexiva (o que a notícia significa
    para o clube e o torcedor). Fato público não leva crédito no texto (fica no rodapé); veículo citado no máximo 2 vezes, de forma
    natural, só para informação exclusiva. O TSP cobre só futebol: basquete, vôlei, futsal e outros esportes nunca entram
    (`maquina.py` recusa). Como escrever: `diretrizes/maquina.md`, seção "Texto natural".

47. **Copinha 2027: o maior hub do Brasil (28/12/2026, regra do Thiago):** de 28/12/2026 até o fim da 1ª fase (11/01/2027), no mínimo
    40 matérias de Copinha por dia (10 por turno), todas como RASCUNHO para o Thiago publicar (inclusive os pós-jogos da Copinha, que a
    Máquina escreve com `"pedido": true`). Títulos com os termos que o torcedor busca, de forma natural: "Copinha 2027", "tabela",
    "jogos de hoje", "grupos", "times", "data", "ingressos", "onde assistir" e o nome do clube ("Copinha 2027 Corinthians").
    Mistura por dia: pós de todos os jogos do dia, "jogos de hoje" + pré dos jogos grandes, clubes (todos os paulistas e os tradicionais do
    Brasil), buscas (ingressos na plataforma oficial da FPF, onde assistir, regulamento, campeões) e personagens. Dados: api/copinha.json.
    Home: bloco da Copinha logo abaixo do Paulistão A1, com contagem regressiva até a abertura (tema 1.65.0).
