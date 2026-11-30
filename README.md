# Ipaporanga Notícias — novo front-end

Site estático que lê as matérias do blog **ipaporanganoticias.com.br** (Blogger) e as exibe com um visual próprio (vidro, hero de noticiário, tipografia condensada).
O blog original continua funcionando normalmente; este site só **lê** os dados dele.

## Colocar no ar (GitHub Pages, deploy pela branch)

Repositório: `ericksmatias/ipaporanganoticias` → site em **https://ericksmatias.github.io/ipaporanganoticias/**

A pasta `docs/` é o site em si. Em **Settings → Pages**: *Source = Deploy from a branch*, branch `main`, pasta `/docs`.

Para substituir o repositório inteiro por esta versão (apaga o histórico anterior), dentro da pasta descompactada:

```bash
git init -b main
git add -A
git commit -m "Novo front-end Ipaporanga"
git remote add origin https://github.com/ericksmatias/ipaporanganoticias.git
git push --force -u origin main
```

Depois, em **Actions → "Atualizar notícias do Blogger" → Run workflow** para testar a atualização automática.
Como o workflow grava commits no repositório, rode `git pull --rebase` antes de qualquer push seu.

## De onde vêm as notícias

Direto do **Blogger** (não do site ipaporanganoticias.com.br), pelo feed do blog `2142557176456918842`:
`https://www.blogger.com/feeds/2142557176456918842/posts/default` (configurado em `docs/config.json` → `feedBase`).

| Camada | O que faz |
|---|---|
| `.github/workflows/update.yml` | **A cada 10 min** (modo incremental): baixa as 100 matérias mais novas e junta com as já salvas. **1x por dia, às 03h23 de Brasília** (e na primeira vez): modo completo, baixa TODAS as matérias do blog, sem limite, e também propaga edições e exclusões. Em ambos grava os arquivos abaixo e faz o commit; o GitHub Pages publica sozinho. |
| `docs/data/store/AAAA-MM.json` | Matérias completas, um arquivo por mês (fonte de dados do robô). |
| `docs/data/idx/AAAA-MM.json` | Resumos (título, data, foto, rótulos) por mês: usados em listas, editorias e busca. |
| `docs/data/latest.json` · `manifest.json` | As 120 mais novas (página inicial) e a lista de meses/total. |
| `docs/p/<id>.html` | Uma página por matéria, com o texto embutido: abre na hora, tem título/foto para WhatsApp/Google e não precisa de nenhum outro download. |
| Feed ao vivo (no navegador) | Ao abrir a página inicial ou uma lista, o navegador pede ao Blogger as 40 matérias mais novas (JSONP) e espera até 3,5 s por elas antes de desenhar a tela (enquanto isso aparece só o esqueleto, nunca uma versão antiga). Se o Blogger não responder, usa o que o robô salvou. |

Não há limite de quantidade de matérias: as listas carregam um mês de cada vez, do mais novo para o mais antigo, conforme a pessoa rola a página (rolagem infinita). A busca carrega todos os meses (apenas os resumos) antes de pesquisar.

`tools/migrate_legacy.py` converte o antigo `posts.json` (limite de 600) para este formato. `tools/build_from_zip.py <pasta do wget>` regenera os dados a partir de uma cópia local do blog.

## Páginas

- `index.html` — home (destaque, últimas, seções por categoria)
- `post?p=2026/11/slug` e `p/2026-11-slug.html` — matéria (a segunda é a versão para compartilhar)
- `categoria.html?c=policia` · `?l=Rótulo` · `?q=busca` — listagens e busca
- `pagina.html?p=sobre-o-autor` — página "Sobre" desenhada à mão (Gonçalinho Rodrigues); as demais páginas vêm do Blogger
- `404.html`

## Ajustes rápidos (`docs/config.json`)

- `categories`: os rótulos do Blogger são bagunçados (`Policia`, `Policia.`, `POLÍCIA.`, `Policial`…). Cada categoria agrupa as variações em `match` (minúsculas, sem acento e sem ponto).
- `whatsapp`, `social`: links do cabeçalho/rodapé.
- `ads`: anúncios do Google AdSense (veja "Anúncios" abaixo).
- `liveFeed: false` desliga a consulta ao vivo.

## Visual, cor e fontes

Todo o CSS é próprio (`docs/assets/css/ipa.css`) e não usa código de terceiros. Cores principais em `:root` (`--red`, `--crimson`, `--ink`).
Fontes livres (licença OFL), hospedadas em `docs/assets/fonts`: **Inter**, **Barlow Condensed** e **Newsreader**.
Logo em `docs/assets/img` (`logo.png` para fundo claro, `logo-light.png` para fundo escuro). O fundo animado do hero está em `assets/js/fx.js` (canvas leve, pausa fora da tela e respeita "reduzir movimento").
O crédito "Desenvolvido por Erick Matias" fica no rodapé (`renderChrome` em `assets/js/app.js`).

## Anúncios (Google AdSense)

Os espaços já existem no código e ficam **desligados** (sem nenhuma reserva de espaço) até você ativar em `docs/config.json`:

```json
"ads": { "enabled": true, "client": "ca-pub-SEU_ID", "slots": { "home_leader": "1234567890", ... } }
```

Cada item de `slots` é o ID numérico de um bloco de anúncios criado no painel do AdSense; slot vazio = aquele espaço não aparece.

| slot | onde fica |
|---|---|
| `home_leader` | faixa logo abaixo do topo da página inicial |
| `home_infeed`, `home_bottom` | entre as seções da página inicial |
| `list_top` | topo das listas/editorias |
| `feed` | no meio das listas (a cada 12 matérias, no máximo 6 por página) |
| `post_incontent` | dentro da matéria, depois do 3º parágrafo (matérias com 4+ parágrafos) |
| `post_end` | fim da matéria |
| `post_side` | coluna lateral fixa, **só em telas largas (PC)**; no celular some |

Nenhum anúncio é "fixo na tela" nem cobre texto ou botões. Abra qualquer página com `?ads=preview` para ver os quadros tracejados nas posições, sem precisar de conta no AdSense. Blocos sem anúncio disponível são escondidos automaticamente.
O arquivo `docs/ads.txt` já está no lugar, só falta trocar o ID de editor.

## Revisor de texto

`/revisor` (`docs/revisor.html`, `assets/js/revisor.js`): formata o rascunho e confere a ortografia via LanguageTool; fora do menu e com `noindex`. Regras de texto compartilhadas em `assets/js/text.js` (também usadas ao exibir as matérias).

## Limites conhecidos

- **Feed do Blogger:** usa JSONP, que não depende de CORS. Foi testado com um Blogger simulado (4.000 matérias); confirme no site real (F12 → Network → chamada para `blogger.com/feeds/...`).
- **Comentários** do site original não existem aqui.
- **Prévia de links:** só as páginas `p/*.html` têm título/imagem para WhatsApp e Facebook. Compartilhe sempre esse endereço.
- Imagens vêm direto do `blogger.googleusercontent.com`; se o autor apagar uma foto no Blogger, ela some aqui também.
- **Tamanho:** cada matéria ocupa o dobro no repositório (arquivo do robô + página própria). O GitHub Pages aceita sites de até 1 GB; milhares de matérias cabem com folga.

## Páginas institucionais

Política de Privacidade e Termos de Uso ficam formatados em `docs/assets/js/legal.js` (o robô não mexe nesse arquivo). Para mudar o texto, edite esse arquivo.
