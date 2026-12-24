/* «خودت رو بسنج» داخل جمع‌بندیِ خود کتاب‌ها. رفتار و کلید ذخیره دقیقاً همان shell.js است (ID-sum:qz:N)، پس علامت‌ها و شمارِ غلط‌ها
   بین کتاب و نسخهٔ قفسهٔ جمع‌بندی یکی است. داده در iqD است ({کتاب: {فصل: [{s,q,a,w}]}}) و جای هر فصل یک div با کلاس iq و data-b و data-n. در این فایل تگ script ننویس، حتی در توضیح. */
(function(){'use strict';
var D=document,E=D.getElementById('iqD');if(!E)return;var X=JSON.parse(E.textContent),GAP=18e5,TM=['','یک','دو','سه','چهار','پنج','شش','هفت','هشت','نه','ده'];
function $$(q,r){return [].slice.call(r.querySelectorAll(q))}
var fa=function(n){return String(n).replace(/\d/g,function(d){return '۰۱۲۳۴۵۶۷۸۹'[d]})};
function hsh(t){var h=5381;for(var i=0;i<t.length;i++)h=(h*33^t.charCodeAt(i))>>>0;return h.toString(36)}
function ti(x){return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+(x?'m5 12.5 4.5 4.5L19 7.5':'M6.5 6.5l11 11M17.5 6.5l-11 11')+'"/></svg>'}
/* برگشت از «دیدن متن» به همان سؤال */
var bk=null,src=null,y0=0,io=null,arm=0;
function hide(){if(bk)bk.hidden=true;src=null;if(io){io.disconnect();io=null}}
function go(e,y){var n=0,ok=0,stop=0;function s(){stop=1;removeEventListener('touchstart',s,true);removeEventListener('wheel',s,true)}addEventListener('touchstart',s,{capture:true,passive:true});addEventListener('wheel',s,{capture:true,passive:true});
  (function aim(){if(stop||!e.isConnected)return;var o=e.getBoundingClientRect().top-y;if(Math.abs(o)>2){scrollBy({top:o,behavior:'instant'});ok=0}else ok++;if(ok<3&&++n<60)requestAnimationFrame(aim);else s()})()}
function see(b,t){if(!bk){bk=D.createElement('button');bk.type='button';bk.id='iqBack';bk.className='ui';bk.innerHTML='<span aria-hidden="true">↩</span> برگشت به سؤال‌ها';bk.addEventListener('click',function(){var a=src,y=y0;hide();if(a)go(a,y)});D.body.appendChild(bk)}
  var o=D.getElementById('sumBack');if(o)o.hidden=true;src=b;y0=Math.max(40,Math.min(innerHeight-60,b.getBoundingClientRect().top));bk.hidden=false;if(io)io.disconnect();arm=0;
  if(window.IntersectionObserver){io=new IntersectionObserver(function(z){z.forEach(function(q){if(!q.isIntersecting)arm=1;else if(arm)hide()})});io.observe(b)}go(t,14)}
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.iq-go,.snv a[data-iq]');if(!a)return;var t=D.getElementById(a.getAttribute('href').slice(1));if(t){e.preventDefault();e.stopPropagation();go(t,14)}},true);
var ALL=[];
$$('.iq[data-n]',D).forEach(function(el){var bid=el.dataset.b,n=el.dataset.n,Q=(X[bid]||{})[n];if(!Q)return;var K=bid+':qz:'+n,sec=el.closest('section'),ss=$$('.ss',sec),f='all',op={},S,seen=0;
  function get(){var v=null;try{v=JSON.parse(localStorage.getItem(K))}catch(e){}S=v&&v.v&&v.w?v:{t:0,v:{},w:{}}}
  function put(){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
  Q.forEach(function(q){q.k=hsh(q.q.replace(/<[^>]+>/g,''))});
  /* پررنگ‌ها span می‌شوند تا ابزار «جای خالی» و فلش‌کارت کتاب سراغشان نیاید */
  function sp(t){return t.replace(/<b>/g,'<span class="iq-b">').replace(/<\/b>/g,'</span>')}
  var old=$$('.snv a',sec).filter(function(a){return /^خودت رو بسنج/.test(a.textContent)})[0];if(old){old.setAttribute('href','#'+el.id);old.setAttribute('data-iq','');old.textContent='خودت رو بسنج'}
  function num(){var r={y:0,n:0,w:0};Q.forEach(function(q){var v=S.v[q.k];if(v)r[v]++;if(v==='n'||S.w[q.k])r.w++});return r}
  function turn(){for(var k in S.v)if(S.v[k]==='n')S.w[k]=(S.w[k]||0)+1;S.v={};op={};f='all';put();draw()}
  function name(i){var t=ss[i-1]&&ss[i-1].querySelector('.tt');return t?t.innerHTML.replace(/<\/?mark\b[^>]*>/g,''):''}
  function draw(){var L=Q.filter(function(q){return f==='all'||(f==='n'?S.v[q.k]==='n'||S.w[q.k]:!S.v[q.k])}),ls=null,h='<div class="iq-h" role="heading" aria-level="3">خودت رو بسنج <small>'+fa(Q.length)+' سؤال</small></div><div class="iq-p"><i></i><i></i></div><div class="iq-f">'+[['all','همه'],['new','ندیده‌ها'],['n','غلط‌ها<span></span>']].map(function(b){return '<button type="button" data-f="'+b[0]+'" aria-pressed="'+(f===b[0])+'">'+b[1]+'</button>'}).join('')+'<button type="button" data-f="re">از نو</button><button type="button" class="iq-e" data-f="ans">'+(op.all?'پنهان کردن جواب‌ها':'دیدن جواب‌ها')+'</button></div>';
    L.forEach(function(q){var v=S.v[q.k],w=S.w[q.k],t;if(q.s!==ls){ls=q.s;t=name(q.s);if(t)h+='<div class="iq-s"><span>'+t+'</span><button type="button" data-s="'+q.s+'">دیدن متن</button></div>'}
      h+='<div class="iq-i'+(v?' iq-'+v:'')+(op.all||op[q.k]?' iq-o':'')+'" data-k="'+q.k+'"><button type="button">'+sp(q.q)+(w?' <em>'+(TM[w]||fa(w))+' بار غلط زدی</em>':'')+'</button><div class="iq-a"><div class="iq-w"><span class="iq-x">'+sp(q.a)+'</span>'+(q.w?'<small>'+sp(q.w)+'</small>':'')+'</div><span class="iq-v"><button type="button" data-v="n" aria-label="بلد نبودم">'+ti(0)+'</button><button type="button" data-v="y" aria-label="بلد بودم">'+ti(1)+'</button></span></div></div>'});
    if(!L.length)h+='<div class="iq-0">'+(f==='n'?'سؤال غلطی نداری.':'همهٔ سؤال‌ها رو جواب دادی.')+'</div>';el.classList.toggle('iq-all',!!op.all);el.innerHTML=h;bar()}
  function bar(){var m=num(),p=$$('.iq-p i',el);p[0].style.width=m.y/Q.length*100+'%';p[1].style.width=m.n/Q.length*100+'%';el.querySelector('[data-f="n"] span').textContent=m.w?' ('+fa(m.w)+')':'';el.querySelector('[data-f="re"]').hidden=!(m.y+m.n)}
  function wake(first){var m=num(),d=m.y+m.n;if(d&&(Date.now()-S.t>GAP||(first&&d===Q.length)))turn()}
  get();draw();ALL.push(function(){if(seen)wake()});
  /* دور تازه فقط وقتی شمرده می‌شود که واقعاً دوباره به همین سؤال‌ها رسیده باشد */
  if(window.IntersectionObserver)new IntersectionObserver(function(z){var v=z[z.length-1].isIntersecting;if(v&&!seen)wake(1);seen=v}).observe(el);else wake(1);
  el.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var i=b.closest('.iq-i'),t=b.dataset.f;
    if(t){if(t==='re'){turn();go(el,14);return}if(t==='ans')op=op.all?{}:{all:1};else f=t;draw();return}
    if(b.dataset.s){see(b,ss[b.dataset.s-1]);return}if(!i)return;var k=i.dataset.k;
    if(b.dataset.v){if(S.v[k]===b.dataset.v)delete S.v[k];else S.v[k]=b.dataset.v;S.t=Date.now();put();i.classList.toggle('iq-y',S.v[k]==='y');i.classList.toggle('iq-n',S.v[k]==='n');bar();return}
    op[k]=i.classList.toggle('iq-o')})});
D.addEventListener('visibilitychange',function(){if(!D.hidden)ALL.forEach(function(w){w()})});
})();
