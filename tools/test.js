// Başsız tarayıcıda açar, ekran görüntüsü alır: npm i && npx playwright install chromium && npm test
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1280,height:720}});p.setDefaultTimeout(400000);const err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&err.push(m.text()));
await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>r.fulfill({body:fs.readFileSync(path.join(ROOT,'node_modules/three',r.request().url().split('three@0.160.0/')[1])),contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}}));
await p.goto('file://'+ROOT+'/dist/index.html');await p.waitForFunction('window.__dbg');await p.evaluate('__dbg.stop();__dbg.go()');
const shot=async(n,js)=>{if(js)await p.evaluate(js);await p.evaluate('__dbg.frame();__dbg.frame()');await p.screenshot({path:path.join(ROOT,'build',n)})};
await shot('sokak.png');await shot('gece.png','__dbg.time(20.5)');await shot('kusbakisi.png','__dbg.time(16);__dbg.fly();__dbg.me.y=120;__dbg.me.pitch=.75;__dbg.me.yaw=0;__dbg.me.x=__dbg.M.C[0];__dbg.me.z=__dbg.M.C[1]+200');
console.log(err.length?err:'Hata yok. Görüntüler: build/');await b.close();process.exit(err.length?1:0)})();
