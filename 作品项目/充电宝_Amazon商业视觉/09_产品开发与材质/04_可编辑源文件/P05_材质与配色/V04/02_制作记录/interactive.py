from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]; old=P.parent/'V02'
head=(old/'P05_V02_Compare.html').read_text(encoding='utf8').split('</style>')[0].replace('V02 · 柔雾缎面','V04 · 石墨黑整合对比')
sets=[]
for k,title in enumerate(['握持面','曲面','磁吸面','支架','侧屏','接头'],1):
    f=next((P/'01_材质渲染').glob(f'{k:02d}_*.png'));fn=f.relative_to(P).as_posix()
    opts=[['V02 · 柔雾缎面','../V02/'+fn],['V04 · CBCA 整合',fn]]
    for i,tag in {1:[(3,'C 外壳')],2:[(9,'C 曲面')],3:[(13,'银灰细环'),(14,'深灰细环')],6:[(17,'增强编织')]}.get(k,[]):
        alt=next((P.parent/'V03'/'01_材质渲染').glob(f'{i:02d}_*.png'));opts.append([f'V03 · {tag}','../V03/'+alt.relative_to(P.parent/'V03').as_posix()])
    for _,p in opts:assert (P/p).exists()
    sets.append([title,opts,[2 if k==6 else 0,1]])
template='''
main{width:min(95vw,calc((100svh - 162px) * 1.111),1200px);min-width:min(95vw,520px);padding:15px 0}header{flex-wrap:wrap}nav{flex-wrap:wrap}button{padding:6px 10px}nav{gap:5px;justify-content:center}footer{margin:0 0 10px}select{font:inherit;min-width:0;max-width:48%;padding:9px 4px;background:transparent;color:#19232c;border:0;border-bottom:1px solid #93999d;cursor:pointer}#swap{border:0;padding:4px;font-size:20px}#hint{display:flex;justify-content:space-between;gap:10px}a{color:inherit;white-space:nowrap}@media(max-width:600px){header{justify-content:center}h1{width:100%;text-align:center}select{font-size:12px;max-width:44%}#hint{font-size:12px}}
</style><main><header><h1><i>P05</i>石墨黑 / V04</h1><nav aria-label="选择机位"></nav></header>
<footer><select aria-label="左侧样片"></select><button id="swap" aria-label="互换左右">⇄</button><select aria-label="右侧样片"></select></footer>
<figure><img id="right" alt="右侧样片"><img id="left" alt="左侧样片"><span id="divider"></span><input type="range" min="0" max="100" step="0.1" value="50" aria-label="左侧显示比例"></figure>
<p id="hint"><a target="_blank" rel="noopener">左图原片</a><span>拖动比较 · 双击居中</span><a target="_blank" rel="noopener">右图原片</a></p></main>
<script>
const data=DATASET,q=s=>document.querySelector(s),selects=[...document.querySelectorAll('select')],slider=q('input'),anchors=document.querySelectorAll('a');
function paint(){selects.forEach((s,j)=>{const im=q(j?'#right':'#left'); im.alt=s.selectedOptions[0].text;im.src=anchors[j].href=s.value;});}
function show(i){const [,opts,d]=data[i];selects.forEach((s,j)=>{s.replaceChildren(...opts.map(([t,f])=>new Option(t,f)));s.selectedIndex=d[j];s.onchange=paint});document.querySelectorAll('nav button').forEach((b,k)=>b.setAttribute('aria-pressed',k===i));paint()}
data.forEach(([name],i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>show(i);q('nav').append(b)});
q('#swap').onclick=()=>{const [a,b]=selects;[a.value,b.value]=[b.value,a.value];paint()};
slider.oninput=()=>q('figure').style.setProperty('--x',slider.value+'%');q('figure').ondblclick=()=>{slider.value=50;slider.oninput()};show(0);
</script></html>'''
(P/'P05_V04_Compare.html').write_text(head+template.replace('DATASET',json.dumps(sets,ensure_ascii=False)),encoding='utf8')
