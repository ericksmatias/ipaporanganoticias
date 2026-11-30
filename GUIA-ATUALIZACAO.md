# Guia: como o site se atualiza sozinho (passo a passo para leigos)

## Como funciona (a ideia em 4 linhas)
1. O **Gonçalinho continua publicando no Blogger**, como sempre. O Blogger é a "redação".
2. O **GitHub** guarda o site novo. Um "robô" (a Action) vai ao Blogger **a cada 10 minutos**, copia as matérias novas e salva no site.
3. O **GitHub Pages** coloca no ar tudo o que o robô salvou. Você não faz nada.
4. Além do robô, quando alguém abre o site, o próprio navegador também pergunta ao Blogger se há algo novo. Se o robô atrasar, o leitor ainda vê a matéria nova.

> Regra de ouro: **não apague nem desative o blog no Blogger.** O site novo só lê dele.

---

## Parte A — Ligar o robô (faça uma vez)

**Passo 1. Liberar o robô para salvar no repositório**
1. Abra o repositório no GitHub (github.com/ericksmatias/ipaporanganoticias).
2. Clique em **Settings** (engrenagem, no topo).
3. Menu da esquerda: **Actions** → **General**.
4. Role até **Workflow permissions** e marque **Read and write permissions**. Clique em **Save**.
   (Sem isso o robô baixa as matérias mas não consegue salvar.)

**Passo 2. Conferir se as Actions estão ligadas**
1. Clique na aba **Actions** (no topo, ao lado de Pull requests).
2. Se aparecer um botão verde "I understand my workflows, go ahead and enable them", clique nele.

**Passo 3. Rodar o robô na mão, para testar**
1. Na aba **Actions**, clique em **Atualizar notícias do Blogger** (lista da esquerda).
2. Clique em **Run workflow** (botão à direita) → **Run workflow** de novo.
3. Espere 1 a 2 minutos e atualize a página. Deve aparecer uma linha com **bolinha verde ✔**.
   - **Verde:** funcionou.
   - **Vermelha ✖:** clique nela, depois em "update" e copie o erro que aparece. Me mande que eu resolvo.
4. Volte para a aba **Code**. Se houve matéria nova, aparece um commit "Atualiza matérias do Blogger" feito por github-actions[bot]. Se não houve, tudo bem: o robô só salva quando há novidade.

**Passo 4. Conferir o Pages**
1. **Settings → Pages**.
2. Em **Build and deployment**: Source = **Deploy from a branch**, Branch = **main**, pasta = **/docs**. Salve.
Cada vez que o robô salva algo, o Pages republica sozinho em ~1 minuto.

---

## Parte B — Teste de verdade (faça antes da virada)
1. Peça ao Gonçalinho para publicar uma matéria de teste no Blogger (ou publique você).
2. Abra o site novo. Em segundos deve aparecer o aviso "1 matéria nova do site original" (é o navegador buscando ao vivo).
3. Espere até 15 minutos e abra o site em uma **aba anônima**. A matéria deve estar lá sem aviso (o robô já salvou).
4. Copie o link `.../p/...html` dessa matéria e cole no WhatsApp: deve aparecer título e foto.

Se os 4 itens deram certo, está pronto.

---

## Parte C — Dia da virada (trocar o site antigo pelo novo)
1. **Domínio:** em Settings → Pages → **Custom domain**, escreva `ipaporanganoticias.com.br` e salve. O GitHub mostra quais registros DNS criar; quem gerencia o domínio (Registro.br, por exemplo) precisa apontar para o GitHub. Marque **Enforce HTTPS** quando liberar.
2. **Avise o robô do novo endereço:** no arquivo `docs/config.json`, preencha `"siteUrl": "https://ipaporanganoticias.com.br"`. No arquivo `.github/workflows/update.yml`, troque a linha `SITE_URL: https://...github.io/...` por `SITE_URL: https://ipaporanganoticias.com.br`. (Isso acerta as prévias do WhatsApp e o sitemap.)
3. **Links antigos:** já funcionam. Quem abrir um link do blog antigo (`/2026/11/titulo.html`, `/p/sobre-o-autor.html`, `/search/label/...`) é levado para a matéria equivalente no site novo.
4. **Blogger:** continue com o blog existindo (mesmo sem domínio próprio nele). É dele que as notícias saem.
5. Depois da virada, mande o link novo no WhatsApp e confira uma matéria no celular.

---

## Parte D — Rotina e problemas comuns
- **Uma vez por semana, olhe a aba Actions.** Deve ter bolinhas verdes recentes.
- **O GitHub pode pausar robôs agendados** em repositório sem nenhuma atividade por 60 dias. Se isso acontecer, entre em Actions e clique em **Enable workflow**. Mesmo pausado, o site continua mostrando as matérias novas pelo feed ao vivo.
- **"A matéria nova não aparece":** (1) confirme que ela está **publicada** no Blogger (não rascunho); (2) espere 10 a 15 minutos; (3) rode o robô na mão (Parte A, passo 3); (4) se continuar, me mande o link.
- **Matéria apagada ou corrigida no Blogger:** a correção é copiada na próxima rodada. Matéria **apagada** no Blogger continua no site até eu remover do arquivo de dados (me avise).
- **Quando eu mexer no site:** se você for subir arquivos novos, antes baixe as atualizações do robô (`git pull --rebase`), senão o GitHub reclama de conflito.

---

## Parte E — Perguntas frequentes
**Posso deixar o robô rodar de 1 em 1 minuto?** Não. O GitHub só aceita agendamento de no mínimo **5 em 5 minutos** e, na prática, atrasa alguns minutos. Por isso o robô ficou em 10 minutos. Para o leitor, a atualização parece imediata porque o navegador também busca ao vivo no Blogger. O robô garante só a prévia no WhatsApp, a busca e as editorias.

**Tem limite de matérias?** Não. Na **primeira vez** que o robô roda depois desta versão ele baixa **todas** as matérias do blog (pode levar alguns minutos e gera um commit grande, é normal). Depois disso, a cada 10 min ele só traz as novas, e **uma vez por dia (03h23)** ele refaz tudo para pegar edições e exclusões feitas no Blogger. Para forçar agora: Actions → "Atualizar notícias do Blogger" → Run workflow → marque **"Baixar TUDO"**.

**Se eu subir arquivos novos, apaga as matérias?** As matérias ficam em `docs/data` (`store`, `idx`, `latest.json`, `manifest.json`) e `docs/p`. Se você sobrescrever essas pastas com uma cópia antiga, as matérias mais novas somem até a próxima rodada do robô (no máximo 10 minutos, ou rode na mão). Para não ter surpresa, ao enviar mudanças **não substitua `docs/data` e `docs/p`**.

**O robô apaga matérias?** Só na rodada diária completa, e só se elas tiverem sido apagadas no Blogger. Há uma trava: se o Blogger devolver menos de 80% das matérias que já temos, o robô aborta sem mudar nada.

**A página inicial mostra uma matéria velha antes da nova?** Não. A tela mostra só o esqueleto de carregamento até chegar a lista mais nova (espera o Blogger por até 3,5 s; se ele não responder, usa a última cópia do robô).

---

## Parte F — Anúncios do Google (AdSense)
1. Crie a conta em adsense.google.com e cadastre o site (o domínio final, depois da virada). O Google pede para confirmar a propriedade e analisa o site; isso pode levar de dias a semanas.
2. Crie os blocos de anúncio (tipo "Display", formato responsivo) e anote o **ID do editor** (`ca-pub-...`) e o **ID de cada bloco** (número de 10 dígitos).
3. Abra `docs/config.json`, procure `"ads"`, mude `"enabled"` para `true`, preencha `"client"` com seu `ca-pub-...` e cole cada ID de bloco no espaço correspondente. Os nomes dos espaços estão no README ("Anúncios"). Espaço sem ID simplesmente não aparece.
4. Abra `docs/ads.txt` e troque `pub-0000000000000000` pelo seu ID de editor (sem o `ca-`), tirando o `#` do começo da última linha. O arquivo precisa estar acessível em `seudominio.com.br/ads.txt`.
5. No painel do AdSense, desligue **"Anúncios automáticos"** para este site, senão o Google pode colocar anúncios em outros lugares (inclusive fixos na tela).
6. Para ver as posições sem ter conta, acrescente `?ads=preview` em qualquer endereço do site.
7. Peça-me para ajustar a Política de Privacidade quando ativar: o Google exige informar que ele usa cookies para anúncios (já incluí um parágrafo padrão).

---

## Parte G — Foto da matéria no WhatsApp
**Como funciona:** o WhatsApp não executa o site; ele lê só o começo do HTML da página que você colou. Por isso cada matéria tem uma página própria `.../p/AAAA-MM-titulo` com a foto da matéria nas etiquetas de prévia (foto no tamanho 1200×630, do próprio Blogger). Conferi as 600 matérias do repositório: todas têm a foto certa.

**Por que às vezes aparece a logo:**
1. **O link não é de uma página `p/`.** O link da página inicial (ou de listas) mostra a logo, que é o esperado. Cole sempre o endereço da própria matéria (o que aparece na barra do navegador depois de abrir a matéria, que começa com `/p/`).
2. **A matéria é nova demais.** Matéria publicada agora aparece no site na hora (pelo Blogger ao vivo), mas a página dela com a foto só nasce na próxima rodada do robô (até ~10 min). Nesse intervalo o endereço é `/post?p=...`, sem prévia. Com o robô de 1 minuto (Parte I) esse intervalo cai para cerca de 1 a 2 minutos. Espere o robô rodar e use o link `/p/...`.
3. **Cache do WhatsApp.** O WhatsApp guarda a prévia de cada link por dias. Para testar um link de novo, acrescente algo no final, por exemplo `?v=2`.
4. **Foto pesada.** Se uma foto passar de uns 300 KB o WhatsApp pode ignorá-la. Se acontecer com alguma matéria específica, me mande o link.

**Para testar:** cole o link da matéria no WhatsApp (de preferência numa conversa com você mesmo) e/ou no Sharing Debugger do Facebook (developers.facebook.com/tools/debug).

**Quer matéria nova com prévia em 1–2 minutos?** O GitHub não deixa agendar menos de 5 min, mas dá para "cutucar" o robô de fora: um serviço gratuito como o cron-job.org chama a API do GitHub a cada minuto para disparar o workflow. Precisa de um token do GitHub (só com permissão de Actions). Posso preparar o passo a passo se quiser.

---

## Parte H — Quando o site antigo sair do ar (confira antes!)
O site novo lê o **Blogger pelo número do blog** (`2142557176456918842`), não pelo domínio. Então trocar o domínio não derruba as notícias, **desde que o blog continue existindo no Blogger**:
- **Não apague o blog nem as matérias.** As fotos ficam hospedadas no Google junto com o blog; se o blog for apagado, as fotos somem.
- **Mantenha o blog público** (Blogger → Configurações → Permissões → "Blog público"). Se ficar privado, o robô para de enxergar as matérias.
- Ao apontar o domínio `ipaporanganoticias.com.br` para o GitHub, o endereço antigo do Blogger (`ipaporanganoticias.blogspot.com`) continua funcionando como "bastidor" e o Gonçalinho segue publicando normalmente.
- Os links antigos (`/2026/11/titulo.html`) continuam funcionando: o site novo os redireciona para a matéria.
- Depois da virada, faça o teste da Parte B de novo.

---

## Parte I — Robô de 1 em 1 minuto (matéria nova com foto no WhatsApp em ~1 a 2 min)
O GitHub não agenda menos de 5 minutos, mas um serviço de fora pode **chamar o robô a cada minuto**. Vamos usar o cron-job.org (gratuito). O robô de 10 em 10 minutos continua ligado como reserva. Como o repositório é público, as Actions não têm custo.

**Passo 1. Criar uma chave (token) do GitHub, só para isso**
1. No GitHub, clique na sua foto (canto superior direito) → **Settings** → (menu da esquerda, no fim) **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Nome: `robo-ipaporanga`. Expiration: **1 year** (anote a data para renovar).
3. **Repository access:** *Only select repositories* → escolha `ipaporanganoticias`.
4. **Permissions → Repository permissions → Actions: Read and write.** (nenhuma outra)
5. **Generate token** e **copie o código** (começa com `github_pat_...`). Ele só aparece uma vez. Não mostre a ninguém.

**Passo 2. Criar o agendamento**
1. Crie conta grátis em **cron-job.org** e clique em **Create cronjob**.
2. **Title:** `Atualizar Ipaporanga`.
3. **URL:** `https://api.github.com/repos/ericksmatias/ipaporanganoticias/actions/workflows/update.yml/dispatches`
4. **Execution schedule:** *Every 1 minute*.
5. Abra **Advanced**: **Request method: POST**; **Request body:** `{"ref":"main"}`; em **Headers** adicione (um por linha):
   - `Accept` = `application/vnd.github+json`
   - `Authorization` = `Bearer COLE_O_TOKEN_AQUI`
   - `X-GitHub-Api-Version` = `2022-11-28`
   - `Content-Type` = `application/json`
   - `User-Agent` = `cron-job.org`
6. Salve e clique em **Test run**: a resposta certa é **204** (sem conteúdo). Depois abra a aba **Actions** do repositório e veja o robô disparando.
   - 401/403: token errado ou sem permissão de Actions. 404: confira o endereço e se o nome do arquivo é `update.yml`. 422: confira o `{"ref":"main"}`.

**Se o robô rodar e não houver novidade**, ele não faz commit (não suja o histórico). Se quiser parar, é só pausar o job no cron-job.org.

---

## Parte J — Revisor de texto (para o Gonçalinho)
Endereço: **seusite/revisor** (não aparece no menu nem no Google). Serve para revisar a matéria **antes** de publicar no Blogger.
1. Cole o texto na caixa. O corretor do próprio navegador sublinha em vermelho as palavras erradas.
2. **Formatar texto:** tira espaços sobrando, arruma vírgulas e pontos colados, coloca maiúscula no início das frases e dos parágrafos e troca travessões por vírgula.
3. **Revisar ortografia:** envia o texto ao LanguageTool (serviço gratuito, em português do Brasil) e mostra as sugestões ao lado; clique na correção para aplicar ou em **Ignorar**. Nomes próprios podem aparecer como erro: confira antes de aceitar.
4. **Copiar texto** e colar no Blogger.
**Atenção:** o texto é enviado a um serviço externo para a revisão (não coloque nada sigiloso). Se o serviço estiver fora do ar, a tela avisa e o corretor do navegador continua funcionando.
**Matérias já publicadas:** o site também arruma sozinho espaços e pontuação na hora de exibir e troca travessões por vírgula, mas **não corrige palavras erradas** (para nunca alterar nomes de pessoas ou lugares). Correção de palavras é só pelo Revisor, antes de publicar.
