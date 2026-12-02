// Original procedural artwork. Run with `node render-moodboards.cjs` and sharp available.
const fs = require('node:fs');
const path = require('node:path');
const sharp = require('sharp');
const W=1440,H=900;
const BLUE='#639FFF', PINK='#F76EA9';
const rect=(x,y,w,h,f,o=1)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" opacity="${o}"/>`;
const ln=(d,c='#687081',o=.42,w=1)=>`<path d="${d}" fill="none" stroke="${c}" opacity="${o}" stroke-width="${w}"/>`;
const svg=(w,h,v)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${v}</svg>`;
function rand(seed){return ()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;};}
function screen(seed, density){
  const r=rand(seed); let light='', dark='';
  for(let i=0;i<density;i++){
    const x=Math.floor(r()*W),y=Math.floor(r()*H),d=r()<.1?2:1;
    if(r()<.53) light+=`M${x} ${y}h${d}v1h-${d}z`;
    else dark+=`M${x} ${y}h${d}v1h-${d}z`;
  }
  return `<g shape-rendering="crispEdges"><path d="${light}" fill="#A9BCD8" opacity=".075"/><path d="${dark}" fill="#00030B" opacity=".28"/></g>`;
}
function surface(seed, base, halo, cx,cy, density=8300){
  return `<defs><radialGradient id="surface" cx="${cx}%" cy="${cy}%" r="76%"><stop stop-color="${halo}"/><stop offset="1" stop-color="${base}"/></radialGradient></defs>`+rect(0,0,W,H,'url(#surface)')+screen(seed,density);
}
function grid(x,y,w,h,step, color,opacity,every=5){
 let out='',major='';
 for(let i=0;i<=Math.floor(w/step);i++){const line=`M${x+i*step+.5} ${y}v${h}`;if(i%every===0)major+=line;else out+=line;}
 for(let i=0;i<=Math.floor(h/step);i++){const line=`M${x} ${y+i*step+.5}h${w}`;if(i%every===0)major+=line;else out+=line;}
 return ln(out,color,opacity)+ln(major,color,opacity*1.65);
}
function ticks(x,y,n,step,vertical=false){
 let out='';for(let i=0;i<n;i++){const d=i%5===0?12:i%5===2?6:4;out+=vertical?`M${x} ${y+i*step+.5}h${d}`:`M${x+i*step+.5} ${y}v${d}`;}
 return ln(out,'#8F98AA',.38);
}
const cross=(x,y,n,c='#A2AABD',a=.6)=>ln(`M${x-n} ${y+.5}h${n*2}M${x+.5} ${y-n}v${n*2}`,c,a);
function editNode(x,y,c,opts={}){
  const {size=13,left=102,right=107,up=46,down=25,selected=true}=opts;
  return ln(`M${x-left+.5} ${y+.5}H${x+right+.5}M${x+.5} ${y-up}V${y+down}`,c,.61)+
  `<g fill="#20242B" stroke="${c}" stroke-opacity=".86"><rect x="${x-left-3.5}" y="${y-3.5}" width="8" height="8"/><rect x="${x+right-3.5}" y="${y-3.5}" width="8" height="8"/></g>`+
  `<rect x="${x-size/2}" y="${y-size/2}" width="${size}" height="${size}" fill="#20242B" stroke="${selected?'#FFD6EA':c}" stroke-width="1.5"/>`+rect(x-2,y-2,4,4,c);
}
function points(segs,widths){
 let p=[];
 for(let k=0;k<segs.length;k++){
   const b=segs[k];
   for(let j=0;j<=102;j++){
     const t=j/102,a=1-t,w=[a*a*a,3*a*a*t,3*a*t*t,t*t*t];
     p.push({x:b.reduce((n,z,i)=>n+z[0]*w[i],0),y:b.reduce((n,z,i)=>n+z[1]*w[i],0),r:widths[k]+(widths[k+1]-widths[k])*t,k,t});
   }
 }
 return p;
}
function pixelRoute({segments,widths,step,range,section,macro=false,seed=13}){
 const samples=points(segments,widths), r=rand(seed);
 const [x0,y0,x1,y1]=range;let out='';
 const shades={b:[BLUE,'#5C94EF','#78AFFF','#6CA5FA','#558BE8'],p:[PINK,'#EE62A0','#FF87BB','#F571AE','#DC5792']};
 for(let y=y0;y<y1;y+=step)for(let x=x0;x<x1;x+=step){
   let best=Infinity,pt;
   for(const q of samples){const d=(q.x-x-step/2)**2+(q.y-y-step/2)**2;if(d<best){best=d;pt=q;}}
   if(!pt||best>pt.r*pt.r)continue;
   const rose=section(pt), group=rose?'p':'b';
   if(!macro){out+=rect(x,y,step,step,shades[group][0]);continue;}
   const tone=0|r()*5;
   out+=rect(x,y,step,step,shades[group][tone]);
   out+=rect(x+1,y+1,step-2,step-2,'#141927',.1);
   for(let i=0;i<5;i++){
     out+=rect(x+2+i*4,y+2,1.5,step-4,rose?'#FFDBED':'#C8DDFF',.11+(i%2)*.05);
     out+=rect(x+4+i*4,y+2,1,step-4,'#151B27',.17);
   }
   out+=rect(x+1,y+step-2,step-2,1,'#101529',.42);
   out+=rect(x+1,y+1,step-2,1,'#F4F2FF',.2);
 }
 return `<g shape-rendering="crispEdges">${out}</g>`;
}
const scenes=[
  // 01: Quiet working surface. Show the turn at right, let its continuation leave the view.
  ()=>{
    const guides=ln('M0 264.5H1440M0 653.5H1440M226.5 0V900M1064.5 0V900','#747C8C',.22)+ln('M0 500.5H1440M685.5 264V900','#545D70',.25)+ln('M0 769.5H1440M1224.5 0V264','#5E6473',.16);
    const br=ln('M0 160.5H226.5V0M1440 774.5H1338.5V900','#9BA3AF',.28);
    const curve=pixelRoute({segments:[[[806,624],[954,624],[944,486],[1064,474]],[[1064,474],[1208,460],[1219,542],[1464,546]]],widths:[6,15,13],step:6,range:[798,426,1446,636],section:p=>(p.k===0&&p.t>.84)||(p.k===1&&p.t<.25)});
    return surface(354,'#13151A','#22262E',74,54)+guides+br+ticks(227,265,24,11)+ticks(1065,188,7,12,true)+cross(226,264,8)+cross(685,653,5)+cross(1064,264,5)+ln('M806.5 624.5h31v30','#8C99B2',.26)+curve+editNode(1064,474,'#EB8EBE',{size:12,left:111,right:125,up:71,down:59})+rect(804,622,4,4,'#91B6F1',.86);
  },
  // 02: One hard color cut, now expressed as a magnified electronic pixel structure.
  ()=>{
    const wash=grid(-12,-12,1464,924,24,'#758198',.245,5)+grid(708,48,480,192,6,'#7385A1',.095,4);
    const curves=pixelRoute({segments:[[[-44,810],[190,805],[376,891],[610,597]],[[610,597],[806,351],[829,300],[1014,304]],[[1014,304],[1215,308],[1190,413],[1490,455]]],widths:[69,86,82,78],step:24,range:[-24,168,1464,912],section:p=>(p.k===1&&p.t>.64)||(p.k===2&&p.t<.42),macro:true,seed:701});
    const overlay=ln('M0 132.5H684V0M0 228.5H1440M1032.5 0V900M0 744.5H1440','#93A0B6',.34);
    const locate=ln('M744 178h58m-58 0v58m468-58h-58m58 0v58M744 475v-58m0 58h58m410 0v-58m0 58h-58','#F2ADCF',.74,1.2);
    return surface(908,'#151820','#222631',56,42,9900)+wash+overlay+curves+locate+editNode(1014,304,'#FF9ACB',{size:25,left:150,right:146,up:97,down:93})+ticks(744,178,21,22)+cross(684,132,9)+ticks(48,228,20,24);
  },
  // 03: Continuous flat coordinates with incomplete artboard edges, never a multi-project thumbnail grid.
  ()=>{
    const limits=rect(-145,-112,501,606,'#222730',.36)+rect(532,143,1020,830,'#262B35',.7)+rect(533,144,1019,829,'#151922',.20)+rect(0,721,425,338,'#252A34',.28);
    const g=ln('M356.5 0V494.5H0M532.5 900V143.5H1440M0 721.5H425.5V900','#77849A',.55)+ln('M360.5 0V498.5H0M537.5 900V148.5H1440M0 725.5H421.5V900','#4F596D',.39);
    const internal=ln('M0 343.5H1440M0 614.5H1440M774.5 0V900M1319.5 0V900','#7D8AA1',.19)+ln('M1014.5 143.5V900M532.5 775.5H1440','#7D8AA1',.15);
    const route=pixelRoute({segments:[[[1029,592],[1110,585],[1175,474],[1247,477]],[[1247,477],[1312,480],[1365,540],[1452,526]]],widths:[8,14,11],step:7,range:[1008,432,1456,616],section:p=>(p.k===0&&p.t>.75)||(p.k===1&&p.t<.15)});
    return surface(72,'#12151B','#212733',72,57)+limits+g+internal+ticks(535,143,37,19)+ticks(532,159,31,17,true)+ticks(47,721,17,16)+cross(532,143,11)+cross(356,343,6)+cross(425,721,6)+cross(774,614,7)+route+editNode(1247,477,'#ED9AC4',{size:12,left:75,right:102,up:55,down:42});
  }
];
const layouts=[
  {name:'working-surface',title:'The working surface',focus:'SPACE / LOW CONTRAST', big:[742,326,698,450], a:[196,219,287,102], b:[990,426,256,91], labels:['01 / EDIT IN PROGRESS','02 / SOFT GUIDE','03 / ACTIVE ANCHOR']},
  {name:'pixel-closeup',title:'The pixel close-up',focus:'MATERIAL / LOCAL SCALE', big:[310,224,900,580], a:[534,523,238,85], b:[750,285,285,118], labels:['01 / DIGITAL GRAIN','02 / SUBPIXEL DETAIL','03 / THE COLOR CUT']},
  {name:'open-plane',title:'The open plane',focus:'EXTENT / PARTIAL EDGES', big:[320,88,1023,660], a:[28,623,385,137], b:[1080,433,332,118], labels:['01 / ARTBOARD INTERSECTION','02 / EDGE CONTINUATION','03 / LOCAL EDIT']}
];
function label(x,y,t,{size=14,fill='#424850',anchor='start',ls=1.4,f='monospace',bold=400}={}){
 return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${f}" font-weight="${bold}" fill="${fill}" font-size="${size}" letter-spacing="${ls}">${t}</text>`;
}
function collageBase(m,n){
 return svg(1600,1000,rect(0,0,1600,1000,'#E0E1E2')+ln('M64 100.5H1536M64 835.5H1536M1018.5 160V806','#414650',.35)+
 label(64,65,'FIELD NOTES / VISUAL MOODBOARD')+label(1536,65,`0${n} / 03`,{anchor:'end'})+
 label(64,156,m.title,{size:44,ls:-1.25,f:'Arial, sans-serif',bold:700,fill:'#1C2027'})+label(1536,151,m.focus,{anchor:'end'})+
 label(64,801,m.labels[0])+label(1056,470,m.labels[1])+label(1056,759,m.labels[2])+
 label(64,900,'PROJECT A / FLAT UNIVERSE')+label(1536,900,'DETAIL STUDY / V01',{anchor:'end'}));
}
const crop=async (input,box,w,h)=>sharp(input).extract({left:box[0],top:box[1],width:box[2],height:box[3]}).resize(w,h,{fit:'cover',kernel:sharp.kernel.lanczos3}).png().toBuffer();
async function main(){
 const previews=[];
 for(let i=0;i<scenes.length;i++){
   const meta=layouts[i], n=i+1, prefix=`0${n}-${meta.name}`;
   const source=await sharp(Buffer.from(svg(W,H,scenes[i]()))).png().toBuffer();
   const full=path.join(__dirname,`${prefix}-immersive.jpg`);
   await sharp(source).jpeg({quality:94,chromaSubsampling:'4:4:4',mozjpeg:true}).toFile(full);
   const collage=path.join(__dirname,`${prefix}-details.jpg`);
   const [big,a,b]=await Promise.all([crop(source,meta.big,915,590),crop(source,meta.a,480,218),crop(source,meta.b,480,218)]);
   await sharp(Buffer.from(collageBase(meta,n))).composite([{input:big,left:64,top:177},{input:a,left:1056,top:177},{input:b,left:1056,top:492}]).jpeg({quality:93,chromaSubsampling:'4:4:4',mozjpeg:true}).toFile(collage);
   previews.push(full,collage);
 }
 if(process.env.MIGO_MOOD_PREVIEW){
  const thumbs=await Promise.all(previews.map(p=>sharp(p).resize(560,350).toBuffer()));
  await sharp({create:{width:1168,height:1114,channels:3,background:'#0C0D10'}}).composite(thumbs.map((input,i)=>({input,left:16+i%2*576,top:16+Math.floor(i/2)*366}))).jpeg({quality:90}).toFile(process.env.MIGO_MOOD_PREVIEW);
 }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
