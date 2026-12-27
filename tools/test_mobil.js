// Telefon testi: dokunmatik çubuk, bakış, uçma, harita ve ekran görüntüleri (npm run test:mobil)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let bad=0;
for(const[ad,w,h]of[['dikey',390,844],['yatay',844,390]]){
const x=await b.newContext({viewport:{width:w,height:h},isMobile:true,hasTouch:true,deviceScaleFactor:2}),p=await x.newPage();p.setDefaultTimeout(200000);const err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&err.push(m.text()));
await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>r.fulfill({body:fs.readFileSync(path.join(ROOT,'node_modules/three',r.request().url().split('three@0.160.0/')[1])),contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}}));
const t0=Date.now();await p.goto('file://'+ROOT+'/dist/index.html');await p.waitForFunction('window.__dbg');console.log(ad,'açılış ms',Date.now()-t0);await p.evaluate('__dbg.stop()');
await p.evaluate('__dbg.frame()');await p.screenshot({path:ROOT+'/build/mobil-'+ad+'-0.png'});
const step=async n=>p.evaluate(n=>{for(let i=0;i<n;i++)__dbg.tick(.05)},n),me=()=>p.evaluate('({...__dbg.me})'),ok=(n,v)=>{console.log(v?'  ok ':'  HATA',n);if(!v)bad++};
await p.tap('#go');const c=await x.newCDPSession(p),touch=(type,pts)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map((q,i)=>({x:q[0],y:q[1],id:q[2]??i}))});
const box=async s=>{const r=await(await p.$(s)).boundingBox();return[r.x+r.width/2,r.y+r.height/2]};const j=await box('#joy');let a=await me();
await touch('touchStart',[[...j,1]]);await touch('touchMove',[[j[0],j[1]-40,1]]);await step(10);let m=await me();const d1=Math.hypot(m.x-a.x,m.z-a.z);ok('çubukla yürüme '+d1.toFixed(2)+' m',d1>.6&&d1<1.6);
const L=[w*.55,h*.45,2];await touch('touchStart',[[j[0],j[1]-40,1],L]);await touch('touchMove',[[j[0],j[1]-75,1],[L[0]+60,L[1],2]]);await p.waitForTimeout(200);a=await me();await step(4);m=await me();ok('aynı anda bakma',Math.abs(a.yaw-await p.evaluate('__dbg.yaw0'))>.05);const d2=Math.hypot(m.x-a.x,m.z-a.z);ok('sona itince koşma '+d2.toFixed(2)+' m',d2>.9);
await touch('touchEnd',[]);a=await me();await step(5);m=await me();ok('bırakınca durma',Math.hypot(m.x-a.x,m.z-a.z)<.01);
await p.evaluate('__dbg.frame()');await p.screenshot({path:ROOT+'/build/mobil-'+ad+'-1.png'});
console.log('  çizim',await p.evaluate('__dbg.R.info.autoReset=false,__dbg.R.info.reset(),__dbg.R.shadowMap.needsUpdate=true,__dbg.frame(),JSON.stringify(__dbg.R.info.render)'));
await p.tap('#menu');ok('menü',await p.isVisible('#time'));await p.evaluate('__dbg.time(20.7);__dbg.frame()');await p.screenshot({path:ROOT+'/build/mobil-'+ad+'-2.png'});await p.tap('#menu');await p.evaluate('__dbg.time(10)');
await p.tap('#map');ok('harita büyüme',await p.evaluate("document.getElementById('map').classList.contains('big')"));await p.screenshot({path:ROOT+'/build/mobil-'+ad+'-3.png'});a=await me();await p.tap('#map');m=await me();ok('ışınlanma',Math.hypot(m.x-a.x,m.z-a.z)>5&&!await p.evaluate("document.getElementById('map').classList.contains('big')"));
await p.tap('#tfly');await step(2);const u=await box('#tup');await touch('touchStart',[[...u,1]]);a=await me();await step(20);m=await me();await touch('touchEnd',[]);ok('uçma/yükselme',m.y>a.y+5);await p.evaluate('__dbg.me.pitch=.35;__dbg.frame()');await p.screenshot({path:ROOT+'/build/mobil-'+ad+'-4.png'});await p.tap('#tfly');await step(2);ok('inme',(await me()).y<.5);
if(err.length){bad++;console.log(err)}await x.close()}
await b.close();process.exit(bad?1:0)})();
