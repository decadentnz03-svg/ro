import {build} from 'esbuild';
import { chromium } from 'playwright-core';
import {PNG} from 'pngjs';
import {createServer} from 'node:http';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const upstream=path.resolve(process.argv[2]||'../upstream');
const out=path.resolve(process.argv[3]||'renders');
const sourceCommit='2eaa43c71cfe33105897f6dca8e00e75a55da471';
if(execFileSync('git',['-C',upstream,'rev-parse','HEAD'],{encoding:'utf8'}).trim()!==sourceCommit) throw Error('Wrong revision');
const bundle=await build({entryPoints:[path.join(here,'entry.ts')],bundle:true,write:false,platform:'browser',format:'iife',target:'es2022',
 alias:{'upstream-engine':path.join(upstream,'src/engine/SceneEngine.ts'),'upstream-presets':path.join(upstream,'src/environments/environmentPresets.ts')},
 nodePaths:[path.join(here,'node_modules')],logLevel:'warning'});
const server=createServer((req,res)=>{
 if(req.url==='/app.js'){res.writeHead(200,{'Content-Type':'application/javascript'});res.end(bundle.outputFiles[0].contents);}
 else if(req.url==='/'){res.writeHead(200,{'Content-Type':'text/html'});res.end('<!doctype html><meta charset=utf-8><style>html,body,#stage{width:100%;height:100%;margin:0;overflow:hidden}canvas{display:block}</style><main id="stage"></main><script src="/app.js"></script>');}
 else{res.writeHead(404);res.end();}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
let browser;
try{
 const exe=process.env.CHROME_BIN||'/usr/bin/google-chrome';
 browser=await chromium.launch({executablePath:exe,headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']});
 const shots=['01-town-avenue','02-obby-plaza','03-sunset-valley'], manifest=[];
 await fs.mkdir(out,{recursive:true});
 for(const id of shots){
  const page=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page:',e.message));
  await page.goto('http://127.0.0.1:'+server.address().port+'/');
  const {data,...shot}=await page.evaluate(id=>window.takeWildcraftShot(id),id);
  const bytes=Buffer.from(data.split(',')[1],'base64');
  const png=PNG.sync.read(bytes);const colors=new Set();let min=255,max=0;
  for(let i=0;i<png.data.length;i+=4*37){
    const [r,g,b]=png.data.subarray(i,i+3); colors.add((r<<16)|(g<<8)|b);min=Math.min(min,r,g,b);max=Math.max(max,r,g,b);
  }
  if(png.width!==1440||png.height!==900||shot.objectCount<5||shot.triangles<100||colors.size<120||max-min<40)throw Error('Invalid or blank render: '+id);
  if(manifest.some(i=>i.sha256===createHash('sha256').update(bytes).digest('hex')))throw Error('Duplicate output');
  await fs.writeFile(path.join(out,id+'.png'),bytes);
  manifest.push({...shot,sampledColors:colors.size,sha256:createHash('sha256').update(bytes).digest('hex')}); console.log(JSON.stringify(manifest.at(-1)));
  await page.close();
 }
 await fs.writeFile(path.join(out,'manifest.json'),JSON.stringify({source:'https://github.com/3rj4n/Wildcraft3s',commit:sourceCommit,githubRun:process.env.GITHUB_RUN_ID||null,shots:manifest},null,2));
}finally{await browser?.close();server.close();}