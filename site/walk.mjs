import assert from "node:assert/strict";
import path from "node:path";
import { chromium } from "playwright-core";
import { serve } from "./serve.mjs";

const { server, origin } = await serve();
let browser;
try {
  browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({
    viewport: { width: 1280, height: 900 },
  });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const capture = async (file) => {
    if (process.env.RA_WALK_DIR)
      await page.screenshot({ path: path.join(process.env.RA_WALK_DIR, file) });
  };
  await page.goto(origin, { waitUntil: "networkidle" });
  assert.ok(await page.getByText("51,669", { exact: true }).isVisible());
  await capture("01-overview.png");
  await page.getByRole("link", { name: "Explore the case inventory" }).click();
  await page.getByText("89 articles", { exact: true }).waitFor();
  assert.equal(await page.locator("#result-count").innerText(), "89 articles");
  await page.getByRole("searchbox").fill("PMC13041278");
  assert.equal(await page.locator("#result-count").innerText(), "1 article");
  await page.locator("#PMC13041278 > summary").click();
  assert.ok((await page.locator("#PMC13041278").innerText()).includes("120"));
  await capture("02-case.png");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("searchbox").fill("absent-artifact-hq13");
  assert.ok(
    await page.getByText("No articles match these filters.").isVisible(),
  );
  await page.locator("#empty").scrollIntoViewIfNeeded();
  await capture("03-recovery.png");
  await page
    .getByRole("button", { name: "Show verified-boundary cases" })
    .click();
  assert.equal(await page.locator("#result-count").innerText(), "89 articles");
  await page.locator("select[name=scope]").selectOption("all");
  assert.equal(await page.locator("#result-count").innerText(), "244 articles");
  await page.goto(origin + "/cases.html#PMC1386695");
  assert.ok(
    (await page.locator("#PMC1386695").innerText()).includes(
      "Additional 16,384-row reader: probable silent loss",
    ),
  );
  await page.goto(origin + "/cases.html#PMC4807923");
  assert.ok(
    (await page.locator("#PMC4807923").innerText()).includes(
      "Boundary contradicted",
    ),
  );
  const report = await page.request.get(origin + "/data/inventory.tsv");
  assert.equal((await report.text()).trim().split("\n").length, 245);
  await page.goto(origin + "/cases.html#PMC13041278");
  assert.equal(await page.locator("#PMC13041278").getAttribute("open"), "");
  await page.goto(origin + "/paper.html");
  assert.ok(
    await page
      .getByRole("heading", { name: "Abstract", exact: true })
      .isVisible(),
  );
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
    true,
  );
  for (const name of ["Typeset paper (PDF)", "Tagged PDF"]) {
    const href = await page.getByRole("link", {name, exact: true}).getAttribute("href");
    const pdf = await page.request.get(new URL(href, page.url()).href);
    assert.ok(pdf.ok() && (await pdf.body()).subarray(0, 5).toString() === "%PDF-");
  }
  const plain = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  const discovery = await plain.newPage();
  await discovery.goto(origin + "/most-cited.html");
  const studies = discovery.locator("tbody tr");
  assert.equal(await studies.count(), 89);
  await studies.first().getByRole("link").click();
  assert.ok(
    await discovery
      .getByRole("heading", {
        name: "High-definition spatial transcriptomics for in situ tissue profiling",
        exact: true,
      })
      .isVisible(),
  );
  assert.ok(await discovery.getByText(/57,584 of 103,602/).isVisible());
  assert.ok(
    await discovery
      .getByRole("link", { name: "10.1038/s41592-019-0548-y", exact: true })
      .isVisible(),
  );
  if (process.env.RA_WALK_DIR)
    await discovery.screenshot({
      path: path.join(process.env.RA_WALK_DIR, "04-search-arrival.png"),
    });
  await discovery
    .getByRole("link", { name: "Read the numerical replay" })
    .click();
  assert.ok(await discovery.getByRole("heading", { level: 1 }).isVisible());
  await discovery.goto(origin);
  await discovery.getByRole("link", { name: /Three corrections with a verified worksheet boundary/ }).click();
  const restored = discovery.getByText(/first 16,384 rows match cell for cell/);
  await restored.scrollIntoViewIfNeeded();
  assert.ok(await restored.isVisible());
  const correctionTable = discovery.locator(".table-scroll").first();
  assert.ok(await correctionTable.evaluate(el => el.scrollWidth <= el.clientWidth));
  await discovery.getByRole("link", { name: "Additional source hashes and measurements" }).waitFor();
  if (process.env.RA_WALK_DIR)
    await discovery.screenshot({ path: path.join(process.env.RA_WALK_DIR, "05-correction.png") });
  await page.goto(origin + "/cases.html");
  await page.locator("select[name=stage]").selectOption("Published inventory accounted for");
  assert.equal(await page.locator("#result-count").innerText(), "1 article");
  await page.locator("#PMC4619461 > summary").click();
  assert.ok((await page.locator("#PMC4619461").innerText()).includes("237"));
  await plain.close();
  assert.deepEqual(errors, []);
  console.log(
    "Desktop and mobile reader, record scope, deep links, empty-state recovery and downloads passed.",
  );
} finally {
  await browser?.close();
  server.close();
}
