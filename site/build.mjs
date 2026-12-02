import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { marked } from "marked";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "docs");
const repo = "https://github.com/hraness/spreadsheet-limits";
const site = "https://hraness.github.io/spreadsheet-limits/";
const title = "When published data stop at a spreadsheet limit";
const check = process.argv.includes("--check");
const read = (p) => fs.readFileSync(path.join(root, p), "utf8");
const html = (s) =>
  String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
function emit(name, body) {
  const target = path.join(out, name);
  if (check) {
    if (
      !fs.existsSync(target) ||
      !fs.readFileSync(target).equals(Buffer.from(body))
    )
      throw Error("Static output differs: " + name);
  } else {
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, body);
  }
}
const cases = JSON.parse(
  execFileSync("python3", [path.join(root, "site/data.py")], {
    maxBuffer: 10 * 1024 * 1024,
  }),
);
const summary = JSON.parse(read("analysis/summary.json"));
const nav = [
  ["index.html", "Overview"],
  ["paper.html", "Paper"],
  ["cases.html", "Case inventory"],
  ["methods.html", "Methods"],
];
function frame(filename, name, content, script = "") {
  const scholarship =
    filename === "paper.html"
      ? `<meta name="citation_title" content="${title}"><meta name="citation_author" content="Hraness"><meta name="citation_publication_date" content="2026/12/02"><meta name="citation_language" content="en"><meta name="citation_technical_report_number" content="Working paper v0.1.0"><meta name="citation_technical_report_institution" content="Hraness"><meta name="citation_pdf_url" content="${site}paper.pdf">`
      : "";
  const links = nav
    .map(
      ([href, text]) =>
        `<a href="${href}"${href === filename ? ' aria-current="page"' : ""}>${text}</a>`,
    )
    .join("");
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${html(name)} · Hraness Research</title><meta name="description" content="A reproducible audit of public research tables at spreadsheet limits, with article-level evidence and analysis replays.">
${scholarship}<link rel="canonical" href="${site}${filename === "index.html" ? "" : filename}"><link rel="stylesheet" href="style.css"></head>
<body><a class="skip" href="#content">Skip to content</a><header><div class="wrap"><a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true"></span>Hraness Research</a><nav aria-label="Main">${links}<a href="${repo}">GitHub</a></nav></div></header>
<main id="content">${content}</main><footer><div class="wrap"><span>Hraness · Working paper v0.1.0 · 2 December 2026</span><a href="${repo}/releases/tag/v0.1.0">Versioned release and citation</a></div></footer>${script}</body></html>\n`;
}
function mapped(href, source) {
  if (/^(?:[a-z]+:|#|\/)/i.test(href)) return href;
  const [file, anchor] = href.split("#");
  const p = path.posix.normalize(
    path.posix.join(path.posix.dirname(source), file),
  );
  const local = {
    "README.md": "methods.html",
    "paper/manuscript.md": "paper.html",
    "data/inventory.tsv": "data/inventory.tsv",
    "review/models/release-models.md": "models.html",
    "analysis/exhibits/README.md": "exhibits.html",
    "analysis/figure-traces/README.md": "figure-traces.html",
    "analysis/reader-errors/README.md": "reader-errors.html",
    "review/editorial-changes.md": "editorial.html",
    "analysis/top-cases/top-case-notes.md": "cited-cases.html",
    "review/protocol.md": "methods.html",
  };
  const result =
    local[p] ||
    (p.startsWith("paper/figures/")
      ? p.slice(6)
      : repo +
        "/blob/v0.1.0/" +
        p.split("/").map(encodeURIComponent).join("/"));
  return result + (anchor ? "#" + anchor : "");
}
function article(filename, source, name, toolbar = "") {
  const headings = [];
  let body = marked.parse(read(source));
  body = body.replace(
    /(href|src)="([^"]+)"/g,
    (_, attr, url) =>
      attr + '="' + html(mapped(url.replaceAll("&amp;", "&"), source)) + '"',
  );
  body = body
    .replace(/<h2>(.*?)<\/h2>/g, (_, label) => {
      const text = label.replace(/<[^>]+>/g, "");
      const id = text
        .toLowerCase()
        .normalize("NFKD")
        .replace(/[^a-z0-9 ]/g, "")
        .trim()
        .replace(/ +/g, "-");
      headings.push([id, text]);
      return `<h2 id="${id}">${label}</h2>`;
    })
    .replaceAll(
      "<table>",
      '<div class="table-scroll" role="region" aria-label="Scrollable data table" tabindex="0"><table>',
    )
    .replaceAll("</table>", "</table></div>");
  const toc = headings
    .map(([id, text]) => `<a href="#${id}">${html(text)}</a>`)
    .join("");
  emit(
    filename,
    frame(
      filename,
      name,
      toolbar +
        `<div class="article-shell"><aside class="toc" aria-label="On this page"><b>On this page</b>${toc}</aside><article class="article">${body}</article></div>`,
    ),
  );
}
function card(a) {
  const files = a.files
    .map(
      (f) =>
        `<li><a href="${html(f.url)}">${html(f.file)}</a> · PMC v${html(f.version)}${f.sha256 ? `<br><small>SHA-256 <code>${f.sha256}</code></small>` : ""}</li>`,
    )
    .join("");
  const judgments = a.judgments
    .map(
      (j) =>
        `<li><b>${html(j.reader === "first" ? "First reader" : "Second reader")} · ${html(j.check)} · ${html(j.classification)}</b><br>${html(j.evidence)}${j.file ? " <small>(" + html(j.file) + (j.sheet ? " / " + html(j.sheet) : "") + ")</small>" : ""}</li>`,
    )
    .join("");
  const readings = [
    "First reader: " + a.first_reader,
    "Second reader: " +
      (a.second_reader === "unread" ? "not reviewed" : a.second_reader),
  ];
  if (a.independent_16k)
    readings.push("Additional 16,384-row reader: " + a.independent_16k);
  const agreement =
    a.same_limit_both === "True"
      ? " Both original readers identified probable loss at the same limit."
      : "";
  const labels = {
    core: "Core data",
    result: "Specific result",
    resource: "Reference resource",
    ancillary: "Ancillary material",
  };
  const any = [a.first_reader, a.second_reader, a.independent_16k].includes(
    "probable silent loss",
  );
  const fileList = a.sheets.map((s) => s.file + " " + s.sheet).join(" ");
  const search = [a.pmcid, a.doi, a.title, a.year, fileList]
    .join(" ")
    .toLowerCase();
  const state = a.analysis_stage
    ? `<h3>What reached the analysis?</h3><p><b>${html(a.analysis_stage)}.</b> ${html(a.stage_evidence || "The public evidence reviewed did not identify the input to a named calculation.")}</p>`
    : "";
  const replay = ["PMC9107348", "PMC11271586", "PMC12277360"].includes(a.pmcid)
    ? "figure-traces.html"
    : ["PMC6765407", "PMC7061455", "PMC4817710"].includes(a.pmcid)
      ? "cited-cases.html"
      : [
            "PMC13041278",
            "PMC5120355",
            "PMC12574892",
            "PMC6445088",
            "PMC12170858",
          ].includes(a.pmcid)
        ? "exhibits.html"
        : "";
  const trace =
    a.trace.file_anchors
      ?.split(" | ")
      .filter(Boolean)
      .slice(0, 1)
      .map(
        (id) =>
          ` · <a href="${a.pmc}#${encodeURIComponent(id)}">Article file locator</a>`,
      )
      .join("") || "";
  return `<details class="case" id="${a.pmcid}" data-first="${html(a.first_reader)}" data-status="${html(a.release_status)}" data-any="${Number(any)}" data-cited="${a.cited_by}" data-year="${a.year}" data-stage="${html(a.analysis_stage)}" data-search="${html(search)}">
<summary><span><span class="small">${a.pmcid} · ${a.year || "Year unavailable"} · ${a.cited_by} citations${labels[a.role] ? " · " + labels[a.role] : ""}</span><span class="ttl">${html(a.title)}</span></span></summary>
<div class="case-body"><p><b>Release assessment.</b> ${html(a.release_status)}.${a.release_status === "Boundary contradicted" ? ' Reading stored worksheet cells beyond the declared dimension contradicted the original boundary. <a href="reader-errors.html">Inspect the source check</a>.' : ""}</p><p><b>Original file assessments.</b> ${html(readings.join(". "))}.${agreement} Tested at ${html(a.limits)}.</p>
${a.role_reason ? `<p><b>Role in the paper.</b> ${html(a.role_reason)}</p>` : ""}${state}
<p class="sources"><a href="${a.pmc}">Original paper</a>${trace}${replay ? ` · <a href="${replay}">Evidence replay</a>` : ""} · <a href="${a.openalex}">OpenAlex record</a> · <a href="#${a.pmcid}">Case permalink</a></p>
<details class="sub"><summary>Reader evidence and alternatives</summary><ul>${judgments}${a.review.reason ? `<li><b>Additional 16,384-row reader · ${html(a.review.classification)}</b><br>${html(a.review.reason)} ${html(a.review.alternative)}</li>` : ""}</ul></details>
<details class="sub"><summary>Versioned source files (${a.files.length})</summary><ul>${files}</ul></details></div></details>`;
}
const paperButton = '<a class="button" href="paper.html">Read the paper</a>';
const hist = read("analysis/pileup.tsv")
  .trim()
  .split("\n")
  .slice(1)
  .map((line) => line.split("\t").map(Number))
  .filter(([x]) => x >= 65532 && x <= 65540);
const bars = hist
  .map(
    ([x, y]) =>
      `<span style="--h:${(y / 140) * 100}%" class="${x === 65536 ? "cap" : ""}">${y >= 5 ? `<b>${y}</b>` : ""}</span>`,
  )
  .join("");
emit(
  "index.html",
  frame(
    "index.html",
    title,
    `<section class="hero"><div><p class="meta">Working paper v0.1.0 · 2 December 2026</p><h1>When published data stop at a spreadsheet limit</h1><p class="lead">In a random sample of one million articles, ${summary.first} shared a table with evidence of missing records at a verified spreadsheet boundary. A heatmap, a set of statistical tests and a corrected supplement reveal three different ways the missing records matter.</p><div class="actions">${paperButton}<a href="cases.html">Explore the case inventory</a></div></div>
<figure class="finding"><figcaption>Where tables end</figcaption><p>Number of tables by last populated row</p><div class="bars" aria-hidden="true">${bars}</div><div class="axis" aria-hidden="true"><span>65,532</span><strong>65,536</strong><span>65,540</span></div><p>${summary.boundary_tables} tables end at the old Excel row limit. The 200 surrounding lengths average ${(summary.nearby_tables / 200).toFixed(2)} tables each. <a href="paper.html#results">See Figure 1</a></p></figure></section>
<section class="stats" aria-label="Study population"><div class="stat"><strong>51,669</strong><span>articles with measurable tables</span></div><div class="stat"><strong>244</strong><span>articles reviewed at a boundary</span></div><div class="stat"><strong>${summary.both}</strong><span>verified-boundary cases both readers flagged</span></div></section>
<section class="home-section"><h2>Did the shorter file reach the analysis?</h2><div><p>A study of childhood insulin resistance shared 1,048,575 results. Its authors adjusted for 7,284,429 tests. Their public code and the probabilities stored in the shorter file let us reproduce the paper’s count of 120 sites.</p><p><a href="exhibits.html">Read the calculation and the other case replays</a></p></div></section>
<section class="home-section"><h2>Follow the evidence</h2><div class="trail"><a href="cases.html#PMC9107348"><strong>A heatmap built from a shorter gene list</strong><span>All 500 plotted profiles match the short input. Using the larger matrix replaces 56 selections.</span></a><a href="cases.html#PMC6765407"><strong>Cell types absent from the reference workbook</strong><span>The published spatial analysis assigns observations to 25 cell types missing from the shared reference.</span></a><a href="exhibits.html"><strong>Two copies after a correction</strong><span>The journal and PMC distribute different versions of a skin-microbiome dataset.</span></a><a href="reader-errors.html"><strong>Three cases the audit overturned</strong><span>Four worksheets reported a limit of 65,536 rows while storing additional measurements beyond it.</span></a><a href="methods.html"><strong>Reproduce the draw and counts</strong><span>Download the exact article versions, file receipts, reader decisions and calculation scripts.</span></a></div></section>`,
  ),
);
const options = [
  ["supported", "Probable loss at a verified boundary"],
  ["contradicted", "Boundary contradicted on remeasurement"],
  ["probable silent loss", "Original first-reader positives"],
  ["any", "Flagged by any reader"],
  ["all", "All adjudicated articles"],
  ["undetermined", "First reader · undetermined"],
  ["continued elsewhere", "First reader · continued elsewhere"],
  ["deliberate fill", "First reader · deliberate fill"],
];
const opt = (v, l) => `<option value="${html(v)}">${html(l)}</option>`;
emit(
  "cases.html",
  frame(
    "cases.html",
    "Case inventory",
    `<div class="intro"><p class="meta">Evidence inventory · 2 December 2026</p><h1>Case inventory</h1><p class="lead">Inspect all ${summary.reviewed_articles} adjudicated articles. The default view shows the ${summary.first} endpoint-verified first-reader cases, prioritizing evidence of restricted analysis, the table’s role and its citations. Open an article to see the judgment and its source files.</p><p class="actions"><a href="data/inventory.tsv" download>Download all 244 records (TSV)</a> <a href="methods.html">How the ranking works</a></p></div>
<form id="filters" class="filters"><label class="search">Find an article<input type="search" name="query" placeholder="Title, DOI, PMC ID or filename"></label><label>Show<select name="scope">${options.map((x) => opt(...x)).join("")}</select></label><label>Analysis evidence<select name="stage">${[
      opt("", "All stages"),
      ...Object.keys(summary.stages)
        .sort()
        .map((x) => opt(x, x)),
    ].join(
      "",
    )}</select></label><label>Order<select name="order">${opt("priority", "Follow-up priority")}${opt("citations", "Most cited")}${opt("year", "Newest first")}</select></label><button type="button" data-reset>Reset</button></form>
<noscript><p>All 244 records are listed below. Use your browser’s Find command to search them.</p></noscript><p class="count" id="result-count" role="status" aria-live="polite"></p><div id="empty" class="empty" hidden><p>No articles match these filters.</p><button type="button" data-reset>Show verified-boundary cases</button></div><section id="case-list" aria-label="Article records">${cases.map(card).join("\n")}</section>`,
    '<script src="cases.js" defer></script>',
  ),
);
article(
  "paper.html",
  "paper/manuscript.md",
  title,
  '<div class="article-toolbar"><a href="paper.pdf">Download paper (PDF)</a><a href="data/inventory.tsv">Download evidence (TSV)</a></div>',
);
article("methods.html", "review/protocol.md", "Methods and reproduction");
article("models.html", "review/models/release-models.md", "Publication models");
article(
  "exhibits.html",
  "analysis/exhibits/README.md",
  "Which data reached the analysis?",
);
article(
  "figure-traces.html",
  "analysis/figure-traces/README.md",
  "Tracing three published figures",
);
article("editorial.html", "review/editorial-changes.md", "Editorial changes");
article(
  "cited-cases.html",
  "analysis/top-cases/top-case-notes.md",
  "The three most-cited first-reader cases",
);
for (const [from, to] of [
  ["site/style.css", "style.css"],
  ["site/cases.js", "cases.js"],
  ["data/inventory.tsv", "data/inventory.tsv"],
])
  emit(to, fs.readFileSync(path.join(root, from)));
for (const f of fs.readdirSync(path.join(root, "paper/figures")).sort())
  emit("figures/" + f, fs.readFileSync(path.join(root, "paper/figures", f)));
emit(".nojekyll", "");

article(
  "reader-errors.html",
  "analysis/reader-errors/README.md",
  "When a spreadsheet reader stops too soon",
);
