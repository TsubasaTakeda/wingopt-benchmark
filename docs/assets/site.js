// 数式(KaTeX)を描く。arithmatex(generic)が $…$ と $$…$$ を \(…\) と \[…\] の要素に変えたものを対象にする。
// Mermaid は MkDocs Material が mermaid.min.js(手元に置いたもの)を見つけて描く。
document$.subscribe(() => {
  for (const el of document.querySelectorAll(".arithmatex")) {
    renderMathInElement(el, {
      delimiters: [
        { left: "\\(", right: "\\)", display: false },
        { left: "\\[", right: "\\]", display: true },
      ],
      throwOnError: false,
    });
  }
});
