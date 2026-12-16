import fs from 'node:fs';
const raw = fs.readFileSync('t1b_raw.txt','utf8'); const j = JSON.parse(raw.slice(raw.search(/^\{/m)));
const rd = j.data.resultData.runData; const rm = rd['远程模型（模拟）'];
const out = {status:j.status, ms:new Date(j.stoppedAt)-new Date(j.startedAt), remote_runs: rm.length, remote_ms: rm.map(r=>r.executionTime), remote_status: rm.map(r=>r.executionStatus), error_out: rm.map(r=>(r.data&&r.data.main[1]||[]).length), err: rm.map(r=>r.error&&r.error.message), fallback_ran: !!rd['兜底（本地规则）'], routes: (rd['人工复核队列']||[]).flatMap(r=>r.data.main[0].map(x=>x.json.via))};
fs.writeFileSync('t1b_out.json', JSON.stringify(out,null,1)); console.log(JSON.stringify(out));