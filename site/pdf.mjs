import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

import { renderTaggedPdf } from "./tagged-pdf.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const work = fs.mkdtempSync(path.join(os.tmpdir(), "spreadsheet-paper-"));
const docs = path.join(root, "docs");
const pageURL = "https://hraness.github.io/spreadsheet-limits/paper.html";

try {
  const page = fs.readFileSync(path.join(docs, "paper.html"), "utf8");
  let [, article] = page.match(/<article class="article">([\s\S]*?)<\/article>/);
  article = article.replace(/href="([^"]+)"/g, (_, href) =>
    'href="' + (/^[a-z]+:/i.test(href) ? href : new URL(href, pageURL).href) + '"');
  // Remove the scrolling wrappers used by the online tables and reuse all content.
  article = article.replace(/<div class="table-scroll"[^>]*>/g, "").replaceAll("</table></div>", "</table>");
  const [, title, subtitle, byline, version, body] = article.match(
    /^\s*<h1>(.*?)<\/h1>\s*<p><em>(.*?)<\/em><\/p>\s*<p>(.*?)<\/p>\s*<p>(.*?)<\/p>([\s\S]*)$/,
  );
  const inputs = ["docs/paper.html", "site/paper.lua", "site/paper.tex", "site/pdf.mjs", "scripts/figures.py", "docs/fonts/STIXTwoText.ttf",
    "analysis/pileup.tsv", "analysis/estimates.tsv", "analysis/periods.tsv", "analysis/citation-trace/ovarian/annotation-results.json"];
  const figures = fs.readdirSync(path.join(docs, "figures")).filter(f => f.endsWith(".svg")).sort();
  inputs.push(...figures.map(filename => "docs/figures/" + filename));
  execFileSync("python3", [path.join(root, "scripts/figures.py"), "--pdf-dir", path.join(work, "figures")], {stdio: "inherit"});
  const tex = execFileSync("pandoc", ["-f", "html", "-t", "latex", "--wrap=none", "--shift-heading-level-by=-1",
    "--lua-filter", path.join(root, "site/paper.lua"), "--template", path.join(root, "site/paper.tex"),
    "-M", "title=" + title, "-M", "subtitle=" + subtitle, "-M", "date=" + version],
  {input: "<p>" + byline + "</p>" + body.replaceAll('.svg" alt=', '.pdf" alt='), encoding: "utf8"});
  fs.writeFileSync(path.join(work, "paper.tex"), tex);
  execFileSync("tectonic", ["--keep-logs", "paper.tex"], {cwd: work, stdio: "inherit"});
  await renderTaggedPdf(path.join(work, "tagged.pdf"));
  if (process.argv[2]) {
    const sourceDir = path.resolve(process.argv[2]);
    fs.mkdirSync(sourceDir, {recursive: true});
    fs.copyFileSync(path.join(work, "paper.tex"), path.join(sourceDir, "paper.tex"));
    fs.cpSync(path.join(work, "figures"), path.join(sourceDir, "figures"), {recursive: true});
  }
  fs.copyFileSync(path.join(work, "paper.pdf"), path.join(docs, "paper-typeset.pdf"));
  fs.copyFileSync(path.join(work, "tagged.pdf"), path.join(docs, "paper.pdf"));
  inputs.push("site/tagged-pdf.mjs", "site/style.css", "docs/style.css", "docs/fonts/DMSans.ttf", "docs/paper.pdf", "docs/paper-typeset.pdf");
  const checksums = inputs.map(p => p + "\t" + crypto.createHash("sha256").update(fs.readFileSync(path.join(root, p))).digest("hex"));
  fs.writeFileSync(path.join(root, "paper/pdf-checksums.tsv"), "path\tsha256\n" + checksums.join("\n") + "\n");
} finally {
  fs.rmSync(work, {recursive: true, force: true});
}
