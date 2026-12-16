import fs from 'node:fs';
const raw = fs.readFileSync('t1_raw.txt','utf8'); const i = raw.indexOf('{\n'); const j = JSON.parse(raw.slice(raw.indexOf('{', raw.search(/^\{/m))));
const rd = j.data.resultData.runData; const routes = {};
for (const n of ['人工复核队列','写入结果（模拟）']) (rd[n]||[]).forEach(r=>r.data.main[0].forEach(x=>routes[x.json.id]={node:n,via:x.json.via,classify:x.json.classify}));
const rm = rd['远程模型（模拟）'][0];
const out = {n8n:'2.50.14', mode:j.mode, status:j.status, finished:j.finished, ms:new Date(j.stoppedAt)-new Date(j.startedAt), routes, remote_node_ms: rm.executionTime, remote_main:rm.data.main[0].length, remote_error_out:(rm.data.main[1]||[]).length, nodes_run:Object.keys(rd)};
fs.writeFileSync('t1_out.json', JSON.stringify(out,null,1)); console.log(JSON.stringify(out));