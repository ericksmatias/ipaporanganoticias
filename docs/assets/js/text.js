/* Tratamento de texto (sem dependências).
 *  noDash(s)        troca travessões por vírgula/hífen (usado em títulos, resumos e textos do site)
 *  tidy(s)          arruma espaços e pontuação (seguro para exibir matérias publicadas)
 *  draft(s)         tidy + maiúscula no começo de frases e parágrafos (usado no Revisor de texto)
 * Nunca mexe em endereços de internet, e-mails, números nem em siglas com ponto. */
window.IPA_TEXT = (function () {
  var L = "a-zà-öø-ÿ", U = "A-ZÀ-ÖØ-Þ";
  var ABBR = /(?:^|\s)(?:sr|sra|srta|dr|dra|prof|profa|av|art|arts|nº|n°|tel|cel|ex|exa|etc|obs|cap|cel|ten|sgt|cb|maj|gen|dep|vereador|ver|pe|pr|pág|pag|vs|fl)\.?$/i;

  function noDash(s) {
    if (!s) return s;
    s = String(s);
    s = s.replace(/^\s*[—–]\s*/, "");                  // travessão de abertura (fala)
    s = s.replace(/\s+[—–]\s+/g, ", ");                  // " — " ou " – "
    s = s.replace(/\s+-\s+/g, ", ");                     // " - " usado como travessão
    s = s.replace(/[—–]/g, "-");                         // sobrou colado: Tamboril–Crateús
    return s.replace(/,\s*,/g, ",").replace(/,\s*([.!?;:])/g, "$1").replace(/\s{2,}/g, " ");
  }

  /* aplica fn só em trechos que não parecem endereço/e-mail/número */
  function safe(s, fn) {
    return s.split(/(\S*(?:https?:\/\/|www\.|@)\S*)/i).map(function (part, i) { return i % 2 ? part : fn(part); }).join("");
  }

  function tidy(s) {
    if (!s) return s;
    s = String(s).replace(/\u00a0/g, " ");
    return safe(s, function (t) {
      t = t.replace(/[ \t]{2,}/g, " ");
      t = t.replace(/\s+([,;:!?])/g, "$1");                               // espaço antes da pontuação
      t = t.replace(/\s+\.(?!\.)/g, ".");
      t = t.replace(new RegExp("([" + L + U + "]{2})([,;])(?=[" + L + U + "])", "g"), "$1$2 ");   // vírgula colada
      t = t.replace(new RegExp("([" + L + "]{2})([.!?])(?=[" + U + "][" + L + "])", "g"), "$1$2 "); // ponto colado
      t = t.replace(/([!?]){3,}/g, "$1$1$1").replace(/(?<!\.)\.{2}(?!\.)/g, ".");
      t = t.replace(/,{2,}/g, ",");
      return t;
    });
  }

  /* para o Revisor: formata o rascunho inteiro */
  function draft(s) {
    s = String(s).replace(/\r\n?/g, "\n").replace(/\u00a0/g, " ");
    var paras = s.split(/\n{2,}/).map(function (p) {
      p = p.split("\n").map(function (l) { return l.trim(); }).filter(Boolean).join(" ");
      p = noDash(tidy(p)).trim();
      p = p.replace(new RegExp("^([^" + L + U + "0-9]*)([" + L + "])"), function (m, a, b) { return a + b.toUpperCase(); });
      p = safe(p, function (t) {
        return t.replace(new RegExp("([.!?])\\s+([" + L + "])", "g"), function (m, a, b, off, all) {
          var before = all.slice(0, off + 1);
          if (a === "." && ABBR.test(before.slice(-14))) return m;                    // Sr. silva, Dr. costa
          if (a === "." && /(?:^|\s)[A-Za-zÀ-ÿ]\.$/.test(before.slice(-4))) return m;  // iniciais: J. silva
          return a + " " + b.toUpperCase();
        });
      });
      return p;
    }).filter(Boolean);
    return paras.join("\n\n");
  }
  return { noDash: noDash, tidy: tidy, draft: draft };
})();
