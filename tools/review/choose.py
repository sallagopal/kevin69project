#!/usr/bin/env python3
"""صفحهٔ انتخاب نکته‌ها با دکمهٔ ✓ و ✗ و «کپی تصمیم‌ها» (همان شکلی که Salla برای ارتوپدی دید). خروجیِ کپی را edit.py pick می‌خواند. هر نکته دکمهٔ «ویرایش» دارد (خواستهٔ او) و متن ویرایش‌شده ته متن کپی می‌آید.
  python3 tools/review/choose.py REVIEW.json OUT/index.html
REVIEW.json: {"title":"عنوان صفحه","label":"تصمیم‌های رمز … (نسخهٔ ۲)","key":"کلید ذخیرهٔ تازه مثل ortho-review-2","base":تعداد خونه‌های فعلی صف,
  "secs":[["کلید","اسم تب","یک خط توضیح"],…],
  "items":[{"id":"م1","sec":"کلید تب","group":"فصل ۱۷، …","topic":"مبحث","q":"سؤال","text":"جواب، جملهٔ کامل","note":"دلیل کوتاه","src":"","pre":1}]}
کلید اختیاری "applied": ["ن2",…] شناسهٔ نکته‌هایی که ویرایش خودش در متن صفحه اعمال شد (ویرایش ذخیره‌شدهٔ گوشی‌اش برای همان‌ها یک بار پاک می‌شود؛ انتخاب‌ها می‌مانند).
هر مورد فقط یک نکته است (خواستهٔ Salla، ۲۰۲۶/۱۲/۲۵؛ tools/triage.md، «قاعده‌های ثابت صفحهٔ انتخاب»): نکتهٔ چندتکه قبل از آمدن به این فایل شکسته شود.
متن کپیِ بلندتر از `limit` نویسه (پیش‌فرض ۹۰۰۰) خودش چند بخش می‌شود و هر بخش جدا کپی و در پیام جدا فرستاده می‌شود؛ edit.py pick بخش‌ها را سر هم می‌کند.
شناسهٔ نکتهٔ تازه با «ن» یا «م» شروع می‌شود و شناسهٔ خونهٔ صف مثل «3 پ» است. مورد‌ها به ترتیب فصل در فهرست بیایند."""
import json,re,html,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(sys.argv[1],encoding='utf8')); I=D['items']; ids=[r['id'] for r in I]
assert len(ids)==len(set(ids)),'شناسهٔ تکراری'; assert all(r['q'] and r['text'] and r['sec'] in {s[0] for s in D['secs']} for r in I)
S=[s for s in D['secs'] if any(r['sec']==s[0] for r in I)]
fa=lambda s:str(s).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
e=lambda s:re.sub(r"[A-Za-z][A-Za-z0-9 .\-']*[A-Za-z0-9]|[A-Z]",lambda m:'<bdi dir="ltr">'+m[0]+'</bdi>',html.escape(s,quote=False))
def sec(k):
    L=[r for r in I if r['sec']==k]; o=''
    for gi,g in enumerate(dict.fromkeys(r['group'] for r in L)):
        R=[r for r in L if r['group']==g]; b=''
        for t in dict.fromkeys(r['topic'] for r in R):
            b+=f'<h3>{e(t)}</h3>'+''.join(f'<div class="n" data-i="{r["id"]}" data-p="{r["pre"]}"><p><b>{e(r["q"])}</b><br>{e(r["text"])}</p><small>{e(" · ".join(x for x in (r.get("note"),r.get("src")) if x))}</small><div class="act"></div><span><button class="y" aria-label="بیاد" type="button">✓</button><button class="x" aria-label="نیاد" type="button">✗</button></span></div>' for r in R if r['topic']==t)
        o+=f'<details{" open" if gi==0 else ""}><summary><span>{e(g)}</span><i></i></summary>{b}</details>'
    return o
nav=''.join(f'<button type="button" data-s="{s[0]}" aria-pressed="{"false" if j else "true"}"><b>{fa(sum(r["sec"]==s[0] for r in I))}</b>{s[1]}</button>' for j,s in enumerate(S))
body=''.join(f'<section id="{s[0]}"{" hidden" if j else ""}><p>{s[2]}</p>{sec(s[0])}{f'<button type="button" class="nx" data-s="{S[j+1][0]}">{S[j+1][1]} ←</button>' if j+1<len(S) else ""}</section>' for j,s in enumerate(S))
JS=r'''{const N=[...document.querySelectorAll('.n')],K='__KEY__',fa=n=>String(n).replace(/\d/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d]),$=i=>document.getElementById(i),get=k=>{try{return JSON.parse(localStorage.getItem(k))||{}}catch{return{}}},put=(k,o)=>{try{localStorage.setItem(k,JSON.stringify(o))}catch{}},one=s=>s.replace(/\s*\n\s*/g,' ').trim(),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
let D=get(K),E=get(K+'-edit');/* ویرایش‌هایی که در متن خود صفحه نشسته‌اند یک بار پاک می‌شوند */{const A=__APPLIED__;if(A.length&&get(K+'-applied').a!=A.join()){for(const i of A)delete E[i];put(K+'-edit',E);put(K+'-applied',{a:A.join()})}}/* E: متن‌هایی که خودش ویرایش کرده {شناسه: [سؤال، جواب]} */
const val=n=>D[n.dataset.i]??+n.dataset.p,O=new Map(N.map(n=>{const p=n.querySelector('p'),q=p.querySelector('b').textContent;return[n,[q,p.textContent.slice(q.length)]]}));
const tx=n=>{const o=O.get(n),e=E[n.dataset.i];return e?[one(e[0])||o[0],one(e[1])||o[1]]:o},mine=n=>{const a=tx(n),o=O.get(n);return a[0]!==o[0]||a[1]!==o[1]};
const rich=(p,s)=>{let i=0;for(const m of s.matchAll(/[A-Za-z][A-Za-z0-9 .\-']*[A-Za-z0-9]|[A-Z]/g)){p.append(s.slice(i,m.index));const b=el('bdi','',m[0]);b.dir='ltr';p.append(b);i=m.index+m[0].length}p.append(s.slice(i))};
const stale=()=>{$('out-text').hidden=true;$('pt').hidden=true;$('cp').textContent='کپی تصمیم‌ها'};
const draw=()=>{let y=0,c=0,m=0;for(const n of N){const v=val(n),ch=v!=n.dataset.p;n.classList.toggle('on',!!v);n.classList.toggle('ch',ch);n.querySelector('.y').setAttribute('aria-pressed',!!v);n.querySelector('.x').setAttribute('aria-pressed',!v);y+=v;c+=ch;m+=mine(n)}
for(const d of document.querySelectorAll('details')){const a=d.querySelectorAll('.n');d.querySelector('i').textContent=fa(d.querySelectorAll('.n.on').length)+' ✓ از '+fa(a.length)}
$('st').textContent=fa(y+__BASE__)+' نکته رمز می‌شه، '+(c||m?[c&&fa(c)+' تغییر',m&&fa(m)+' ویرایش'].filter(Boolean).join(' و '):'هنوز تغییری ندادی')};
const set=(n,v)=>{if(v==n.dataset.p)delete D[n.dataset.i];else D[n.dataset.i]=v;put(K,D)};
const btn=(s,f)=>{const b=el('button','ed',s);b.type='button';b.onclick=f;return b};
const show=n=>{const p=n.querySelector('p'),a=n.querySelector('.act'),[q,t]=tx(n),b=el('b');p.textContent='';rich(b,q);p.append(b,el('br'));rich(p,t);a.textContent='';a.append(btn('ویرایش',()=>edit(n)));if(mine(n))a.append(btn('متن اول',()=>undo(n)),el('em','','ویرایش شد'))};
const undo=n=>{delete E[n.dataset.i];put(K+'-edit',E);stale();show(n);draw()};
const edit=n=>{const p=n.querySelector('p'),a=n.querySelector('.act'),v=[...tx(n)];p.textContent='';n.classList.add('edit');const T=v.map((s,j)=>{const l=el('label','',j?'جواب':'سؤال'),o=el('textarea','box');o.dir='rtl';o.rows=1;o.value=s;o.oninput=()=>{E[n.dataset.i]=T.map(x=>x.value);if(!mine(n))delete E[n.dataset.i];else if(!val(n))set(n,1);put(K+'-edit',E);fit(o);stale();draw()};l.append(o);p.append(l);return o});
const fit=o=>{o.style.height='auto';o.style.height=o.scrollHeight+2+'px'},end=f=>()=>{n.classList.remove('edit');f(n);n.querySelector('.ed').focus({preventScroll:true})};T.forEach(fit);a.textContent='';a.append(btn('تمام',end(show)),btn('متن اول',end(undo)));T[1].focus()};
const text=()=>{const a=[],b=[],m=[];for(const n of N){const v=val(n),i=n.dataset.i;if(v!=n.dataset.p)(v?a:b).push(i);if(v&&mine(n)){const[q,t]=tx(n);m.push('- '+i+': '+q+' ⟵ '+t)}}return'__LABEL__\nبیاد: '+(a.join('، ')||'هیچ')+'\nنیاد: '+(b.join('، ')||'هیچ')+'\nبقیه طبق پیشنهاد خودت.'+(m.length?'\n\nویرایش خودم (متن من جای متن قبلی بشینه):\n'+m.join('\n'):'')};
document.querySelector('main').addEventListener('click',ev=>{const b=ev.target.closest('.y,.x');if(!b)return;set(b.closest('.n'),b.className=='y'?1:0);stale();draw()});
/* تب آخری که باز بوده یادش می‌مونه تا دفعهٔ بعد از همون فصل ادامه بده */
const tabs=[...document.querySelectorAll('nav button')],go=s=>{for(const x of tabs){const o=x.dataset.s==s;x.setAttribute('aria-pressed',o);$(x.dataset.s).hidden=!o;if(o)x.scrollIntoView({block:'nearest',inline:'center'})}put(K+'-tab',{s});scrollTo(0,0)};
for(const b of document.querySelectorAll('nav button,.nx'))b.addEventListener('click',()=>go(b.dataset.s));{const s=get(K+'-tab').s;if(tabs.some(x=>x.dataset.s==s))go(s)}
/* متن بلند (ویرایش زیاد) توی یک پیام جا نمی‌شه: خط‌به‌خط به چند بخش می‌شکنه و هر بخش با یک خط نشونه «〔… — بخش k از n〕» جدا کپی می‌شه. edit.py pick خط‌های نشونه رو برمی‌داره و بخش‌ها رو سر هم می‌کنه. */
const LIM=__LIM__,copy=async(s,b,ok)=>{const t=$('out-text');t.value=s;try{await navigator.clipboard.writeText(s);t.hidden=true;b.textContent=ok}catch{t.hidden=false;t.focus();t.select();b.textContent='متن رو کپی کن'}};
const cut=s=>{const P=[[]];let n=0;for(const l of s.split('\n')){if(n+l.length>LIM&&P.at(-1).length){P.push([]);n=0}P.at(-1).push(l);n+=l.length+1}return P.map(p=>p.join('\n'))};
$('cp').addEventListener('click',()=>{const s=text(),box=$('pt');if(s.length<=LIM){box.hidden=true;return copy(s,$('cp'),'کپی شد')}const P=cut(s);box.textContent='';box.hidden=false;$('out-text').hidden=true;box.append(el('p','','متن بلنده و '+fa(P.length)+' بخش شد. هر بخش رو جدا کپی کن و توی یک پیام جدا بفرست.'));P.forEach((p,i)=>{const lab='بخش '+fa(i+1)+' از '+fa(P.length),b=el('button','pb',lab);b.type='button';b.onclick=()=>copy('〔__LABEL__ — '+lab+'〕\n'+p,b,lab+' ✓');box.append(b)});$('cp').textContent='بخش‌ها پایین'});N.forEach(show);draw()}'''
for a,b in (('__LIM__',str(D.get('limit',9000))),('__KEY__',D['key']),('__BASE__',str(D.get('base',0))),('__LABEL__',D['label']),('__APPLIED__',json.dumps(D.get('applied',[]),ensure_ascii=False))): JS=JS.replace(a,b)
# بیشتر از ۶ تب (مثلاً هر فصل یک تب): ردیف تب‌ها کشویی می‌شود
MANY='nav div{display:flex;overflow-x:auto;scrollbar-width:none;overscroll-behavior-x:contain}nav button{flex:0 0 78px}'
H=f'''<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{D['title']}</title>
<meta name="claude:search" content="{D['title']}: صفحهٔ انتخاب نکته‌ها قبل از رمزسازی، با دکمهٔ بیاد و نیاد و کپی تصمیم‌ها.">
<style>{open(os.path.join(HERE,'..','rambook-fonts.css'),encoding='utf8').read()}
*{{box-sizing:border-box;min-width:0}}:root{{color-scheme:dark}}body{{margin:0;background:#10231f;color:#eef3ef;font:400 16px/1.9 'Estedad';overflow-x:clip}}button{{font:inherit;color:inherit;border:0;cursor:pointer}}:focus-visible{{outline:2px solid #ffd36b;outline-offset:2px}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
header,main{{max-width:760px;margin:auto;padding:0 16px}}header{{padding-top:26px}}h1{{font-weight:900;font-size:30px;line-height:1.3;margin:0 0 8px}}header p{{margin:0 0 10px;color:#c2d3cb}}
nav{{position:sticky;top:0;z-index:2;background:#10231f;padding:10px 0;margin:8px auto 0}}nav div{{max-width:760px;margin:auto;padding:0 16px;display:grid;grid-template-columns:repeat({len(S)},1fr);gap:8px}}nav button{{background:#1b3a33;border-radius:12px;padding:7px 4px;min-height:52px;font-weight:700;font-size:14px;line-height:1.5}}{MANY if len(S)>6 else ""}.nx{{display:block;margin:22px auto 0;background:#1b3a33;border-radius:12px;padding:0 22px;min-height:48px;font-weight:700;color:#ffd36b}}nav b{{display:block;font-weight:900;font-size:18px}}nav [aria-pressed=true]{{background:#f4e3b2;color:#1b2a1f}}
section[hidden]{{display:none}}section>p{{color:#c2d3cb;margin:10px 0 14px}}details{{margin:0 0 10px}}summary{{list-style:none;cursor:pointer;background:#1b3a33;border-radius:12px;padding:11px 15px;font-weight:700;display:flex;justify-content:space-between;gap:12px;align-items:center}}summary::-webkit-details-marker{{display:none}}i{{font-style:normal;font-weight:500;font-size:14px;color:#ffd36b;white-space:nowrap}}
h3{{font-weight:900;font-size:17px;color:#ffd36b;margin:22px 4px 2px}}.n{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:12px 4px;border-bottom:1px solid #26493f}}.n p{{margin:0;grid-row:1}}.n b{{font-weight:700}}.n small{{grid-column:1/-1;color:#a3bab0;font-size:13px;line-height:1.7}}.n span{{grid-column:2;grid-row:1;display:flex;gap:6px;align-self:start}}.n button{{width:40px;height:40px;border-radius:10px;background:#1b3a33;color:#8fa99e;font-weight:700;font-size:17px}}
.n.on .y{{background:#7fd6a4;color:#0c241a}}.n:not(.on) .x{{background:#f08f7d;color:#2b0f0a}}.n:not(.on) p{{opacity:.62}}.act{{grid-column:1/-1;display:flex;align-items:center;gap:20px}}.n .ed{{width:auto;height:44px;background:none;color:#ffd36b;font-size:14px;padding:0 2px}}.act em{{font-style:normal;font-size:14px;color:#7fd6a4}}.n.edit p{{grid-column:1/-1;grid-row:2;opacity:1!important}}.n.edit>span{{grid-row:1}}.n label{{display:block;font-size:14px;color:#c2d3cb;margin-top:6px}}.box{{margin:2px 0 0;max-width:none;height:auto;min-height:48px;resize:none;overflow:hidden;border-color:#ffd36b}}.n.ch{{background:#17332c;box-shadow:0 0 0 6px #17332c}}
footer{{position:sticky;bottom:0;background:#0b1a17;padding:10px 16px calc(10px + env(safe-area-inset-bottom));margin-top:26px}}footer div{{max-width:728px;margin:auto;display:flex;justify-content:space-between;align-items:center;gap:12px}}footer span{{font-size:14px;line-height:1.6}}#cp{{background:#ffd36b;color:#22190a;font-weight:900;border-radius:12px;padding:0 18px;min-height:46px;white-space:nowrap}}textarea{{display:block;width:100%;max-width:728px;margin:10px auto 0;height:110px;background:#10231f;color:#eef3ef;border:1px solid #3a6156;border-radius:10px;padding:10px;font:400 16px/1.8 'Estedad'}}textarea[hidden]{{display:none}}#pt{{max-width:728px;margin:10px auto 0;display:flex;flex-wrap:wrap;gap:8px}}#pt[hidden]{{display:none}}#pt p{{flex-basis:100%;margin:0;font-size:14px;line-height:1.7}}.pb{{background:#ffd36b;color:#22190a;font-weight:700;border-radius:10px;padding:0 14px;min-height:44px}}
</style></head><body><header><h1>کدوم نکته‌ها رمز بشن؟</h1><p>پیشنهاد من از قبل انتخاب شده. ✓ یعنی توی رمزها بیاد و ✗ یعنی نیاد. فقط هر جا نظرت فرق داره عوضش کن. سؤال و جواب هر نکته رو هم با «ویرایش» می‌تونی کم و زیاد کنی. آخرش «کپی تصمیم‌ها» رو بزن و توی چت بفرست.</p></header>
<nav><div>{nav}</div></nav>
<main>{body}</main>
<footer><div><span id="st" role="status"></span><button id="cp" type="button">کپی تصمیم‌ها</button></div><div id="pt" hidden></div><textarea id="out-text" readonly hidden aria-label="متن تصمیم‌ها"></textarea></footer>
<script>{JS}</script></body></html>'''
os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])),exist_ok=True); open(sys.argv[2],'w',encoding='utf8').write(H); print(len(I),'نکته،',sum(r['pre'] for r in I),'پیشنهاد ✓')
