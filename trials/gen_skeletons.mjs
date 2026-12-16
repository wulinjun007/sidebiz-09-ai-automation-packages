import fs from 'node:fs';
await import('../samples/wf-builder.js');
const W = globalThis.WFB;
const full = W.build({triggers:['form','feishu','schedule','webhook'],process:['classify','summary','approval'],outputs:['bitable','notify'],options:{}});
const lite = W.build({triggers:['form'],process:['classify'],outputs:['bitable'],options:{}});
fs.mkdirSync('../samples/workflows',{recursive:true});
fs.writeFileSync('../samples/workflows/skeleton-full.json', JSON.stringify(full,null,2));
fs.writeFileSync('../samples/workflows/skeleton-lite.json', JSON.stringify(lite,null,2));
const names = new Set(full.nodes.map(n=>n.name)); const dangling=[];
for (const [a,v] of Object.entries(full.connections)) { if(!names.has(a)) dangling.push(a); v.main.flat().forEach(l=>{ if(!names.has(l.node)) dangling.push(l.node); }); }
console.log(JSON.stringify({full:W.stats({triggers:['form','feishu','schedule','webhook'],process:['classify','summary','approval'],outputs:['bitable','notify']},full), lite:W.stats({triggers:['form'],process:['classify'],outputs:['bitable']},lite), dangling, secretsLike: /sk-|Bearer [A-Za-z0-9]{10}/.test(JSON.stringify(full))}));