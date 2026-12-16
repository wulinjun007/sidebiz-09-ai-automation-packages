import crypto from 'node:crypto';
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const lark = require('@larksuiteoapi/node-sdk');
const ver = JSON.parse(fs.readFileSync('node_modules/@larksuiteoapi/node-sdk/package.json','utf8')).version;
const encryptKey = crypto.randomBytes(16).toString('hex'); // 本次测试临时生成，非真实凭据，不落盘
const verificationToken = 'test-' + crypto.randomBytes(4).toString('hex');
function enc(obj){ const key = crypto.createHash('sha256').update(encryptKey).digest(); const iv = crypto.randomBytes(16); const c = crypto.createCipheriv('aes-256-cbc', key, iv); return Buffer.concat([iv, c.update(JSON.stringify(obj),'utf8'), c.final()]).toString('base64'); }
const out = {sdk: ver};
const t0 = Date.now();
// 1) URL 校验 challenge（加密）
const ch = lark.generateChallenge({encrypt: enc({type:'url_verification', challenge:'abc123', token: verificationToken})}, {encryptKey});
out.challenge = ch;
// 2) 加密事件 → 分发
let got = null;
const disp = new lark.EventDispatcher({encryptKey, verificationToken, loggerLevel: lark.LoggerLevel.error}).register({
 'im.message.receive_v1': async (data) => { got = {type:'im.message.receive_v1', text: JSON.parse(data.message.content).text, chat_type: data.message.chat_type}; return 'ok'; }
});
const ev = {schema:'2.0', header:{event_id:'ev-1', event_type:'im.message.receive_v1', create_time:String(Date.now()), token: verificationToken, app_id:'cli_test'}, event:{sender:{sender_id:{open_id:'ou_test'}}, message:{message_id:'om_1', chat_type:'p2p', message_type:'text', content: JSON.stringify({text:'帮我把今天的日报汇总一下'})}}};
const ts = String(Math.floor(Date.now()/1000)), nonce = 'n' + crypto.randomBytes(4).toString('hex');
const body = {encrypt: enc(ev)}; const raw = JSON.stringify(body);
const sig = crypto.createHash('sha256').update(ts + nonce + encryptKey + raw).digest('hex');
const r1 = await disp.invoke(Object.assign(Object.create({headers:{'x-lark-request-timestamp':ts,'x-lark-request-nonce':nonce,'x-lark-signature':sig}, rawBody: raw}), body));
out.dispatch = {ret: r1, got};
// 3) 篡改签名 → 应被拒绝
got = null;
const r2 = await disp.invoke(Object.assign(Object.create({headers:{'x-lark-request-timestamp':ts,'x-lark-request-nonce':nonce,'x-lark-signature':'0'.repeat(64)}, rawBody: raw}), body));
out.tampered = {ret: r2, handlerCalled: !!got};
// 4) 错误的 token → 应被拒绝
got = null;
const ev2 = JSON.parse(JSON.stringify(ev)); ev2.header.token = 'wrong';
const body3 = {encrypt: enc(ev2)}; const raw3 = JSON.stringify(body3);
const sig3 = crypto.createHash('sha256').update(ts + nonce + encryptKey + raw3).digest('hex');
const r3 = await disp.invoke(Object.assign(Object.create({headers:{'x-lark-request-timestamp':ts,'x-lark-request-nonce':nonce,'x-lark-signature':sig3}}), body3));
out.wrongToken = {ret: r3, handlerCalled: !!got};
out.ms = Date.now() - t0;
out.api_call = '未执行：真实 API 需要飞书自建应用的 App ID / App Secret，本次不读取也不使用任何凭据';
fs.writeFileSync('t3_out.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1));