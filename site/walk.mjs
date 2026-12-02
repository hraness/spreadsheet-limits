import assert from "node:assert/strict";
import path from "node:path";
import {chromium} from "playwright-core";
import {serve} from "./serve.mjs";

const {server,origin}=await serve();
let browser;
try{
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  const errors=[];
  page.on("pageerror",error=>errors.push(error.message));
  const capture=async file=>{
    if(process.env.RA_WALK_DIR) await page.screenshot({path:path.join(process.env.RA_WALK_DIR,file)});
  };
  await page.goto(origin,{waitUntil:"networkidle"});
  assert.ok(await page.getByText("51,669",{exact:true}).isVisible());
  await capture("01-overview.png");
  await page.getByRole("link",{name:"Explore the case inventory"}).click();
  assert.equal(await page.locator("#result-count").innerText(),"92 articles");
  await page.getByRole("searchbox").fill("PMC13041278");
  assert.equal(await page.locator("#result-count").innerText(),"1 article");
  await page.locator("#PMC13041278 > summary").click();
  assert.ok((await page.locator("#PMC13041278").innerText()).includes("120"));
  await capture("02-case.png");
  await page.setViewportSize({width:390,height:844});
  await page.getByRole("searchbox").fill("absent-artifact-hq13");
  assert.ok(await page.getByText("No articles match these filters.").isVisible());
  await capture("03-recovery.png");
  await page.getByRole("button",{name:"Show first-reader cases"}).click();
  assert.equal(await page.locator("#result-count").innerText(),"92 articles");
  await page.locator("select[name=scope]").selectOption("all");
  assert.equal(await page.locator("#result-count").innerText(),"244 articles");
  const report=await page.request.get(origin+"/data/inventory.tsv");
  assert.equal((await report.text()).trim().split("\n").length,245);
  await page.goto(origin+"/cases.html#PMC13041278");
  assert.equal(await page.locator("#PMC13041278").getAttribute("open"),"");
  await page.goto(origin+"/paper.html");
  assert.ok(await page.getByRole("heading",{name:"Abstract",exact:true}).isVisible());
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth),true);
  const pdf=await page.request.get(origin+"/paper.pdf");
  assert.ok(pdf.ok() && (await pdf.body()).subarray(0,5).toString()==="%PDF-");
  assert.deepEqual(errors,[]);
  console.log("Desktop and mobile reader, record scope, deep links, empty-state recovery and downloads passed.");
}finally{await browser?.close();server.close();}
