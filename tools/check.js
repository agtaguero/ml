// 用法：node tools/check.js <输出目录>；截图写到 <输出目录>/hi-<模型>.png
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();const R=process.argv[2];
for(const n of fs.readdirSync(R)){const f=path.join(R,n,'架构图.svg');if(!fs.existsSync(f))continue;

const p=await b.newPage({viewport:{width:1400,height:1200},deviceScaleFactor:2});await p.goto('file://'+f);
const out=await p.evaluate(()=>{const o=[];const W=+document.documentElement.getAttribute('width'),H=+document.documentElement.getAttribute('height');
const T=[...document.querySelectorAll('text')].map(t=>{const r=t.getBBox();return{s:t.textContent,x:r.x,y:r.y+r.height*.22,r:r.x+r.width,b:r.y+r.height*.80}});
const Rs=[...document.querySelectorAll('rect')].map(e=>({x:+e.getAttribute('x')||0,y:+e.getAttribute('y')||0,w:+e.getAttribute('width'),h:+e.getAttribute('height'),d:e.getAttribute('stroke-dasharray')})).filter(r=>r.w<W);
const S=[];for(const e of document.querySelectorAll('path')){if(e.closest('marker'))continue;const v=(e.getAttribute('d').match(/-?[\d.]+/g)||[]).map(Number);for(let i=0;i+3<v.length;i+=2)S.push([v[i],v[i+1],v[i+2],v[i+3]])}
T.forEach((a,i)=>{T.slice(i+1).forEach(c=>{if(Math.min(a.r,c.r)-Math.max(a.x,c.x)>1&&Math.min(a.b,c.b)-Math.max(a.y,c.y)>1)o.push(`字重叠 「${a.s}」×「${c.s}」`)});
 for(const s of S){for(let k=0;k<=60;k++){const X=s[0]+(s[2]-s[0])*k/60,Y=s[1]+(s[3]-s[1])*k/60;if(X>a.x-1&&X<a.r+1&&Y>a.y&&Y<a.b){o.push(`线穿字 「${a.s}」 (${s})`);break}}}
 for(const r of Rs){if(r.w<25||r.h<=27||r.d)continue;const inX=a.x>=r.x&&a.r<=r.x+r.w,inY=a.y>=r.y&&a.b<=r.y+r.h;const hit=a.r>r.x-1&&a.x<r.x+r.w+1&&a.b>r.y-2&&a.y<r.y+r.h+2;if(hit&&!(inX&&inY))o.push(`字压框边 「${a.s}」 框 ${r.x},${r.y},${r.w},${r.h}`)}
 const inn=Rs.filter(r=>r.w>25&&r.h>20&&(a.x+a.r)/2>r.x&&(a.x+a.r)/2<r.x+r.w&&(a.y+a.b)/2>r.y&&(a.y+a.b)/2<r.y+r.h).sort((p,q)=>p.w*p.h-q.w*q.h)[0];
 if(inn&&(a.x<inn.x+2||a.r>inn.x+inn.w-2||a.y<inn.y+1||a.b>inn.y+inn.h-1))o.push(`字超框 「${a.s}」 [${a.x|0},${a.r|0}] 框[${inn.x},${inn.x+inn.w}]`)});
const B=Rs.filter(r=>r.w>25&&r.h>20&&r.h!=27);B.forEach((a,i)=>B.slice(i+1).forEach(c=>{const ox=Math.min(a.x+a.w,c.x+c.w)-Math.max(a.x,c.x),oy=Math.min(a.y+a.h,c.y+c.h)-Math.max(a.y,c.y);
 const inA=(p,q)=>p.x>=q.x&&p.y>=q.y&&p.x+p.w<=q.x+q.w&&p.y+p.h<=q.y+q.h;if(ox>0&&oy>0&&!inA(a,c)&&!inA(c,a))o.push(`框相交 ${JSON.stringify(a)} ${JSON.stringify(c)}`)}));
for(const s of S)if(Math.abs(s[0]-s[2])>.1&&Math.abs(s[1]-s[3])>.1)o.push(`斜线 ${s}`);for(const s of S){const L=Math.hypot(s[0]-s[2],s[1]-s[3]);if(L>0&&L<4)o.push(`小折角 ${s}`)}
B.forEach((a,i)=>B.slice(i+1).forEach(c=>{if(a.h>130||c.h>130)return;const gx=Math.max(a.x,c.x)-Math.min(a.x+a.w,c.x+c.w),gy=Math.max(a.y,c.y)-Math.min(a.y+a.h,c.y+c.h);if((gx>=0&&gx<6&&gy<0)||(gy>=0&&gy<6&&gx<0))o.push(`框过近 ${a.x},${a.y} | ${c.x},${c.y} 间距 ${Math.max(gx,gy)}`)}));
// 线段穿过实心方框内部
for(const s of S)for(const r of B){if(r.d||r.h>130)continue;let c=0;for(let k=0;k<=200;k++){const X=s[0]+(s[2]-s[0])*k/200,Y=s[1]+(s[3]-s[1])*k/200;if(X>r.x+3&&X<r.x+r.w-3&&Y>r.y+3&&Y<r.y+r.h-3)c++}if(c>2)o.push(`线穿框 (${s}) 框 ${r.x},${r.y},${r.w},${r.h}`)}
return o});
const h=await p.evaluate(()=>+document.documentElement.getAttribute('height'));await p.setViewportSize({width:1400,height:Math.ceil(h)});await p.screenshot({path:path.join(R,`hi-${n}.png`)});
console.log('==',n,h);out.forEach(x=>console.log('  ',x));await p.close()}await b.close()})()
