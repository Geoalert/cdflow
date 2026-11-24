// Mock-db test: two annotators + an imported file + admin merge.
// Run: python3 -m cdflow build samples/talgar-construction -o dist/talgar-construction && python3 -m cdflow serve dist/talgar-construction &  then: node tests/mock_harness.js (needs playwright)
const {chromium}=require('playwright');
const mock = (uid, admin) => `
(()=>{ const KEY='mockdb';
 const load=()=>JSON.parse(localStorage.getItem(KEY)||'{}'), save=s=>localStorage.setItem(KEY,JSON.stringify(s));
 const subs=[]; const fire=()=>subs.forEach(f=>f());
 const snapDoc=(p)=>{const s=load();return {exists:p in s, data:()=>s[p], id:p.split('/').pop()}};
 const db={ doc:(p)=>({ set:async d=>{const s=load();s[p]=JSON.parse(JSON.stringify(d));save(s);fire();}, delete:async()=>{const s=load();delete s[p];save(s);fire();},
   onSnapshot:(cb)=>{const f=()=>cb(snapDoc(p));subs.push(f);setTimeout(f,10);return ()=>{};} }),
   collection:(c)=>({ onSnapshot:(cb)=>{const f=()=>{const s=load();cb({metadata:{fromCache:false},docs:Object.keys(s).filter(k=>k.startsWith(c+'/')).map(k=>({id:k.split('/').pop(),data:()=>s[k]}))});};subs.push(f);setTimeout(f,10);return()=>{};} }) };
 const user={ id:async()=>'${uid}', can:async()=>true, canEdit:async()=>${admin}, profiles:async(ids)=>Object.fromEntries(ids.map(i=>[i,{name:'Person '+i}])) };
 window.claude={use:async n=> n==='db'?db : n==='user'?user : null};
})();`;
(async()=>{const b=await chromium.launch();let store='{}';const mk=()=>b.newContext({viewport:{width:1400,height:1000}});const errs=[];
 // annotator u2 labels 3 items
 let ctx=await mk();let p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));await p.addInitScript(mock('u2',false));await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(900);
 await p.fill('#myName','Bob');await p.dispatchEvent('#myName','change');await p.evaluate(()=>document.activeElement.blur());
 for (const k of ['1','5','1']){await p.keyboard.press(k);await p.waitForTimeout(300);} await p.waitForTimeout(900);
 const adminVisible=await p.isVisible('#adminBox');store=await p.evaluate(()=>localStorage.getItem('mockdb'));await p.close();
 // anonymous labeller (no claude): labels 2, exports file content
 ctx=await mk();p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto('http://localhost:8765/index.html');await p.evaluate(()=>{localStorage.removeItem('talgar-construction-v1');localStorage.removeItem('talgar-construction-v1-me');});await p.reload();await p.waitForTimeout(900);
 await p.fill('#myName','Anon Carol');await p.dispatchEvent('#myName','change');await p.evaluate(()=>document.activeElement.blur());await p.keyboard.press('2');await p.waitForTimeout(300);await p.keyboard.press('1');await p.waitForTimeout(300);
 const saveTxt=await p.textContent('#saveBox');
 const file=await p.evaluate(()=>{ return null; });
 const lab=await p.evaluate(()=>localStorage.getItem('talgar-construction-v1')); const me=await p.evaluate(()=>localStorage.getItem('talgar-construction-v1-me'));
 await p.close();
 const fj=JSON.stringify({tool:'talgar-construction-check',version:1,annotator:JSON.parse(me),labels:JSON.parse(lab)});
 require('fs').writeFileSync(''+require('path').join(__dirname,'carol_export.json')+'',fj);
 // admin u1
 ctx=await mk();p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));await p.addInitScript(`localStorage.setItem('mockdb', ${JSON.stringify(store)})`);await p.addInitScript(mock('u1',true));await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(900);
 await p.keyboard.press('1');await p.waitForTimeout(900);
 await p.setInputFiles('#impFiles',''+require('path').join(__dirname,'carol_export.json')+'');await p.waitForTimeout(400);
 await p.click('#impGo');await p.waitForTimeout(800);
 await p.check('#review');await p.waitForTimeout(300);
 const sum=await p.textContent('#sumBox');const ann=await p.textContent('#annList');
 const merged=await p.evaluate(()=>null);
 await p.screenshot({path:require('path').join(__dirname,'tool_admin.png')});
 console.log(JSON.stringify({errs,adminVisible,saveTxt,sum,ann}));await b.close();})();
