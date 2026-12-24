/* رفتار مشترک همهٔ کتاب‌های جمع‌بندی: جلد، فهرست، جای مطالعه، هایلایت، خودت رو بسنج.
   ذخیره‌ها: ID-th تم، ID-ch و ID-lc فصل، ID-pN جای داخل فصل، ID:hl:N هایلایت‌های فصل، ID:hc رنگ، ID:hon روشن/خاموش، ID:qz:N جواب‌های «خودت رو بسنج» */
(function(){'use strict';
var D=document,H=D.documentElement,X=JSON.parse(D.getElementById('sx-data').textContent),K=X.id,CH=X.ch,cur=0;
function $(q,r){return (r||D).querySelector(q)}function $$(q,r){return [].slice.call((r||D).querySelectorAll(q))}
function g(k){try{return localStorage.getItem(K+k)}catch(e){return null}}function s(k,v){try{v==null?localStorage.removeItem(K+k):localStorage.setItem(K+k,v)}catch(e){}}
function j(k,d){try{var v=JSON.parse(g(k));return v==null?d:v}catch(e){return d}}
var fa=function(n){return String(n).replace(/\d/g,function(d){return '۰۱۲۳۴۵۶۷۸۹'[d]})},esc=function(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})},plain=function(t){return t.replace(/[\u200c\u200e\u200f\u2066-\u2069]*\s+[\u200c]*/g,' ').replace(/^[\s\u200c]+|[\s\u200c]+$/g,'')};
var cover=$('.sx-cover'),cont=$('.sx-ct'),main=$('main.sx-m'),dt=$('.sx-dt'),hb=$('.sx-hb'),toEl=$('.sx-to');
var A={};CH.forEach(function(c){A[c.n]=D.getElementById(X.p+c.n)});
function chOf(n){return CH.filter(function(c){return c.n===n})[0]}
var tt=0;function toast(t){toEl.textContent=t;toEl.hidden=false;clearTimeout(tt);tt=setTimeout(function(){toEl.hidden=true},1900)}
var CHEV='<svg class="sx-i" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>';

/* ---------- تم ---------- */
function theme(l){H.classList.toggle('light',l);H.classList.toggle('day',l);H.setAttribute('data-theme',l?'light':'dark');
  $('.sx-th').innerHTML=l?'<svg class="sx-i" viewBox="0 0 24 24"><path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5Z"/></svg>':'<svg class="sx-i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg>';
  $('.sx-th').setAttribute('aria-label',l?'حالت شب':'حالت روز')}
theme(g('-th')==='light');$('.sx-th').onclick=function(){var l=!H.classList.contains('light');theme(l);s('-th',l?'light':'dark')};

/* ---------- رفتن بین جلد و فصل‌ها، و یادداشت جای مطالعه ---------- */
var BL='li,p,tr,h2,h3,h4,.nd,.node,.ti,.warn,.warnline,.cards>div,.cd,figure,summary,.sx-h,.sx-qi',busy=0;
function jump(y){H.style.scrollBehavior='auto';scrollTo(0,Math.max(0,y));H.style.scrollBehavior=''}
function where(){if(!cur)return;var a=A[cur],b=$$(BL,a),i,r;for(i=0;i<b.length;i++){r=b[i].getBoundingClientRect();if(r.height&&r.bottom>6)return [i,Math.round(r.top)]}}
function back(n,p){var e=$$(BL,A[n])[p[0]];if(e&&e.getClientRects().length)jump(e.getBoundingClientRect().top+scrollY-p[1])}
function place(n){var p=(g('-p'+n)||'').split(',');if(p.length===2)back(n,[+p[0],+p[1]]);else jump(+g('-y'+n)||0)}
var keep=null,qt;
addEventListener('scroll',function(){clearTimeout(qt);var n=cur;qt=setTimeout(function(){if(n!==cur||!n||Date.now()<busy)return;keep=where();if(keep)s('-p'+n,keep.join())},220)},{passive:true});
var W=innerWidth;addEventListener('resize',function(){if(innerWidth===W)return;W=innerWidth;var n=cur,p=keep;if(!n||!p)return;busy=Date.now()+700;[0,120,350].forEach(function(t){setTimeout(function(){if(cur===n)back(n,p)},t)})});
function show(n,o){o=o||{};clearTimeout(qt);cur=A[n]?n:0;n=cur;cover.hidden=cont.hidden=!!n;main.hidden=!n;dt.hidden=!n||!hon;
  CH.forEach(function(c){A[c.n].hidden=c.n!==n});s('-ch',n);
  if(!n){go();opn.pg=0;list('pg');jump(0);return}
  s('-lc',n);keep=null;paint(n);quiz(n);
  if(o.top)jump(0);else if(!o.el)place(n);
  keep=where()}
function to(e,mid){if(!e)return;for(var d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;var r=e.getBoundingClientRect();jump(r.top+scrollY-(mid?Math.max(70,(innerHeight-r.height)/2):58))}
/* جلد ← فهرست خود کتاب ← درس‌ها. اگر قبلاً جایی خوانده، از روی جلد یک‌راست به همان‌جا هم می‌رود */
function toc(){cont.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'start'})}
function go(){var b=$('.sx-go'),l=chOf(+g('-lc'));b.hidden=!l;if(l)b.innerHTML='ادامه: '+l.t;b.onclick=function(){show(l.n)}}
$('.sx-gt').onclick=toc;$('.sx-art').addEventListener('click',toc);

/* ---------- فهرست و هایلایت‌ها: pg فهرست روی صفحهٔ دوم، toc کشوی چپ، hl کشوی راست ---------- */
var tab='toc',opn={toc:0,hl:0,pg:0},P={toc:$('.sx-dl .sx-pn'),hl:$('.sx-dg .sx-pn'),pg:$('.sx-cl')},BT={toc:$('.sx-tt1'),hl:$('.sx-tt2')},pane=P.toc,open_='';
function drawer(w){var was=open_;open_=w||'';H.classList.toggle('sx-on',!!w);H.classList.toggle('sx-ol',w==='toc');H.classList.toggle('sx-or',w==='hl');BT.toc.setAttribute('aria-expanded',w==='toc');BT.hl.setAttribute('aria-expanded',w==='hl');
  if(!w){if(was)BT[was].focus({preventScroll:true});return}opn[w]=cur;hideBar();list(w);var c=$('.sx-op',pane);pane.scrollTop=c?Math.max(0,c.offsetTop-pane.offsetTop-8):0}
BT.toc.onclick=function(){drawer(open_?'':'toc')};BT.hl.onclick=function(){drawer(open_?'':'hl')};$('.sx-sc').onclick=function(){drawer('')};
$('.sx-hm').onclick=function(){drawer('');show(0)};
D.addEventListener('keydown',function(e){if(e.key==='Escape'&&open_)drawer('')});
/* کشیدن کشو به سمت بیرون هم می‌بنددش */
$$('.sx-dr').forEach(function(d){var x,y;d.addEventListener('touchstart',function(e){x=e.touches[0].clientX;y=e.touches[0].clientY},{passive:true});
  d.addEventListener('touchend',function(e){var t=e.changedTouches[0],dx=t.clientX-x,dy=t.clientY-y;if(Math.abs(dx)>56&&Math.abs(dx)>1.6*Math.abs(dy)&&(open_==='toc')===(dx<0))drawer('')},{passive:true})});
function secNow(){var r=null;if(cur)chOf(cur).s.forEach(function(x){var e=D.getElementById(x[0]);if(e&&e.getBoundingClientRect().top<innerHeight*.4)r=x[0]});return r}
function rowHead(c,n){return '<button type="button" class="sx-cr" data-c="'+c.n+'" aria-expanded="'+(opn[tab]===c.n)+'"><i>'+c.l.replace(/،? بخش /,'-')+'</i><b>'+c.t+'</b><em>'+(tab==='hl'?fa(n):'')+'</em>'+CHEV+'</button>'}
function box(c,n,h){return '<div class="sx-c'+(/\D.*\d|[-،]/.test(c.l)?' sx-lb':'')+(opn[tab]===c.n?' sx-op':'')+'">'+rowHead(c,n)+h+'</div>'}
function list(w){tab=w;pane=P[w];
  if(w!=='hl'){var now=secNow();pane.innerHTML=CH.map(function(c){return box(c,c.s.length,'<ol class="sx-sl">'+c.s.map(function(x){return '<li><button type="button" data-n="'+c.n+'" data-s="'+x[0]+'"'+(c.n===cur&&x[0]===now?' aria-current="true"':'')+'>'+x[1]+'</button></li>'}).join('')+'</ol>')}).join('');return}
  var tot=0,h=CH.filter(function(c){return load(c.n).length}).map(function(c){var r=rows(c.n);tot+=r.length;return r.length?box(c,r.length,'<div class="sx-ls">'+rowsHtml(c.n,r)+'</div>'):''}).join('');$('.sx-dg .sx-hm i').textContent=tot?fa(tot):'';
  pane.innerHTML='<div class="sx-sw"><button type="button" class="sx-tg" aria-pressed="'+hon+'">هایلایت با انگشت</button>'+(h?'<span><button type="button" data-a="cp">کپی</button><button type="button" class="sx-dn" data-a="cl">پاک کردن همه</button></span>':'')+'</div>'+(h||'<p class="sx-he">هنوز چیزی هایلایت نکردی.<br>روی یک کلمه دو بار بزن، یا انگشتت رو از راست به چپ روی جمله بکش.<br>با هایلایت کردن اولِ الگوریتم یا جدول، خودش کامل میاد این‌جا.</p>');
  $$('.sx-at',pane).forEach(function(d){d.appendChild(ATT[+d.dataset.x])})}
['toc','hl','pg'].forEach(function(w){P[w].addEventListener('click',function(e){var b=e.target.closest('[data-c]'),x;
  if(b){var c=+b.dataset.c,y=b.getBoundingClientRect().top;opn[w]=opn[w]===c?0:c;list(w);b=$('[data-c="'+c+'"]',pane);y=b.getBoundingClientRect().top-y;if(w==='pg')jump(scrollY+y);else pane.scrollTop+=y;
    if(opn[w]){var r=b.parentNode.getBoundingClientRect(),d=Math.min(r.bottom-innerHeight+80,r.top-70);if(d>0)(w==='pg'?window:pane).scrollBy({top:d,behavior:'smooth'})}return}
  if((x=e.target.closest('[data-s]'))){drawer('');if(+x.dataset.n!==cur)show(+x.dataset.n,{el:1});to(D.getElementById(x.dataset.s));return}
  if((x=e.target.closest('[data-i]'))){drawer('');if(+x.dataset.n!==cur)show(+x.dataset.n,{el:1});var m=$('mark.sx-hl[data-i="'+x.dataset.i+'"]',A[cur]);to(m,1);if(m)$$('mark.sx-hl[data-i="'+x.dataset.i+'"]',A[cur]).forEach(function(q){q.classList.add('sx-fl');setTimeout(function(){q.classList.remove('sx-fl')},1600)});return}
  if(e.target.closest('.sx-tg')){hon=!hon;s(':hon',hon?'1':'0');dt.hidden=!cur||!hon;list('hl');return}
  x=e.target.closest('[data-a]');if(!x)return;
  if(x.dataset.a==='cp')copy(text()).then(function(ok){toast(ok?'کپی شد':'کپی نشد')});
  else if(confirm('همهٔ هایلایت‌های این کتاب پاک بشه؟')){CH.forEach(function(c){if(load(c.n).length){IT[c.n]=[];s(':hl:'+c.n,null);paint(c.n)}});list('hl');toast('پاک شد')}})});

/* ---------- هایلایت: جای هر تکه با شمارهٔ نویسه در همان فصل ---------- */
var IT={},LOST={},DN={},SN=30,C='ygpbs',NM={y:'زرد',g:'سبز',p:'صورتی',b:'بنفش',s:'آبی'},hc=C.indexOf(g(':hc'))>=0&&g(':hc')||'y',hon=g(':hon')!=='0';
var SKIP='.ui,.sx,script,style,svg,nav,.pn,.k-pn,.qz,.all,.modebar',NF={acceptNode:function(n){var p=n.parentElement;return !p||p.closest(SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}};
function idx(a){var w=D.createTreeWalker(a,NodeFilter.SHOW_TEXT,NF),N=[],t=[],p=0,n;while((n=w.nextNode())){var l=n.nodeValue.length;N.push({n:n,s:p,e:p+l});t.push(n.nodeValue);p+=l}return {N:N,t:t.join('')}}
function key(){return Date.now().toString(36)+Math.random().toString(36).slice(2,6)}
function load(n){if(IT[n])return IT[n];var raw=j(':hl:'+n,[]);if(!Array.isArray(raw)||!raw.length)return IT[n]=[];
  var T=idx(A[n]).t,ok=[],ds=[];LOST[n]=[];
  /* اگر متن فصل بعداً عوض شده باشد، هر هایلایت با چند کلمهٔ اولش دوباره پیدا می‌شود */
  raw.forEach(function(i){if(!i.t||i.t.length<12)return;var a=T.indexOf(i.t);if(a>=0&&T.indexOf(i.t,a+1)<0)ds.push([i.s,a-i.s])});
  raw.forEach(function(i){if(!(i.e>i.s)||C.indexOf(i.c)<0)return;var t=i.t||'';
    if(t&&T.substr(i.s,t.length)!==t){var b=1e9,v=0;ds.forEach(function(d){var q=Math.abs(d[0]-i.s);if(q<b){b=q;v=d[1]}});var w=Math.max(0,i.s+v),x=T.lastIndexOf(t,w),y=T.indexOf(t,w),p=x<0?y:y<0?x:w-x<=y-w?x:y;if(p<0){LOST[n].push(i);return}i={s:p,e:p+i.e-i.s,c:i.c,k:i.k,t:t}}
    if(i.e<=T.length)ok.push(i);else LOST[n].push(i)});
  ok.sort(function(a,b){return a.s-b.s});return IT[n]=ok.filter(function(i,x){return !x||i.s>=ok[x-1].e})}
function save(n){var v=IT[n].concat(LOST[n]||[]);s(':hl:'+n,v.length?JSON.stringify(v):null)}
function paint(n,force){if(DN[n]&&!force&&!load(n).length)return;var a=A[n],ps=[],I=load(n),N,i=0;DN[n]=1;
  $$('mark.sx-hl',a).forEach(function(m){var p=m.parentNode;while(m.firstChild)p.insertBefore(m.firstChild,m);p.removeChild(m);if(ps.indexOf(p)<0)ps.push(p)});ps.forEach(function(p){p.normalize()});
  if(!I.length)return;N=idx(a).N;
  N.forEach(function(o){while(i<I.length&&I[i].e<=o.s)i++;if(i>=I.length||I[i].s>=o.e)return;var v=o.n.nodeValue,f=null,p=o.s,q=i;if(!/\S/.test(v))return;
    for(;q<I.length&&I[q].s<o.e;q++){var x=Math.max(I[q].s,o.s),y=Math.min(I[q].e,o.e);if(y<=x)continue;f=f||D.createDocumentFragment();if(x>p)f.appendChild(D.createTextNode(v.slice(p-o.s,x-o.s)));
      var m=D.createElement('mark');m.className='sx-hl sxc-'+I[q].c;m.setAttribute('data-i',I[q].k);m.textContent=v.slice(x-o.s,y-o.s);f.appendChild(m);p=y}
    if(f){if(p<o.e)f.appendChild(D.createTextNode(v.slice(p-o.s)));o.n.parentNode.replaceChild(f,o.n)}})}
function color(r,c){var n=cur;if(!n||!r)return;var X0=idx(A[n]),S0=-1,E0=-1;
  X0.N.forEach(function(o){if(!r.intersectsNode(o.n))return;var a=o.n===r.startContainer?r.startOffset:0,b=o.n===r.endContainer?r.endOffset:o.e-o.s,v=o.n.nodeValue.slice(a,b);if(b<=a||!/\S/.test(v))return;
    if(S0<0)S0=o.s+a+(v.length-v.replace(/^[\s\u200c]+/,'').length);E0=o.s+b-(v.length-v.replace(/\s+$/,'').length)});
  if(S0<0||E0<=S0)return;var nx=[],k=0;
  load(n).forEach(function(i){if(i.e<=S0||i.s>=E0){nx.push(i);return}var kk=i.k;if(i.c===c&&!k){k=kk;kk=0}
    if(i.s<S0){nx.push({s:i.s,e:S0,c:i.c,k:kk||key()});kk=0}if(i.e>E0)nx.push({s:E0,e:i.e,c:i.c,k:kk||key()})});
  if(c!=='x')nx.push({s:S0,e:E0,c:c,k:k||key()});
  nx.sort(function(a,b){return a.s-b.s});nx=nx.filter(function(i){while(i.s<i.e&&/[\s.,،؛:]/.test(X0.t[i.s]))i.s++;while(i.e>i.s&&/\s/.test(X0.t[i.e-1]))i.e--;return i.e>i.s});nx.forEach(function(i){i.t=X0.t.substr(i.s,Math.min(SN,i.e-i.s+18))});IT[n]=nx;save(n);paint(n,1)}
function dot(){dt.className='sx-dt sxc-'+hc;dt.setAttribute('aria-label','رنگ هایلایت: '+NM[hc])}dot();
dt.onclick=function(){hc=C[(C.indexOf(hc)+1)%C.length];s(':hc',hc);dot();toast('هایلایت '+NM[hc])};

/* ---------- ژست‌ها: دو بار زدن روی کلمه، کشیدن راست به چپ (هایلایت) و چپ به راست (پاک کردن) ---------- */
var NO='button,a,input,summary,.ui,.sx,nav,svg,.pn,.k-pn,.qz,.modebar',swiping=false;
function okT(t){return !!(t&&t.closest&&cur&&A[cur].contains(t)&&!t.closest(NO))}
function caret(x,y){var r;if(D.caretPositionFromPoint&&!D.caretRangeFromPoint){r=D.caretPositionFromPoint(x,y);return r&&{n:r.offsetNode,o:r.offset}}r=D.caretRangeFromPoint&&D.caretRangeFromPoint(x,y);return r&&{n:r.startContainer,o:r.startOffset}}
function isW(c){return /[\p{L}\p{N}\u200c\u064b-\u0652\u0670]/u.test(c)}
function word(n,o){if(!n||n.nodeType!==3)return null;var v=n.nodeValue,L=v.length,a=o,b=o,J='-–‐/.';if(!(b<L&&isW(v[b]))&&a>0&&isW(v[a-1])){a--;b=a}if(!(b<L&&isW(v[b])))return null;
  while(a>0&&(isW(v[a-1])||(J.indexOf(v[a-1])>=0&&a>1&&isW(v[a-2]))))a--;while(b<L&&(isW(v[b])||(J.indexOf(v[b])>=0&&b+1<L&&isW(v[b+1]))))b++;if(v[b]==='٪'||v[b]==='%')b++;
  var r=D.createRange();r.setStart(n,a);r.setEnd(n,b);return r}
function hits(c,x,y){if(!c||!c.n||c.n.nodeType!==3)return false;var v=c.n.nodeValue;for(var k=c.o-1;k<=c.o;k++){if(k<0||k>=v.length)continue;var r=D.createRange();r.setStart(c.n,k);r.setEnd(c.n,k+1);if([].some.call(r.getClientRects(),function(b){return x>=b.left-4&&x<=b.right+4&&y>=b.top-4&&y<=b.bottom+4}))return true}return false}
function dbl(x,y){var c=caret(x,y),m,b,r;clearSel();if(!hits(c,x,y)||!okT(c.n.parentElement))return;
  if((m=c.n.parentElement.closest('mark.sx-hl'))){var ms=$$('mark.sx-hl[data-i="'+m.dataset.i+'"]',A[cur]);r=D.createRange();r.setStartBefore(ms[0]);r.setEndAfter(ms[ms.length-1]);var f=r.cloneRange();color(textRange(f),'x');return}
  if(!hon)return;b=c.n.parentElement.closest('b');if(b&&plain(b.textContent).length<=60&&!b.closest('.nums')){r=D.createRange();r.selectNodeContents(b);color(textRange(r),hc);return}
  color(word(c.n,c.o),hc)}
/* مرز محدوده را روی خود نوشته می‌برد تا برش نویسه‌ای درست باشد */
function textRange(r){var N=idx(A[cur]).N.filter(function(o){return r.intersectsNode(o.n)&&o.e>o.s}),a,b;N=N.filter(function(o){var q=D.createRange();q.selectNodeContents(o.n);return r.compareBoundaryPoints(Range.END_TO_START,q)<0&&r.compareBoundaryPoints(Range.START_TO_END,q)>0});if(!N.length)return null;a=N[0].n;b=N[N.length-1].n;
  var z=D.createRange();z.setStart(a,r.startContainer===a?r.startOffset:0);z.setEnd(b,r.endContainer===b?r.endOffset:b.nodeValue.length);return z}
function clearSel(){var q=getSelection&&getSelection();if(q)q.removeAllRanges()}
function ends(a,b){var r=D.createRange();try{if(a.n===b.n?a.o<=b.o:a.n.compareDocumentPosition(b.n)&4){r.setStart(a.n,a.o);r.setEnd(b.n,b.o)}else{r.setStart(b.n,b.o);r.setEnd(a.n,a.o)}}catch(e){return null}return r}
(function(){var st=null,on=false,lt=0,lx=0,ly=0;
  D.addEventListener('touchstart',function(e){on=false;if(e.touches.length!==1||!okT(e.target)){st=null;return}var t=e.touches[0];st={x:t.clientX,y:t.clientY,sy:scrollY,t:Date.now()}},{passive:true});
  D.addEventListener('touchmove',function(e){if(!st||e.touches.length!==1){st=null;return}var t=e.touches[0],dx=t.clientX-st.x,dy=t.clientY-st.y,y0=st.y-(scrollY-st.sy);
    if(!on){if(Date.now()-st.t>450||(Math.abs(dy)>14&&Math.abs(dy)>Math.abs(dx))){st=null;return}
      if(Math.abs(dx)>=Math.abs(dy)&&Math.abs(dx)>6&&e.cancelable)e.preventDefault();if(Math.abs(dx)<20)return;
      var c=caret(st.x,y0);if(!c||!c.n||c.n.nodeType!==3){st=null;return}st.c=c;st.er=dx>0;if(st.er?!D.elementFromPoint(st.x,y0).closest('mark.sx-hl'):!hon){st=null;return}on=swiping=true;hideBar()}
    if(e.cancelable)e.preventDefault();var q=caret(t.clientX,t.clientY-(Math.abs(dy)<16?dy:0));if(!q||!q.n||q.n.nodeType!==3||!A[cur].contains(q.n))return;st.e=q;var r=ends(st.c,q);if(r){clearSel();getSelection().addRange(r)}},{passive:false});
  D.addEventListener('touchend',function(e){var S=st,O=on;st=null;on=false;
    if(O){clearSel();setTimeout(function(){swiping=false;hideBar()},300);if(!S.e)return;var r=ends(S.c,S.e),a,b;if(!r)return;a=word(r.startContainer,r.startOffset);b=word(r.endContainer,Math.max(0,r.endOffset-1));try{if(a)r.setStart(a.startContainer,a.startOffset);if(b)r.setEnd(b.endContainer,b.endOffset)}catch(x){}
      if(!r.collapsed)color(r,S.er?'x':hc);return}
    if(!S||e.changedTouches.length!==1||Date.now()-S.t>400)return;var t=e.changedTouches[0];if(Math.abs(t.clientX-S.x)>10||Math.abs(t.clientY-S.y)>10)return;
    e.preventDefault();clearSel();hideBar();var n=Date.now();if(n-lt<360&&Math.abs(t.clientX-lx)<30&&Math.abs(t.clientY-ly)<30){lt=0;dbl(t.clientX,t.clientY)}else{lt=n;lx=t.clientX;ly=t.clientY}},{passive:false});
  D.addEventListener('touchcancel',function(){st=null;on=swiping=false},{passive:true});
  D.addEventListener('dblclick',function(e){if(okT(e.target)){e.preventDefault();dbl(e.clientX,e.clientY);hideBar()}});
})();
/* انتخاب معمولی (نگه داشتن انگشت یا موس): نوار رنگ */
var sr=null,ht=0,tch=0;function hideBar(){hb.hidden=true}
function sel(){if(swiping)return;var q=getSelection();if(!q||!q.rangeCount||q.isCollapsed){if(Date.now()-tch>900)hideBar();return}
  var r=q.getRangeAt(0),e=r.commonAncestorContainer;e=e.nodeType===1?e:e.parentElement;if(!cur||!A[cur].contains(e)||e.closest(NO)){hideBar();return}
  sr=r.cloneRange();var L=r.getClientRects(),b=L[L.length-1]||r.getBoundingClientRect();hb.hidden=false;var w=hb.offsetWidth,h=hb.offsetHeight,y=b.bottom+16;if(y+h>innerHeight-8)y=Math.max(8,L[0].top-h-14);
  hb.style.top=y+'px';hb.style.left=Math.max(8,Math.min(b.left+b.width/2-w/2,innerWidth-w-8))+'px'}
D.addEventListener('selectionchange',function(){clearTimeout(ht);ht=setTimeout(sel,240)});
hb.addEventListener('pointerdown',function(e){e.preventDefault();tch=Date.now()});
hb.addEventListener('click',function(e){var b=e.target.closest('[data-h]');if(!b||!sr)return;var c=b.dataset.h,r=textRange(sr);if(c!=='x'){hc=c;s(':hc',hc);dot()}color(r,c);clearSel();sr=null;hideBar()});

/* ---------- فهرست هایلایت‌ها: با هایلایت شدنِ اولِ الگوریتم یا جدول، کل آن می‌آید و هایلایت‌های داخلش همان‌جا رنگی‌اند ---------- */
var FL='.flow,.tl',RUN='.nd,.br,.dn',ATT=[];
var BK='.sx-hh,.sx-hp,li,td,th,p,h1,h2,h3,h4,.sub2,.sh,.ssh,.nd,.node,.ti,.warn,.warnline,.dam,.chip,.dn,.lab,.lb,.h,summary,figcaption,.cards>div,.nums>div';
function blk(m){return m.closest(BK)||m.parentElement}
function flow(e){var f=e.closest(FL),a,E;if(f){a=f.firstElementChild;if(a&&a.matches('.br'))a=a.firstElementChild;return {k:f,E:[f],h:a||f,t:'الگوریتم'}}
  a=e.closest('.sb>.nd,.sb>.br,.sb>.dn');if(!a)return null;while(a.previousElementSibling&&a.previousElementSibling.matches(RUN))a=a.previousElementSibling;E=[a];while(E[E.length-1].nextElementSibling&&E[E.length-1].nextElementSibling.matches(RUN))E.push(E[E.length-1].nextElementSibling);
  return E.length>1&&E.some(function(x){return x.matches('.br,.dn')})?{k:a,E:E,h:a.matches('.br')?a.firstElementChild:a,t:'الگوریتم'}:null}
function table(e){var t=e.closest('table');if(!t)return null;var r=t.rows[0];return {k:t,E:[t],h:r.querySelector('th')?r:r.cells[0],t:'جدول'}}
function card(e){var c=e.closest('.cards>div,.cd,.pic,.fc1,.wy>div');if(!c)return null;var h=c.querySelector('h4,.h');return h?{k:c,E:[c],h:h,t:'کادر'}:null}
function whole(n){var f=flow(n);if(f&&f.E[0]===n)return f;var t=n.matches('table')?n:n.matches('.tw')?n.querySelector('table'):null;if(t)return table(t.rows[0]);
  return n.matches('.two,.cards,.cds,.fcs,.steps,.nums,figure,.wy,.wk,.map')?{k:n,E:[n],h:n,t:''}:null}
function act(m){var f=flow(m)||table(m)||card(m);if(f)return f.h.contains(m)?f:null;
  var h=m.closest('h2,h3,h4,.sub2,.sh,.ssh'),n=h&&h.nextElementSibling;if(!h)return null;while(n&&n.matches('.qz,.all'))n=n.nextElementSibling;if(n&&n.matches('.static,.blk'))n=n.firstElementChild;return n?whole(n):null}
function ctx(m){var o=[],S=m.closest('.ss'),h=null,t=m.closest('td'),c=card(m),me=m.closest('h3,h4,.sub2,.sh');if(S)$$('h3:not(.ssh),h4,.sub2,.sh',S).some(function(x){if(x===me||!(x.compareDocumentPosition(m)&4))return true;if(!x.closest('.cards,.cds,.pic,.two,.fcs,.wy'))h=x;return false});
  if(h&&!me)o.push(h);if(c&&!c.h.contains(m))o.push(c.h);if(t&&t.cellIndex>0)o.push(t.parentElement.cells[0]);return o.map(function(x){return plain(x.textContent)}).filter(Boolean).map(function(x){return x.length>60?x.slice(0,60)+'…':x})}
function secOf(m){var S=m.closest('.ss'),t=S&&$('h2>span,.tt',S);return t?plain(t.textContent):'اول فصل'}
function rows(n){paint(n);var P=[],AT=[],out=[],L=null;
  $$('mark.sx-hl',A[n]).forEach(function(m){var i=m.dataset.i,b=blk(m),c=m.className.slice(-1);if(L&&L.i===i&&L.b===b)L.m.push(m);else P.push(L={i:i,b:b,c:c,m:[m]})});
  P.forEach(function(p){p.a=act(p.m[0]);if(p.a&&!AT.some(function(x){return x.k===p.a.k}))AT.push(p.a)});
  function inside(a,e){return a.E.some(function(x){return x.contains(e)})}
  AT=AT.filter(function(a){return !AT.some(function(b){return b!==a&&b.k!==a.k&&inside(b,a.E[0])})});
  var done=[];P.forEach(function(p){var m=p.m[0],a=p.a&&AT.filter(function(x){return x.k===p.a.k})[0],w=AT.filter(function(x){return inside(x,m)})[0];
    if(a&&done.indexOf(a)<0){done.push(a);out.push({p:[p],m:m,a:a,own:inside(a,m)});return}
    if(w){if(done.indexOf(w)<0){done.push(w);out.push({p:[p],m:m,a:w,own:true})}return}
    var l=out[out.length-1];if(l&&!l.a&&l.p[l.p.length-1].b===p.b){l.p.push(p);return}out.push({p:[p],m:m})});return out}
function pieceHtml(p){var h='',l=null;p.m.forEach(function(m){if(l&&/\s$/.test(l)===false&&m.previousSibling&&/\s/.test(m.previousSibling.textContent.slice(-1)))h+=' ';l=m.textContent;h+=m.closest('bdi')?'<bdi dir="ltr">'+esc(l)+'</bdi>':esc(l)});return h}
function shell(a){var e=a.E.map(function(x){var c=x.cloneNode(true);$$('.ui:not(svg),.sx',c).forEach(function(q){q.remove()});$$('[data-i]',c).forEach(function(q){q.removeAttribute('data-i')});$$('[id]',c).forEach(function(q){if(!q.closest('svg'))q.removeAttribute('id')});if(!c.closest||c.removeAttribute)c.removeAttribute('id');return c}),p=a.E[0].parentElement,d,q;
  for(;p&&p!==main;p=p.parentElement){d=D.createElement('div');d.className=(p.getAttribute('class')||'')+' sx-sh';if(p.getAttribute('style'))d.setAttribute('style',p.getAttribute('style'));e.forEach(function(x){d.appendChild(x)});e=[d]}q=D.createElement('div');q.className='k-main sx-m sx-sh';q.appendChild(e[0]);return q}
function rowsHtml(n,R){var ls=null,h='';if(opn.hl!==n)return '';R.forEach(function(r){var sc=secOf(r.m),cx=ctx(r.m);if(sc!==ls)h+='<div class="sx-hs">'+esc(sc)+'</div>';ls=sc;var i='data-n="'+n+'" data-i="'+r.p[0].i+'"';
    if(!r.own){var many=r.p.some(function(p){return p.c!==r.p[0].c});h+='<button type="button" class="sx-r sxc-'+r.p[0].c+'" '+i+'>'+(cx.length?'<small>'+esc(cx.join(' ‹ '))+'</small>':'')+r.p.map(function(p){var t=pieceHtml(p);return many?'<span class="sx-p sxc-'+p.c+'">'+t+'</span>':t}).join(' … ')+'</button>'}
    if(r.a){ATT.push(shell(r.a));h+='<div class="sx-at" '+i+' data-x="'+(ATT.length-1)+'">'+(r.a.t&&r.own?'<small>'+r.a.t+(cx.length?' ‹ '+esc(cx.join(' ‹ ')):'')+'</small>':'')+'</div>'}});return h}
function lines(e){var o=[];$$('tr',e).forEach(function(t){o.push([].map.call(t.cells,function(c){return plain(c.textContent)}).filter(Boolean).join(' | '))});if(!o.length)$$('.nd,.node,.dn,.lab,.lb,.ti,li,p,h4,.h',e).forEach(function(x){if(x.querySelector('.nd,.node,li,p'))return;var t=plain(x.textContent);if(t)o.push(t)});return o.length?o:[plain(e.textContent)]}
function text(){var o=['هایلایت‌های '+X.t];CH.forEach(function(c){if(!load(c.n).length)return;o.push('','■ فصل '+c.l+': '+c.t);var ls=null;rows(c.n).forEach(function(r){var sc=secOf(r.m);if(sc!==ls)o.push('  ▸ '+sc);ls=sc;
    if(!r.own)o.push('    • '+r.p.map(function(p){return plain(p.m.map(function(m){return m.textContent}).join(''))}).join(' … '));
    if(r.a){r.a.E.forEach(function(e){lines(e).forEach(function(l){o.push('      - '+l)})});r.a.E.forEach(function(e){$$('mark.sx-hl',e).forEach(function(m){o.push('      ★ '+plain(m.textContent))})})}})});return o.join('\n')}
function copy(t){function old(){var a=D.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';D.body.appendChild(a);a.select();var ok=false;try{ok=D.execCommand('copy')}catch(e){}a.remove();return ok}
  return navigator.clipboard&&window.isSecureContext?navigator.clipboard.writeText(t).then(function(){return true},old):Promise.resolve(old())}

/* ---------- خودت رو بسنج: سؤال کوتاه، جواب یک‌کلمه‌ای ----------
   ID:qz:N = {t: زمان آخرین جواب، v: جواب‌های این دور، w: چند دور غلط زده}.
   دور بعد (نیم ساعت بعد از آخرین جواب، یا وقتی همه را جواب داده و دوباره به فصل برگشته، یا با دکمهٔ «از نو») علامت‌ها پاک می‌شوند و غلط‌ها شمرده می‌مانند */
var QD={},GAP=18e5,TM=['','یک','دو','سه','چهار','پنج','شش','هفت','هشت','نه','ده'];function hsh(t){var h=5381;for(var i=0;i<t.length;i++)h=(h*33^t.charCodeAt(i))>>>0;return h.toString(36)}
function quiz(n,wake){if(QD[n])return QD[n](wake);var src=$('script.sx-qd[data-n="'+n+'"]');if(!src)return;var Q=JSON.parse(src.textContent),c=chOf(n),el=D.createElement('section');el.className='sx-q ui';el.id='sxq'+n;
  var S=j(':qz:'+n,0),f='all',op={},ti=function(x){return '<svg viewBox="0 0 24 24"><path d="'+(x?'m5 12.5 4.5 4.5L19 7.5':'M6.5 6.5l11 11M17.5 6.5l-11 11')+'"/></svg>'};if(!S||!S.v||!S.w)S={t:0,v:{},w:{}};Q.forEach(function(q){q.k=hsh(q.q.replace(/<[^>]+>/g,''))});
  function put(){s(':qz:'+n,JSON.stringify(S))}
  function num(){var r={y:0,n:0,w:0};Q.forEach(function(q){var v=S.v[q.k];if(v)r[v]++;if(v==='n'||S.w[q.k])r.w++});return r}
  function turn(){for(var k in S.v)if(S.v[k]==='n')S.w[k]=(S.w[k]||0)+1;S.v={};op={};f='all';put();draw()}
  function draw(){var m=num(),L=Q.filter(function(q){return f==='all'||(f==='n'?S.v[q.k]==='n'||S.w[q.k]:!S.v[q.k])}),ls=null,h='';
    h='<h2>خودت رو بسنج <small>'+fa(Q.length)+' سؤال</small></h2><div class="sx-qp"><i></i><i></i></div><div class="sx-qf">'+[['all','همه'],['new','ندیده‌ها'],['n','غلط‌ها<span></span>']].map(function(b){return '<button type="button" data-f="'+b[0]+'" aria-pressed="'+(f===b[0])+'">'+b[1]+'</button>'}).join('')+'<button type="button" data-f="re">از نو</button><button type="button" class="sx-e" data-f="ans">'+(op.all?'پنهان کردن جواب‌ها':'دیدن جواب‌ها')+'</button></div>';
    L.forEach(function(q){var v=S.v[q.k],w=S.w[q.k];if(q.s!==ls){ls=q.s;var sc=c.s[q.s-1];if(sc)h+='<h3><i style="all:unset">'+sc[1]+'</i><button type="button" data-s="'+sc[0]+'">دیدن متن</button></h3>'}
      h+='<div class="sx-qi'+(v?' sx-'+v:'')+(op.all||op[q.k]?' sx-ot':'')+'" data-k="'+q.k+'"><button type="button">'+q.q+(w?' <em>'+(TM[w]||fa(w))+' بار غلط زدی</em>':'')+'</button><div class="sx-qa"><b>'+q.a+(q.w?'<small>'+q.w+'</small>':'')+'</b><span><button type="button" data-v="n" aria-label="بلد نبودم">'+ti(0)+'</button><button type="button" data-v="y" aria-label="بلد بودم">'+ti(1)+'</button></span></div></div>'});
    el.classList.toggle('sx-ra',!!op.all);
    if(!L.length)h+='<p class="sx-he">'+(f==='n'?'سؤال غلطی نداری.':'همهٔ سؤال‌ها رو جواب دادی.')+'</p>';el.innerHTML=h;bar(m)}
  function bar(m){var p=$$('.sx-qp i',el);p[0].style.width=m.y/Q.length*100+'%';p[1].style.width=m.n/Q.length*100+'%';$('[data-f="n"] span',el).textContent=m.w?' ('+fa(m.w)+')':'';$('[data-f="re"]',el).hidden=!(m.y+m.n)}
  draw();el.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var i=b.closest('.sx-qi');
    if(b.dataset.f){var t=b.dataset.f;if(t==='re'){turn();to(el);return}if(t==='ans')op=op.all?{}:{all:1};else f=t;draw();return}
    if(b.dataset.s){to(D.getElementById(b.dataset.s));return}if(!i)return;var k=i.dataset.k;
    if(b.dataset.v){if(S.v[k]===b.dataset.v)delete S.v[k];else S.v[k]=b.dataset.v;S.t=Date.now();put();i.classList.toggle('sx-y',S.v[k]==='y');i.classList.toggle('sx-n',S.v[k]==='n');bar(num());return}
    op[k]=i.classList.toggle('sx-ot')});
  A[n].insertBefore(el,$(':scope>.pn,:scope>.k-pn',A[n]));
  (QD[n]=function(wake){var m=num(),d=m.y+m.n;if(d&&(Date.now()-S.t>GAP||(!wake&&d===Q.length)))turn()})()}
D.addEventListener('visibilitychange',function(){if(!D.hidden&&cur)quiz(cur,1)});

/* ---------- کلیک‌های داخل متن ---------- */
D.addEventListener('click',function(e){var t=e.target,x;if(!t.closest)return;
  if((x=t.closest('main [data-go]')))return show(+x.dataset.go,{top:1});
  if((x=t.closest('.all,[data-rc]'))){var d=$$('details',x.closest('.sb,.ss')||x.parentNode),o=d.some(function(q){return !q.open});d.forEach(function(q){q.open=o});x.textContent=o?'بستن همه':'باز کردن همه';return}
  if((x=t.closest('main a[href^="#"]'))){e.preventDefault();to(D.getElementById(x.getAttribute('href').slice(1)))}});

/* ---------- شروع: همیشه جلد. جای قبلی با دکمهٔ «ادامه» ---------- */
(D.fonts?D.fonts.ready:Promise.resolve()).then(function(){show(0);H.classList.add('sx-rdy')});
addEventListener('load',function(){var n=cur,p=keep;setTimeout(function(){if(n&&n===cur&&p&&keep===p)back(n,p)},60)});
})();
