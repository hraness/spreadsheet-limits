import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

export async function serve() {
  const base=fileURLToPath(new URL("../docs/",import.meta.url));
  const mime={".html":"text/html; charset=utf-8",".css":"text/css",".js":"text/javascript",".svg":"image/svg+xml",".ttf":"font/ttf",".tsv":"text/tab-separated-values",".pdf":"application/pdf"};
  const server=http.createServer((req,res)=>{
    const pathname=decodeURIComponent(new URL(req.url,"http://localhost").pathname).replace(/^\/+/, "") || "index.html";
    const target=path.resolve(base,pathname);
    if (!target.startsWith(path.resolve(base)+path.sep) || !fs.existsSync(target) || !fs.statSync(target).isFile()) {
      res.writeHead(404);res.end();return;
    }
    res.writeHead(200,{"Content-Type":mime[path.extname(target)]||"application/octet-stream"});
    fs.createReadStream(target).pipe(res);
  });
  await new Promise((resolve,reject)=>server.once("error",reject).listen(0,"127.0.0.1",resolve));
  return {server,origin:"http://127.0.0.1:"+server.address().port};
}
