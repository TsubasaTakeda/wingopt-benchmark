// サイトで使う KaTeX と Mermaid を、node_modules から docs/assets/vendor/ に写す(just vendor)。
// 外部の CDN から読み込まないため。写した先は生成物なので git では管理しない(.gitignore)。
import { cpSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const vendor = join(root, "docs", "assets", "vendor");

const copies = [
  ["node_modules/katex/dist/katex.min.js", "katex/katex.min.js"],
  ["node_modules/katex/dist/katex.min.css", "katex/katex.min.css"],
  ["node_modules/katex/dist/fonts", "katex/fonts"],
  ["node_modules/katex/dist/contrib/auto-render.min.js", "katex/contrib/auto-render.min.js"],
  ["node_modules/mermaid/dist/mermaid.min.js", "mermaid/mermaid.min.js"],
];

for (const [from, to] of copies) {
  const target = join(vendor, to);
  mkdirSync(dirname(target), { recursive: true });
  cpSync(join(root, from), target, { recursive: true });
}
console.log(`写した先:${vendor}`);
