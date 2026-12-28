import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require=createRequire(new URL('../wildcraft-gallery/package.json',import.meta.url));
const { chromium }=require('playwright-core');
const { PNG }=require('pngjs');
const base='http://127.0.0.1:3000';
const dir=path.resolve(process.argv[2]||'wildcraft-ui-check/results');
await fs.mkdir(dir,{recursive:true});
const upstream='2eaa43c71cfe33105897f6dca8e00e75a55da471';
let id=0;
async function rpc(method,params={}){
 const response=await fetch(base+'/mcp',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({jsonrpc:'2.0',id:++id,method,params})});
 if(!response.ok)throw Error('MCP HTTP '+response.status);
 const json=await response.json();
 if(json.error)throw Error('MCP '+JSON.stringify(json.error));
 return json.result;
}
async function call(name,params={}) {
 return JSON.parse((await rpc('tools/call',{name,arguments:params})).content[0].text);
}
const shots=[
 {id:'01-city-ui',label:'Town & City',preset:'city',n:16,eye:[10,8.6,21],target:[0,3,-4]},
 {id:'02-obby-ui',label:'Roblox Obby World',preset:'roblox_obby',n:11,eye:[7.3,4.9,12.4],target:[-.35,1,-1.8]},
 {id:'03-valley-ui',label:'Voxel Sunset Valley',preset:'voxel_sunset_valley',n:18,eye:[3.8,3.6,10.2],target:[0,2.25,-4.1]}
];
const delay=ms=>new Promise(r=>setTimeout(r,ms));
let live=false;
for(let i=0;i<90;i++){
 try{let r=await fetch(base+'/api/mcp/info');if(r.ok){live=true;break;}}catch{}
 await delay(1000);
}
if(!live)throw Error('Upstream npm run dev unavailable');
const init=await rpc('initialize',{protocolVersion:'2024-11-05',capabilities:{},clientInfo:{name:'wildcraft-ui-audit',version:'1.0'}});
const toolList=(await rpc('tools/list')).tools;
for(const name of ['generate_environment','set_camera_keyframe','export_scene_spec','render_scene_video'])if(!toolList.some(t=>t.name===name))throw Error('MCP tool missing '+name);
console.log('Upstream MCP initialize:', JSON.stringify(init.serverInfo),'tools:',toolList.length);
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']});
const result=[];
try{
 for(const shot of shots){
  const context=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1});
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  // The app refers to Google fonts; reject all external browser requests.
  await page.route('**/*',r=>r.request().url().startsWith(base+'/')?r.continue():r.abort());
  await page.goto(base+'/',{waitUntil:'domcontentloaded',timeout:90000});
  await page.getByText('WildCraft 3D',{exact:true}).waitFor({timeout:90000});
  const canvas=page.locator('canvas').first();
  await canvas.waitFor({timeout:90000});
  if(await page.getByRole('button',{name:'Pause',exact:true}).count())await page.getByRole('button',{name:'Pause',exact:true}).click({timeout:60000});
  await page.getByRole('button',{name:'Worlds',exact:true}).click();
  await page.getByRole('button',{name:new RegExp('^'+shot.label)}).click({timeout:60000});
  await page.getByText(new RegExp('^'+shot.n+' objects')).waitFor({timeout:60000});
  let scene;
  for(let i=0;i<30;i++){scene=await call('export_scene_spec');if(scene.environment===shot.preset&&scene.objects?.length===shot.n)break;await delay(250)}
  if(scene.environment!==shot.preset||scene.objects.length!==shot.n)throw Error('UI preset did not sync to MCP: '+shot.preset);
  // Exercise the documented real MCP camera command; do not import engine or patch source.
  const mcpInfo=await (await fetch(base+'/api/mcp/info')).json();
  if(!mcpInfo.connectedViewports)throw Error('No native viewport SSE connection');
  const mcpCamera=await call('set_camera_keyframe',{mode:'fixed',position:shot.eye,target:shot.target});
  if(mcpCamera.camera.mode!=='fixed')throw Error('MCP camera failed');
  await page.getByRole('button',{name:'Fixed',exact:true}).waitFor();
  await page.getByTitle('Toggle Grid',{exact:true}).click();
  await delay(1800);
  // This is a full browser screenshot of the real upstream React editor.
  const proofPath=path.join(dir,shot.id+'-studio-proof.png');
  await page.screenshot({path:proofPath,timeout:60000});
  await page.getByTitle('Cinema / Zen Viewport',{exact:true}).click();
  await page.getByRole('button',{name:'Exit Cinema View',exact:true}).waitFor({timeout:60000});
  await page.waitForFunction(()=>{const c=document.querySelector('canvas');return c?.width===1440&&c?.height===900},{},{timeout:60000});
  await delay(1800);
  // Direct read of the canvas already rendered by the original running app. This does not draw any geometry.
  const uri=await canvas.evaluate(c=>c.toDataURL('image/png'));
  const bytes=Buffer.from(uri.split(',')[1],'base64');
  const png=PNG.sync.read(bytes);const palette=new Set();let min=255,max=0;
  for(let i=0;i<png.data.length;i+=4*37){const [r,g,b]=png.data.subarray(i,i+3);palette.add((r<<16)|(g<<8)|b);min=Math.min(min,r,g,b);max=Math.max(max,r,g,b)}
  if(png.width!==1440||png.height!==900||palette.size<120||max-min<40)throw Error('Blank or invalid native app canvas '+shot.id);
  const sha=createHash('sha256').update(bytes).digest('hex');
  if(result.some(o=>o.sha256===sha))throw Error('Duplicate PNG');
  await fs.writeFile(path.join(dir,shot.id+'.png'),bytes);
  await fs.writeFile(path.join(dir,shot.id+'-scene.json'),JSON.stringify(await call('export_scene_spec'),null,2));
  if(errors.length)throw Error('Unexpected browser exception: '+errors.join('; '));
  result.push({id:shot.id,preset:shot.preset,uiLabel:shot.label,objectCount:scene.objects.length,connectedViewports:mcpInfo.connectedViewports,width:png.width,height:png.height,sampledColors:palette.size,sha256:sha,proofSha256:createHash('sha256').update(await fs.readFile(proofPath)).digest('hex')});
  console.log(JSON.stringify(result.at(-1)));
  await context.close();
 }
 await fs.writeFile(path.join(dir,'manifest.json'),JSON.stringify({upstream,githubRun:process.env.GITHUB_RUN_ID,implementation:'Original upstream npm run dev + original React UI preset clicks, SSE-connected documented MCP camera tool, original viewport native canvas PNG extraction',mcp:init.serverInfo,shots:result},null,2));
}finally{await browser.close()}
