/* 套餐配置器 → n8n workflow JSON 骨架生成器（浏览器与 Node 共用）。
   不含任何凭据：所有 <YOUR_...> 占位符和凭据都需要你在自己的 n8n 里填写。 */
(function(G){
var TRIG={
 form:{cn:'表单提交',node:{type:'n8n-nodes-base.formTrigger',typeVersion:2.2,parameters:{formTitle:'需求登记',formFields:{values:[{fieldLabel:'称呼',requiredField:true},{fieldLabel:'内容',fieldType:'textarea',requiredField:true}]},options:{}}}},
 feishu:{cn:'飞书消息（事件订阅）',node:{type:'n8n-nodes-base.webhook',typeVersion:2,parameters:{httpMethod:'POST',path:'feishu-event',responseMode:'onReceived',options:{}}},note:'飞书开放平台自建应用 → 事件订阅地址指向此 Webhook；需校验 Verification Token / Encrypt Key（由你在 n8n 凭据或环境变量里配置）'},
 schedule:{cn:'定时（每天 9:00）',node:{type:'n8n-nodes-base.scheduleTrigger',typeVersion:1.2,parameters:{rule:{interval:[{field:'days',triggerAtHour:9}]}}}},
 webhook:{cn:'通用 Webhook',node:{type:'n8n-nodes-base.webhook',typeVersion:2,parameters:{httpMethod:'POST',path:'intake',responseMode:'onReceived',options:{}}},note:'对外暴露前加签名校验或 Header 鉴权'}};
var PROC={classify:{cn:'AI 分类',prompt:'把输入分到：咨询/售后/合作/其他，只输出类别'},summary:{cn:'AI 摘要',prompt:'用 3 句话总结输入'},approval:{cn:'人工审批'}};
var OUT={bitable:{cn:'写入飞书多维表格'},notify:{cn:'飞书群通知'}};
function aiNode(name,prompt,pos){return {name:name,type:'n8n-nodes-base.httpRequest',typeVersion:4.2,position:pos,retryOnFail:true,maxTries:3,waitBetweenTries:2000,onError:'continueErrorOutput',
 notes:'远程模型（OpenAI 兼容接口）。URL、模型名、凭据都由你填写；超时 30s，失败重试 3 次，仍失败走错误输出',
 parameters:{method:'POST',url:'<YOUR_MODEL_BASE_URL>/chat/completions',authentication:'genericCredentialType',genericAuthType:'httpHeaderAuth',sendBody:true,specifyBody:'json',
  jsonBody:'={{ JSON.stringify({model:"<YOUR_MODEL>",messages:[{role:"system",content:"'+prompt+'"},{role:"user",content:$json.text}]}) }}',options:{timeout:30000}}};}
function code(name,js,pos,notes){var n={name:name,type:'n8n-nodes-base.code',typeVersion:2,position:pos,parameters:{jsCode:js}};if(notes)n.notes=notes;return n;}
function build(cfg){
 cfg=cfg||{};var tr=cfg.triggers||[],pr=cfg.process||[],ou=cfg.outputs||[],o=cfg.options||{};
 var nodes=[],con={},x=0;
 function link(a,b,outIdx){outIdx=outIdx||0;con[a]=con[a]||{main:[]};while(con[a].main.length<=outIdx)con[a].main.push([]);con[a].main[outIdx].push({node:b,type:'main',index:0});}
 tr.forEach(function(k,i){var t=TRIG[k],n=JSON.parse(JSON.stringify(t.node));n.name='触发：'+t.cn;n.position=[0,i*160];if(t.note)n.notes=t.note;if(n.type==='n8n-nodes-base.webhook')n.webhookId='<GENERATED_ON_IMPORT>';nodes.push(n);});
 var norm=code('统一字段与脱敏','return $input.all().map(i => { const j = i.json; const text = String(j.text || j["内容"] || (j.body && (j.body.text || (j.body.event && j.body.event.message && j.body.event.message.content))) || "").slice(0, 4000);\n  return { json: { text, source: j.source || "unknown", received_at: new Date().toISOString() } }; });',[260,0],'只保留流程需要的字段；不落库手机号、身份证等敏感信息');
 nodes.push(norm);tr.forEach(function(k){link('触发：'+TRIG[k].cn,norm.name);});
 var prev=norm.name,px=520,aiNames=[];
 pr.filter(function(k){return k!=='approval';}).forEach(function(k){var p=PROC[k],nm='远程模型：'+p.cn;nodes.push(aiNode(nm,p.prompt,[px,0]));link(prev,nm,0);aiNames.push(nm);
  var merge=code('解析：'+p.cn,'return $input.all().map(i => ({ json: { ...i.json, '+k+': (i.json.choices && i.json.choices[0] && i.json.choices[0].message.content) || i.json.'+k+' || "" } }));',[px+260,0]);
  nodes.push(merge);link(nm,merge.name,0);
  if(o.timeoutFallback!==false){var fb=code('兜底：'+p.cn+'（本地规则）','return $input.all().map(i => ({ json: { ...i.json, '+k+': "'+(k==='classify'?'待人工分类':'（模型超时，未生成摘要）')+'", fallback: true } }));',[px+260,160],'远程模型重试仍失败时走这里，不阻塞流程');nodes.push(fb);link(nm,fb.name,1);link(fb.name,merge.name+'·汇合',0);}
  prev=merge.name;px+=520;});
 // 汇合占位：把兜底节点直接接回解析后的下一步
 var fixups=[];
 nodes.forEach(function(n){});
 if(pr.indexOf('approval')>=0){
  var ask=code('发送审批卡片（飞书）','return $input.all();',[px,0],'用飞书消息卡片发给审批人，按钮回调到下面的 Wait 节点 resume URL');
  var wait={name:'等待人工确认',type:'n8n-nodes-base.wait',typeVersion:1.2,position:[px+220,0],parameters:{resume:'webhook',httpMethod:'POST',options:{}},webhookId:'<GENERATED_ON_IMPORT>',notes:'超过 24 小时无人处理 → 提醒审批人（建议值）'};
  var gate={name:'是否通过',type:'n8n-nodes-base.if',typeVersion:2.2,position:[px+440,0],parameters:{conditions:{options:{caseSensitive:true,leftValue:'',typeValidation:'loose'},conditions:[{id:'approved',leftValue:'={{ $json.body ? $json.body.approved : $json.approved }}',rightValue:'',operator:{type:'boolean',operation:'true',singleValue:true}}],combinator:'and'},options:{}}};
  nodes.push(ask,wait,gate);link(prev,ask.name);link(ask.name,wait.name);link(wait.name,gate.name);
  if(o.humanReturn!==false){var back=code('退回：只重做这一条','return $input.all().map(i => ({ json: { ...i.json, returned: (i.json.returned || 0) + 1 } }));',[px+440,200],'退回超过 2 次转人工处理，避免无限循环（建议值）');nodes.push(back);link(gate.name,back.name,1);link(back.name,aiNames.length?aiNames[0]:ask.name);}
  prev=gate.name;px+=700;}
 ou.forEach(function(k,i){var nm='输出：'+OUT[k].cn,n;
  if(k==='bitable')n={name:nm,type:'n8n-nodes-base.httpRequest',typeVersion:4.2,position:[px,i*160],retryOnFail:true,maxTries:3,waitBetweenTries:2000,parameters:{method:'POST',url:'https://open.feishu.cn/open-apis/bitable/v1/apps/<YOUR_APP_TOKEN>/tables/<YOUR_TABLE_ID>/records',authentication:'genericCredentialType',genericAuthType:'httpHeaderAuth',sendBody:true,specifyBody:'json',jsonBody:'={{ JSON.stringify({fields:{"内容":$json.text,"分类":$json.classify||"","摘要":$json.summary||"","来源":$json.source}}) }}',options:{timeout:15000}},notes:'tenant_access_token 由你在 n8n 凭据中配置；本骨架不含任何密钥'};
  else n={name:nm,type:'n8n-nodes-base.httpRequest',typeVersion:4.2,position:[px,i*160],retryOnFail:true,maxTries:3,waitBetweenTries:2000,parameters:{method:'POST',url:'<YOUR_FEISHU_BOT_WEBHOOK>',sendBody:true,specifyBody:'json',jsonBody:'={{ JSON.stringify({msg_type:"text",content:{text:"["+($json.classify||"新消息")+"] "+$json.text.slice(0,80)}}) }}',options:{timeout:15000}},notes:'群机器人地址属于敏感信息，放进 n8n 凭据或环境变量，不要写进流程文件'};
  nodes.push(n);link(prev,nm,0);});
 // 把「兜底→解析·汇合」改为「兜底→解析节点之后的第一个节点」
 Object.keys(con).forEach(function(a){con[a].main.forEach(function(arr){arr.forEach(function(l){if(/·汇合$/.test(l.node)){var target=l.node.replace(/·汇合$/,'');var nx=con[target]&&con[target].main[0]&&con[target].main[0][0];l.node=nx?nx.node:target;}});});});
 return {name:'轻量套餐骨架 · '+tr.map(function(k){return TRIG[k].cn;}).join('+'),nodes:nodes,connections:con,settings:{executionOrder:'v1',saveDataErrorExecution:'all',saveDataSuccessExecution:'none',executionTimeout:300},pinData:{},meta:{generator:'sidebiz-09 套餐配置器',credentials:'未包含：请在你自己的 n8n 中创建凭据并绑定到标注节点'}};}
function stats(cfg,wf,p){p=p||{};var runs=+p.runs||600,tok=+p.tokens||1500,price=+p.price||0.004;
 var ai=wf.nodes.filter(function(n){return /^远程模型/.test(n.name);}).length;
 var calls=runs*ai, cost=calls*tok/1000*price;
 var hours=2+wf.nodes.length*0.5+(cfg.triggers||[]).length*1+((cfg.process||[]).indexOf('approval')>=0?2:0)+((cfg.outputs||[]).indexOf('bitable')>=0?1.5:0)+1;
 var hasAI=ai>0,o=cfg.options||{};
 var checks={retry:wf.nodes.filter(function(n){return n.type==='n8n-nodes-base.httpRequest';}).every(function(n){return n.retryOnFail;}),
  timeout:!hasAI||wf.nodes.some(function(n){return /^兜底/.test(n.name);}),
  human:(cfg.process||[]).indexOf('approval')<0?null:wf.nodes.some(function(n){return /^退回/.test(n.name);})};
 return {nodes:wf.nodes.length,ai:ai,calls:calls,cost:cost,hours:hours,checks:checks};}
G.WFB={build:build,stats:stats,TRIG:TRIG,PROC:PROC,OUT:OUT};
})(typeof window!=='undefined'?window:globalThis);
