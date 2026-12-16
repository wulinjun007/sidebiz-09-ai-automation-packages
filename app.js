(function(){
var IMG=window.IMG||{};
document.querySelectorAll('img[data-img]').forEach(function(im){var k=im.getAttribute('data-img');if(IMG[k])im.src=IMG[k];});
var W=window.WFB,$=function(id){return document.getElementById(id);};
var DEF={triggers:['form'],process:['classify'],outputs:['bitable']};
function pads(box,dict,grp,def){Object.keys(dict).forEach(function(k){var l=document.createElement('label');l.className='pad';l.innerHTML='<input type="checkbox" data-g="'+grp+'" value="'+k+'"'+(def.indexOf(k)>=0?' checked':'')+'><span>'+dict[k].cn+'</span>';box.appendChild(l);});}
pads($('gTrig'),W.TRIG,'triggers',DEF.triggers);pads($('gProc'),W.PROC,'process',DEF.process);pads($('gOut'),W.OUT,'outputs',DEF.outputs);
var tab='json',cur={};
function cfg(){var c={triggers:[],process:[],outputs:[],options:{timeoutFallback:$('oFb').checked,humanReturn:$('oRet').checked}};
 document.querySelectorAll('.pad input[data-g]').forEach(function(i){if(i.checked)c[i.dataset.g].push(i.value);});return c;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function board(wf){var ns=wf.nodes;if(!ns.length)return '<p style="padding:16px">先勾选至少一个触发源和一个输出。</p>';
 var xs=ns.map(function(n){return n.position[0];}),ys=ns.map(function(n){return n.position[1];});
 var minx=Math.min.apply(0,xs),maxx=Math.max.apply(0,xs),miny=Math.min.apply(0,ys),maxy=Math.max.apply(0,ys);
 var sx=0.62,NW=130,NH=46,pad=24,Wd=(maxx-minx)*sx+NW+pad*2,Ht=(maxy-miny)*0.62+NH+pad*2+40;
 var pos={};ns.forEach(function(n){pos[n.name]=[pad+(n.position[0]-minx)*sx,pad+(n.position[1]-miny)*0.62];});
 var g='<svg viewBox="0 0 '+Wd.toFixed(0)+' '+Ht.toFixed(0)+'" style="width:'+Math.max(560,Wd).toFixed(0)+'px;max-width:none" role="img" aria-label="流程板：'+ns.length+' 个节点">';
 g+='<defs><pattern id="via" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1" fill="#2d6a52"/></pattern></defs><rect width="100%" height="100%" fill="url(#via)"/>';
 Object.keys(wf.connections).forEach(function(a){wf.connections[a].main.forEach(function(arr,oi){arr.forEach(function(l){var p=pos[a],q=pos[l.node];if(!p||!q)return;
  var x1=p[0]+NW,y1=p[1]+NH/2+(oi?10:0),x2=q[0],y2=q[1]+NH/2,d;
  if(x2>x1){var mx=x1+(x2-x1)/2;d='M'+x1+' '+y1+' H'+mx+' V'+y2+' H'+x2;}else{var low=Math.max(p[1],q[1])+NH+22;d='M'+x1+' '+y1+' h10 V'+low+' H'+(x2-10)+' V'+y2+' H'+x2;}
  var back=x2<=x1;g+='<path d="'+d+'" fill="none" stroke="'+(oi?'#ff8a66':(back?'#eef1e4':'#d4893b'))+'" stroke-width="2.4"'+(oi||back?' stroke-dasharray="6 4"':'')+'/>';
  g+='<circle cx="'+x2+'" cy="'+y2+'" r="3.2" fill="#e9a35a"/>';});});});
 ns.forEach(function(n){var p=pos[n.name],parts=n.name.split('：'),kind=parts.length>1?parts[0]:'',label=parts.length>1?parts[1]:parts[0];
  var col=/^远程模型/.test(n.name)?'#e9a35a':(/^兜底|^退回/.test(n.name)?'#ff8a66':'#d4893b');
  g+='<g><rect x="'+p[0]+'" y="'+p[1]+'" width="'+NW+'" height="'+NH+'" rx="5" fill="#134a39" stroke="'+col+'" stroke-width="1.8"/>';
  for(var k=0;k<4;k++)g+='<rect x="'+(p[0]+14+k*30)+'" y="'+(p[1]-4)+'" width="10" height="5" fill="'+col+'"/>';
  g+='<text x="'+(p[0]+8)+'" y="'+(p[1]+18)+'" font-size="10" fill="#a3c2b1" font-family="monospace">'+esc(kind||n.type.replace('n8n-nodes-base.',''))+'</text>';
  g+='<text x="'+(p[0]+8)+'" y="'+(p[1]+35)+'" font-size="12" fill="#eef1e4">'+esc(label.length>10?label.slice(0,10)+'…':label)+'</text></g>';});
 g+='<text x="'+pad+'" y="'+(Ht-12)+'" font-size="11" fill="#a3c2b1">铜色＝正常 · 橙色虚线＝错误输出/兜底 · 白色虚线＝人工退回回路</text></svg>';return g;}
function tier(c,s){if(s.nodes>18)return ['定制','¥800 起'];if(c.process.indexOf('approval')>=0||c.triggers.length>2)return ['C 客户跟进','¥399'];if(c.process.indexOf('summary')>=0||c.outputs.indexOf('notify')>=0||c.triggers.indexOf('schedule')>=0)return ['B 日报汇总','¥199'];return ['A 咨询登记','¥99'];}
function placeholders(wf){var m=JSON.stringify(wf).match(/<YOUR_[A-Z_]+>/g)||[];return m.filter(function(v,i){return m.indexOf(v)===i;});}
function listMd(c,wf,s,t){var need=['你自己的 n8n（自托管或 n8n Cloud）'];
 if(c.triggers.indexOf('feishu')>=0||c.outputs.length)need.push('飞书自建应用（开通对应权限：多维表格写入 / 消息）');
 if(c.outputs.indexOf('notify')>=0)need.push('飞书群自定义机器人地址');
 if(s.ai)need.push('模型服务账号（国内合规模型，OpenAI 兼容接口）');
 var cred=wf.nodes.filter(function(n){return n.parameters&&n.parameters.authentication||/凭据|敏感/.test(n.notes||'');}).map(function(n){return '- '+n.name+'：'+(n.notes||'绑定凭据');});
 return '# 配置清单（'+t[0]+'）\n\n## 范围\n- 触发：'+c.triggers.map(function(k){return W.TRIG[k].cn;}).join('、')+'\n- 处理：'+(c.process.map(function(k){return W.PROC[k].cn;}).join('、')||'无')+'\n- 输出：'+c.outputs.map(function(k){return W.OUT[k].cn;}).join('、')+'\n- 节点数：'+s.nodes+'\n\n## 你需要自备\n'+need.map(function(x){return '- '+x;}).join('\n')+
 '\n\n## 需要你填写的占位符（文件里不含任何真实凭据）\n'+placeholders(wf).map(function(x){return '- '+x;}).join('\n')+'\n\n## 需要绑定凭据的节点\n'+(cred.join('\n')||'- 无')+
 '\n\n## 失败处理\n- 所有外部调用：失败重试 3 次，间隔 2 秒（建议值）\n- 远程模型超时：'+(c.options.timeoutFallback?'走本地规则兜底，不阻塞流程':'未启用（建议启用）')+'\n- 人工审批：'+(c.process.indexOf('approval')>=0?(c.options.humanReturn?'可退回，只重做这一条；退回超过 2 次转人工':'不可退回（建议启用）'):'未包含')+
 '\n\n## 数据与安全\n- 只保留流程需要的字段，测试用假数据\n- 对外地址（Webhook / 飞书事件）上线前加签名校验\n- 凭据只保存在你自己的 n8n 凭据库，卖家不索要、不保存\n';}
function quoteMd(c,s,t){return '# 报价草稿（建议值，未验证）\n\n| 项目 | 内容 |\n|---|---|\n| 套餐 | '+t[0]+' |\n| 价格 | '+t[1]+' |\n| 包含调试 | '+(t[0][0]==='C'?'3 次':'2 次')+' |\n| 预估交付工时 | '+s.hours.toFixed(1)+' h |\n| 月调用估算 | '+s.calls+' 次 AI 调用，约 ¥'+s.cost.toFixed(2)+'（模型费由你直接支付给模型服务商）|\n| 维护（可选）| ¥49 / 月 |\n\n边界：不代管账号；不做 API 中转；超出调试次数按次 ¥50；需求超出套餐范围转定制（¥800 起）。\n';}
function render(){var c=cfg(),wf=W.build(c),s=W.stats(c,wf,{runs:$('runs').value,tokens:$('tok').value,price:$('price').value}),t=tier(c,s);
 $('runsV').textContent=$('runs').value+' 次';
 var ok=c.triggers.length&&c.outputs.length;
 $('board').innerHTML=board(wf);
 $('meters').innerHTML=[[s.nodes,'节点数'],[s.calls,'AI 调用 / 月'],['¥'+s.cost.toFixed(2),'预估月模型费'],[s.hours.toFixed(1)+'h','交付工时（建议值）'],[t[1],t[0]]].map(function(m){return '<div class="meter"><b>'+m[0]+'</b><span>'+m[1]+'</span></div>';}).join('');
 var L=[];if(!ok)L.push(['bad','至少要有 1 个触发源和 1 个输出。']);
 L.push(s.checks.retry?['ok','重试：所有外部调用节点失败重试 3 次、间隔 2 秒。']:['bad','有外部调用节点没开重试。']);
 if(!s.ai)L.push(['na','超时兜底：没有远程模型节点，不需要。']);else L.push(s.checks.timeout?['ok','超时兜底：模型重试仍失败时走本地规则，流程不停。']:['bad','缺超时兜底：远程模型一超时，整条流程就停了。']);
 if(s.checks.human===null)L.push(['na','人工退回：未选人工审批。模型拿不准的条目建议进人工队列。']);else L.push(s.checks.human?['ok','人工退回：审批不通过只重做这一条，其余保留。']:['bad','人工审批没有退回分支：不通过的条目会被直接丢弃。']);
 var ph=placeholders(wf);L.push(['ok','凭据：文件里只有 '+ph.length+' 个占位符，不含任何密钥。']);
 if(c.triggers.indexOf('form')>=0||c.triggers.indexOf('feishu')>=0)L.push(['tip','会接触客户输入：只保留必要字段（已加「统一字段与脱敏」节点）。']);
 if(c.triggers.indexOf('webhook')>=0||c.triggers.indexOf('feishu')>=0)L.push(['tip','对外地址：上线前加签名校验（飞书事件用 Encrypt Key 验签）。']);
 $('checks').innerHTML=L.map(function(x){return '<li class="'+x[0]+'">'+x[1]+'</li>';}).join('');
 cur={json:JSON.stringify(wf,null,2),list:listMd(c,wf,s,t),quote:quoteMd(c,s,t)};$('code').textContent=cur[tab];}
document.querySelectorAll('.cfg input').forEach(function(i){i.addEventListener('input',render);i.addEventListener('change',render);});
$('outTabs').querySelectorAll('button').forEach(function(b){b.onclick=function(){tab=b.dataset.o;$('outTabs').querySelectorAll('button').forEach(function(x){x.className=x===b?'on':'';});$('code').textContent=cur[tab];};});
$('copy').onclick=function(){var t=$('code').textContent,btn=this;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){btn.textContent='已复制';},function(){var r=document.createRange();r.selectNodeContents($('code'));var se=getSelection();se.removeAllRanges();se.addRange(r);btn.textContent='已选中，按 Ctrl+C';}).then(function(){setTimeout(function(){btn.textContent='复制';},1500);});};
$('dl').onclick=function(){var name={json:'n8n-skeleton.json',list:'config-checklist.md',quote:'quote-draft.md'}[tab],type=tab==='json'?'application/json':'text/markdown';
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([cur[tab]],{type:type+';charset=utf-8'}));a.download=name;a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},1000);};
render();
var PATHS={n:['in','parse','gen','val','gate','out'],t:['in','parse','gen','local','val','gate','out'],r:['in','parse','gen','val','gate','regen','val','gate','out']};
var NOTE={n:'正常执行：表单、飞书消息或定时触发 → 统一字段并脱敏 → 远程模型分类和摘要 → 解析并校验字段 → 人工审批 → 写入多维表格并通知。',
 t:'模型超时：HTTP 节点重试 3 次仍失败，走错误输出到本地规则兜底（标记「待人工分类」），流程继续；n8n 本机实测见 t1、t1b。',
 r:'人工退回：审批人点「退回」，只把这一条送回模型重做，其余结果保留；退回超过 2 次转人工处理（退回机制同方向 06 的 LangGraph interrupt 实测）。'};
var svg=document.querySelector('.branch-svg'),bc='n',timer=null;
function lit(b,upto){var p=PATHS[b],n=upto==null?p.length:upto;
 svg.querySelectorAll('.e').forEach(function(e){e.setAttribute('class',e.getAttribute('class').replace(/ lit-\w/g,''));});
 svg.querySelectorAll('.nd').forEach(function(g){g.setAttribute('class','nd');});
 for(var i=0;i<n;i++){var g=svg.querySelector('.nd[data-n="'+p[i]+'"]');if(g)g.setAttribute('class','nd lit'+((p[i]==='local'||p[i]==='regen')?' warn':'')+(i===n-1&&upto!=null?' cur':''));
  if(i>0){var e=svg.querySelector('.e[data-a="'+p[i-1]+'"][data-b="'+p[i]+'"]');if(e)e.setAttribute('class',e.getAttribute('class')+' lit-'+b);}}
 $('branchNote').textContent=NOTE[b];}
document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(btn){btn.onclick=function(){clearInterval(timer);bc=btn.getAttribute('data-b');document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(x){x.className=x===btn?'on':'';});lit(bc);};});
$('stepBtn').onclick=function(){clearInterval(timer);var k=1;lit(bc,k);timer=setInterval(function(){k++;if(k>PATHS[bc].length){clearInterval(timer);lit(bc);return;}lit(bc,k);},700);};
lit('n');
})();
