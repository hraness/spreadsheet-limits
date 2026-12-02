import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {chromium} from "playwright-core";
import {serve} from "./serve.mjs";

const root=fileURLToPath(new URL("../",import.meta.url));
const {server,origin}=await serve();
let browser;
try {
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage();
  await page.goto(origin+"/paper.html",{waitUntil:"networkidle"});
  await page.evaluate(async()=>{
    await document.fonts.ready;
    for(const a of document.querySelectorAll("a[href]")){
      const raw=a.getAttribute("href");
      if (!raw.startsWith("#") && !/^[a-z]+:/i.test(raw)) a.href=new URL(raw,"https://hraness.github.io/spreadsheet-limits/").href;
    }
  });
  await page.pdf({
    path:path.join(root,"docs/paper.pdf"),format:"A4",preferCSSPageSize:true,printBackground:true,tagged:true,outline:true,
    displayHeaderFooter:true,headerTemplate:"<span></span>",
    footerTemplate:'<div style="width:100%;font:8px Arial;color:#506765;text-align:center;">Hraness Research · Spreadsheet limits · v0.2.0 &nbsp; | &nbsp; <span class="pageNumber"></span></div>'
  });
  const inputs=["docs/paper.html","docs/style.css",...fs.readdirSync(path.join(root,"docs/figures")).sort().map(f=>"docs/figures/"+f),...fs.readdirSync(path.join(root,"docs/fonts")).filter(f=>f.endsWith(".ttf")).sort().map(f=>"docs/fonts/"+f),"site/pdf.mjs","docs/paper.pdf"];
  fs.writeFileSync(path.join(root,"paper/pdf-checksums.tsv"),"path\tsha256\n"+inputs.map(p=>p+"\t"+crypto.createHash("sha256").update(fs.readFileSync(path.join(root,p))).digest("hex")).join("\n")+"\n");
} finally {
  await browser?.close();server.close();
}
