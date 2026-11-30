/* Revisor de texto para a redação: formata o rascunho e confere a ortografia (LanguageTool, português do Brasil). */
window.IPA_REVISOR = function (root, ui) {
  "use strict";
  var esc = ui.esc, T = ui.text, matches = [];
  var API = "https://api.languagetool.org/v2/check";
  root.innerHTML =
    '<div><textarea id="revText" spellcheck="true" lang="pt-BR" placeholder="Cole ou escreva a matéria aqui…" aria-label="Texto da matéria"></textarea>' +
    '<div class="rev-bar"><button class="btn btn-red" id="revCheck" type="button">Revisar ortografia</button>' +
    '<button class="btn btn-line" id="revFmt" type="button">Formatar texto</button>' +
    '<button class="btn btn-line" id="revCopy" type="button">Copiar texto</button></div>' +
    '<p class="rev-note">Formatar: tira espaços sobrando, ajusta vírgulas e pontos, coloca maiúscula no começo das frases e troca travessões. ' +
    'Revisar: o texto é enviado ao serviço LanguageTool para sugerir correções (nomes próprios podem aparecer como erro, confira antes de aceitar).</p></div>' +
    '<aside class="rev-side" aria-live="polite"><h2>Sugestões</h2><div id="revOut"><p class="meta">Clique em "Revisar ortografia" para ver as sugestões aqui.</p></div></aside>';
  var ta = root.querySelector("#revText"), out = root.querySelector("#revOut");

  function render() {
    if (!matches.length) { out.innerHTML = '<p class="rev-ok">Nenhum problema encontrado.</p>'; return; }
    out.innerHTML = matches.map(function (m, i) {
      var ctx = ta.value.slice(Math.max(0, m.offset - 28), m.offset), word = ta.value.substr(m.offset, m.length), after = ta.value.substr(m.offset + m.length, 28);
      return '<div class="rev-item"><p>…' + esc(ctx) + "<mark>" + esc(word) + "</mark>" + esc(after) + "…</p><p class=\"meta\">" + esc(m.message) + "</p>" +
        '<div class="rev-sug">' + (m.replacements || []).slice(0, 5).map(function (r) { return '<button type="button" data-i="' + i + '" data-v="' + esc(r.value) + '">' + esc(r.value) + "</button>"; }).join("") +
        '<button type="button" data-i="' + i + '" data-skip="1">Ignorar</button></div></div>';
    }).join("");
  }
  out.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    var i = +b.getAttribute("data-i"), m = matches[i]; if (!m) return;
    if (!b.hasAttribute("data-skip")) {
      var v = b.getAttribute("data-v"), t = ta.value;
      ta.value = t.slice(0, m.offset) + v + t.slice(m.offset + m.length);
      var d = v.length - m.length;
      matches.forEach(function (o) { if (o.offset > m.offset) o.offset += d; });
    }
    matches.splice(i, 1); render();
  });

  function chunks(t) { // o serviço aceita ~20 mil caracteres por pedido: separa por parágrafos
    var parts = [], cur = "", start = 0, pos = 0;
    t.split(/(\n\n)/).forEach(function (seg) {
      if (cur.length + seg.length > 15000 && cur) { parts.push([start, cur]); start = pos; cur = ""; }
      cur += seg; pos += seg.length;
    });
    if (cur) parts.push([start, cur]);
    return parts;
  }
  root.querySelector("#revCheck").addEventListener("click", function () {
    var text = ta.value; if (!text.trim()) { ui.status("Cole um texto primeiro."); return; }
    out.innerHTML = '<p class="meta">Revisando…</p>'; matches = [];
    Promise.all(chunks(text).map(function (c) {
      return fetch(API, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: "language=pt-BR&text=" + encodeURIComponent(c[1]) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (d) { return (d.matches || []).map(function (m) { m.offset += c[0]; return m; }); });
    })).then(function (lists) {
      matches = [].concat.apply([], lists).filter(function (m) { return !/^\s*$/.test(text.substr(m.offset, m.length)) || m.replacements.length; });
      render();
    }).catch(function () {
      out.innerHTML = '<p class="meta">Não consegui falar com o revisor agora. Tente de novo em instantes. O corretor do próprio navegador continua sublinhando as palavras erradas no texto.</p>';
    });
  });
  root.querySelector("#revFmt").addEventListener("click", function () {
    if (!ta.value.trim()) return;
    ta.value = T.draft(ta.value); matches = []; out.innerHTML = '<p class="rev-ok">Texto formatado.</p>';
  });
  root.querySelector("#revCopy").addEventListener("click", function () {
    var v = ta.value; if (!v) return;
    (navigator.clipboard ? navigator.clipboard.writeText(v) : Promise.reject()).then(function () { ui.status("Texto copiado"); }, function () { ta.select(); document.execCommand("copy"); ui.status("Texto copiado"); });
  });
};
