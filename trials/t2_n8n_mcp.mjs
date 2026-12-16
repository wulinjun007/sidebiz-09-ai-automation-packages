import { spawn } from 'node:child_process';
import fs from 'node:fs';
const pkg = JSON.parse(fs.readFileSync('node_modules/n8n-mcp/package.json','utf8'));
const bin = typeof pkg.bin==='string'?pkg.bin:Object.values(pkg.bin)[0];
const t0 = Date.now();
const p = spawn('node',['node_modules/n8n-mcp/'+bin],{env:{...process.env, MCP_MODE:'stdio', LOG_LEVEL:'error', DISABLE_CONSOLE_OUTPUT:'true', N8N_MCP_TELEMETRY_DISABLED:'true'}});
let buf='', id=0; const pend={};
p.stdout.on('data',d=>{buf+=d; let k; while((k=buf.indexOf('\n'))>=0){const line=buf.slice(0,k);buf=buf.slice(k+1); try{const m=JSON.parse(line); if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];}}catch{}}});
let errTxt=''; p.stderr.on('data',d=>errTxt+=d);
const call=(method,params)=>new Promise((res,rej)=>{const i=++id; pend[i]=res; p.stdin.write(JSON.stringify({jsonrpc:'2.0',id:i,method,params})+'\n'); setTimeout(()=>rej(new Error('timeout '+method)),60000);});
const out={version:pkg.version, bin};
try{
 const init = await call('initialize',{protocolVersion:'2024-11-05',capabilities:{},clientInfo:{name:'sidebiz09',version:'0'}});
 p.stdin.write(JSON.stringify({jsonrpc:'2.0',method:'notifications/initialized'})+'\n');
 const tl = await call('tools/list',{}); out.tools = tl.result.tools.map(t=>t.name);
 const txt = r => (r.result&&r.result.content||[]).map(c=>c.text).join('\n');
 for (const f of ['skeleton-full','skeleton-lite','t1-demo']) {
   const wf = JSON.parse(fs.readFileSync('../samples/workflows/'+f+'.json','utf8'));
   const r = await call('tools/call',{name:'validate_workflow',arguments:{workflow:wf}});
   let t = txt(r); let j; try{ j=JSON.parse(t);}catch{ j={raw:t.slice(0,1500)}; }
   out[f] = {valid:j.valid, summary:j.summary, errors:(j.errors||[]).slice(0,12).map(e=>(e.node||'')+': '+(e.message||JSON.stringify(e)).slice(0,160)), warnings:(j.warnings||[]).slice(0,12).map(e=>(e.node||'')+': '+(e.message||'').slice(0,140)), raw:j.raw};
 }
 const ni = await call('tools/call',{name:'get_node',arguments:{nodeType:'nodes-base.wait'}}).catch(e=>({e:String(e)}));
 out.get_node_wait = (txt(ni)||JSON.stringify(ni)).slice(0,300);
}catch(e){ out.error=String(e); out.stderr=errTxt.slice(-800); }
out.ms = Date.now()-t0;
fs.writeFileSync('t2_out.json', JSON.stringify(out,null,1)); console.log(JSON.stringify(out,null,1).slice(0,6000)); p.kill(); process.exit(0);