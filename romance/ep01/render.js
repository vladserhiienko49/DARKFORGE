const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2],list=process.argv[3]?process.argv[3].split(',').map(t=>Math.round(t*24)):[...Array(1440).keys()];
const b=await chromium.launch();let n=0;
await Promise.all([...Array(4)].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
await p.goto('file://'+path.resolve(__dirname,'scene.html'));
while(n<list.length){const f=list[n++];fs.writeFileSync(`${out}/${String(f).padStart(5,'0')}.jpg`,Buffer.from(await p.evaluate(f=>render(f),f),'base64'))}}));
await b.close()})();
