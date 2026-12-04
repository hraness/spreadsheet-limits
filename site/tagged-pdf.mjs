import {chromium} from "playwright-core";
import {serve} from "./serve.mjs";

// Preserve the tagged, bookmarkable print edition at its original public URL.
export async function renderTaggedPdf(destination) {
  const {server, origin} = await serve();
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
      path:destination,format:"A4",preferCSSPageSize:true,printBackground:true,tagged:true,outline:true,
      displayHeaderFooter:true,headerTemplate:"<span></span>",
      footerTemplate:'<div style="width:100%;font:8px Arial;color:#506765;text-align:center;">Hraness Research · Spreadsheet limits · v0.3.0 &nbsp; | &nbsp; <span class="pageNumber"></span></div>'
    });
  } finally {
    await browser?.close();
    server.close();
  }
}
