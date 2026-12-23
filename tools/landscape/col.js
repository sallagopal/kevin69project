/* two columns that read row by row: see the note in #colFix */
(function(){
var D=document,R=D.documentElement;
if(!window.IntersectionObserver||!window.ResizeObserver||!window.matchMedia)return;
var MQ=matchMedia('(min-width:860px)');
var NOB='.ckp,p.ref,.unote,.unote-li,.un-slot,.pre',NOA='h2,h3,h4';   /* never cut before the first group, never right after the second */
var ATOM='.fig,.pre,.dam,.note,.tw,.tw-pair,.algo,table,figure,.ckp,.unote,h3,h4,p.ref';   /* cannot be shared between two columns */
var SOFT='.tw,.tw-pair,table,.flow,.algo,.fig,.dam,.note';              /* boxes that like to stay with the text above them */
var live=new Set(),dirtyAll=false,timer=null,probe=null,lastW=0,lastH=0;
function vh(){if(!probe){probe=D.createElement('div');probe.className='ui';probe.setAttribute('aria-hidden','true');
    probe.style.cssText='position:fixed;top:0;left:0;width:0;height:100vh;height:100svh;visibility:hidden;pointer-events:none';D.body.appendChild(probe)}
  return probe.offsetHeight||innerHeight}
function seen(e){var r=e.getBoundingClientRect();return r.height>0||r.width>0?r:null}
function clear(b){var x=b.querySelectorAll('.cbk'),i;for(i=0;i<x.length;i++)x[i].remove();x=b.querySelectorAll('.cbh,.cb1');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1')}
/* what follows a full-width title starts its column without a top margin */
function lead(h){var n=h.nextElementSibling;while(n&&!seen(n))n=n.nextElementSibling;if(!n||n.classList.contains('cbk'))return;n.classList.add('cb1');
  if(n.tagName==='UL'||n.tagName==='OL'){var li=n.firstElementChild;while(li&&!seen(li))li=li.nextElementSibling;if(li)li.classList.add('cb1')}}
function collect(b,H){var out=[];
  function push(e,r,o){o.e=e;o.y=r.top;o.b=r.bottom;if(!o.sp&&(!out.length||out[out.length-1].sp)){e.classList.add('cb1');if(o.up)o.up.classList.add('cb1')}out.push(o)}
  function list(l,inner){var k=l.children,first=true;
    for(var i=0;i<k.length;i++){var li=k[i],r=seen(li);if(!r)continue;
      var sub=li.querySelector(':scope>ul,:scope>ol');
      push(li,r,{nb:(inner&&first)||li.matches(NOB),na:false,hd:false,sf:0,at:li.matches('.unote-li'),up:first&&!inner?l:null});first=false;
      if(sub&&r.height>H*0.9)list(sub,true)}}
  var k=b.children;
  for(var i=0;i<k.length;i++){var c=k[i];if(c.classList.contains('cbk'))continue;var r=seen(c);if(!r)continue;
    if(c.tagName==='UL'||c.tagName==='OL'){list(c,false);continue}
    if(c.tagName==='H4'&&(!out.length||out[out.length-1].sp))c.classList.add('cbh');
    var cs=getComputedStyle(c);
    if(cs.columnSpan==='all'){push(c,r,{sp:true});continue}
    var t=c.tagName==='P'?c.textContent.replace(/\s+$/,''):'';
    var p=out.length?out[out.length-1]:null,fig=c.matches('.fig');
    push(c,r,{nb:c.matches(NOB)&&!(p&&p.pr),na:c.matches(NOA)||/[:：]$/.test(t),hd:/^H[34]$/.test(c.tagName),pr:c.matches('.pre'),sf:c.matches(SOFT)&&!(fig&&p&&p.fig)?0.8:0,fig:fig,at:c.matches(ATOM)})}
  return out}
/* cut one run of text (between two full-width boxes) into rows no longer than cap; a row prefers to start at a title */
function cut(a,s,e,end,H){var y0=a[s].y,c=[],i,j,k;
  for(i=s;i<e;i++)a[i].len=(i+1<e?a[i+1].y:end)-a[i].y;
  /* height of a balanced pair of columns holding a[p..q) */
  function est(p,q){var L=a[q-1].y+a[q-1].len-a[p].y,lo=L/2,hi=L,m;if(lo>3*H)return lo;
    for(k=p;k<q;k++)if(a[k].at&&a[k].len>lo)lo=a[k].len;
    function fits(h){var col=1,u=0,x,r;for(x=p;x<q;x++){r=a[x].len;
        if(u+r<=h+.5){u+=r;continue}
        if(col===2)return false;col=2;
        if(a[x].at)u=r;else u=r-Math.max(0,h-u);
        if(u>h+.5)return false}
      return true}
    if(fits(lo))return lo;
    for(k=0;k<12;k++){m=(lo+hi)/2;if(fits(m))hi=m;else lo=m}return hi}
  if(e-s<2||est(s,e)<=lim(s,e))return [];
  for(i=s+1;i<e;i++)if(!a[i].nb&&!a[i-1].na){a[i].w=a[i].hd?0:1+(a[i].sf||0)+(a[i-1].pr?0.3:0);c.push(i)}
  if(!c.length)return [];
  var pts=[s].concat(c),n=pts.length,best=new Array(n+1),from=new Array(n+1);pts.push(e);
  /* a box taller than the screen (with the title glued above it) cannot be helped: the row is judged against that */
  function lim(p,q){var m=H,x,g=0;for(x=p;x<q;x++){if(a[x].at&&a[x].len+g>m)m=a[x].len+g;g=a[x].na?g+a[x].len:0}return m}
  function rc(h,M){var x=h/M;return (x>1?200*x:0)+0.4+0.3*(1-Math.min(1,x))*(1-Math.min(1,x))}
  best[0]=0;
  for(i=1;i<=n;i++){best[i]=1e18;for(j=i-1;j>=0;j--){var h=est(pts[j],pts[i]),L=a[pts[i]-1].y+a[pts[i]-1].len-a[pts[j]].y,ws=Math.max(0,1-L/(2*h)),v=best[j]+rc(h,lim(pts[j],pts[i]))+1.5*ws*ws+(i<n?a[pts[i]].w:0);if(v<best[i]){best[i]=v;from[i]=j}
      if(h>2.5*H)break}}
  var res=[];i=from[n];while(i>0){res.push(pts[i]);i=from[i]}
  return res}
function place(b,H){var a=collect(b,H),n=a.length,i,s=0,br=[],bot=b.getBoundingClientRect().bottom;
  for(i=0;i<=n;i++){if(i===n||a[i].sp){if(i>s)br=br.concat(cut(a,s,i,i<n?a[i].y:bot,H));s=i+1}}
  return br.map(function(x){return a[x]})}
function rowsOK(b,H){var m=[],k=b.children,i,r=b.getBoundingClientRect(),top=r.top,ok=true;
  var x=b.querySelectorAll('.cbk');
  var marks=[].slice.call(x);for(i=0;i<k.length;i++)if(!k[i].classList.contains('cbk')&&getComputedStyle(k[i]).columnSpan==='all'&&seen(k[i]))marks.push(k[i]);
  marks=marks.map(function(e){return e.getBoundingClientRect()}).sort(function(p,q){return p.top-q.top});
  marks.forEach(function(q){if(q.top-top>H+10)ok=false;top=q.bottom});if(r.bottom-top>H+10)ok=false;return ok}
function lay(b){var r=b.getBoundingClientRect();if(!r.height)return;
  var cs=getComputedStyle(b);
  if(!MQ.matches||cs.columnCount!=='2'){clear(b);b.__cb=0;b.__w=r.width;b.__h=b.getBoundingClientRect().height;return}
  var H=Math.max(220,vh()-26),gap=parseFloat(cs.columnGap)||0,cw=(b.clientWidth-gap)/2,T=H*0.97,tries=0,bs=b.style;
  clear(b);b.__cb=0;
  {
    do{if(tries)clear(b);
      b.classList.add('cbm');var ow=bs.width;bs.width=cw+'px';
      var cuts=place(b,T);
      bs.width=ow;b.classList.remove('cbm');
      cuts.forEach(function(q){var d=D.createElement('div');d.className='cbk ui';d.setAttribute('aria-hidden','true');var at=q.up&&q.up.parentNode===b?q.up:q.e;at.parentNode.insertBefore(d,at);q.e.classList.add('cb1');if(q.up)q.up.classList.add('cb1');if(q.e.tagName==='H4'&&q.e.parentNode===b){q.e.classList.add('cbh');lead(q.e)}});
      b.__cb=cuts.length;T*=0.9
    }while(b.__cb&&++tries<2&&!rowsOK(b,H))}
  r=b.getBoundingClientRect();b.__w=r.width;b.__h=r.height}
/* the line under the reader's eye stays where it is while rows are rebuilt */
function eye(){var xs=[.5,.8,.2],ys=[.35,.2,.55,.1,.8],i,j,e;
  for(i=0;i<ys.length;i++)for(j=0;j<xs.length;j++){e=D.elementFromPoint(innerWidth*xs[j],innerHeight*ys[i]);
    if(e&&e.closest&&e.closest('section.topic')&&!e.matches('section,.blk,.tests,.qgrid,.cbk'))return e}
  return null}
function run(){timer=null;if(vh()<260)return;var todo=[];
  live.forEach(function(t){var x=t.querySelectorAll('.blk:not(.sb)');for(var i=0;i<x.length;i++){var b=x[i];
    if(!b.__ro){b.__ro=1;ro.observe(b)}
    if(dirtyAll||b.__d||b.__h==null)todo.push(b)}});
  dirtyAll=false;if(!todo.length)return;
  var e=eye(),t0=e?e.getBoundingClientRect().top:0,bs=D.body.style;bs.overflowAnchor='none';
  try{todo.forEach(function(b){b.__d=0;try{lay(b)}catch(x){b.classList.remove('cbm');b.style.width=''}})}
  finally{if(e&&e.isConnected){var d=e.getBoundingClientRect().top-t0;if(Math.abs(d)>=.5)window.scrollBy(0,d)}bs.overflowAnchor=''}}
function soon(ms){if(timer)clearTimeout(timer);timer=setTimeout(run,ms||60)}
var ro=new ResizeObserver(function(es){var hit=false;es.forEach(function(en){var b=en.target;if(b.__h==null)return;var r=b.getBoundingClientRect();
    if(!r.height)return;if(Math.abs(r.height-b.__h)>1||Math.abs(r.width-b.__w)>1){b.__d=1;hit=true}});if(hit)soon(80)});
var io=new IntersectionObserver(function(es){var hit=false;es.forEach(function(en){if(en.isIntersecting){live.add(en.target);hit=true}else live.delete(en.target)});if(hit)soon(30)},{rootMargin:'120% 0px'});
function start(){[].forEach.call(D.querySelectorAll('.blk:not(.sb)>.ckp:first-child'),function(c){var p=c.parentNode.previousElementSibling;
    if(p&&p.matches('.blk:not(.sb)'))p.appendChild(c)});   /* the "done" button of a part belongs under that part, not on top of the next one */
  [].forEach.call(D.querySelectorAll('section.topic'),function(t){if(t.querySelector('.blk:not(.sb)'))io.observe(t)});lastW=innerWidth;lastH=vh()}
function size(){var w=innerWidth,h=vh();if(!w||h<260)return;   /* a strip this short is the keyboard, not a new screen */
  if(w!==lastW||Math.abs(h-lastH)>24){lastW=w;lastH=h;dirtyAll=true}soon(120)}
addEventListener('resize',size);addEventListener('orientationchange',function(){setTimeout(size,50)});
if(MQ.addEventListener)MQ.addEventListener('change',function(){dirtyAll=true;soon(120)});
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',start);else start();
})();

/* back to the summary: after a "درسنامه" link inside a chapter summary, one button brings the reader back to the very line he left */
(function(){
var D=document,btn=null,src=null,y0=0,tok=0,io=null,armed=0;
function hide(){if(btn)btn.hidden=true;src=null;if(io){io.disconnect();io=null}}
function back(){var a=src,y=y0,my=++tok,n=0,ok=0;if(!a||!a.isConnected){hide();return}
  var d=a.closest('details');if(d)d.open=true;hide();
  function off(){return a.getBoundingClientRect().top-y}
  function aim(){if(my!==tok)return;var o=off();if(Math.abs(o)>2){window.scrollBy(0,o);ok=0}else ok++;if(ok<3&&++n<60)requestAnimationFrame(aim)}
  function stop(){tok++;removeEventListener('touchstart',stop,true);removeEventListener('wheel',stop,true)}
  addEventListener('touchstart',stop,{capture:true,passive:true});addEventListener('wheel',stop,{capture:true,passive:true});
  window.scrollBy(0,off());requestAnimationFrame(aim)}
function show(a){if(!btn){btn=D.createElement('button');btn.type='button';btn.id='sumBack';btn.className='ui';btn.innerHTML='<span aria-hidden="true">↩</span> برگشت به جمع‌بندی';btn.addEventListener('click',back);D.body.appendChild(btn)}
  src=a;y0=Math.max(40,Math.min(innerHeight-60,a.getBoundingClientRect().top));btn.hidden=false;
  if(io)io.disconnect();armed=0;
  /* if he walks back by himself, the button is not needed any more */
  if(window.IntersectionObserver){io=new IntersectionObserver(function(es){es.forEach(function(en){if(!en.isIntersecting)armed=1;else if(armed)hide()})});io.observe(a)}}
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('main .sumtop a[href^="#"]');if(!a)return;
  var t=D.getElementById(a.getAttribute('href').slice(1)),s=a.closest('.sumtop');if(!t||s.contains(t))return;show(a)},true);
})();

/* typing with the phone on its side: the keyboard leaves only a strip of the screen, so the box being edited gets that whole strip */
(function(){
var D=document,R=D.documentElement,VV=null,PW=window,offT=null,cur=null;
try{if(parent!==window&&parent.visualViewport&&parent.document){VV=parent.visualViewport;PW=parent}}catch(e){}
if(!VV)VV=window.visualViewport;if(!VV||!VV.addEventListener)return;
function host(){var a=D.activeElement;if(!a||!a.closest)return null;var z=a.closest('#drawer .rzed,#noteEd');if(z)return z;
  return /^(TEXTAREA|INPUT)$/.test(a.tagName)&&/^(text|search|textarea|)$/.test(a.type||'')&&a.closest('#drawer')?a.closest('#drawer'):null}
function ctl(h){try{var c=PW!==window&&PW.document.getElementById('ctl');if(c)c.style.visibility=h?'hidden':''}catch(e){}}
function set(h){if(cur&&cur!==h)cur.classList.remove('kbx');cur=h;R.classList.toggle('kb-tight',!!h);ctl(!!h);
  if(h){h.classList.add('kbx');var own=innerHeight<=VV.height+2;   /* the library shrinks the whole page for the keyboard; a bare browser only shrinks the visible part */
    R.style.setProperty('--kbt',(own?0:Math.max(0,VV.offsetTop))+'px');R.style.setProperty('--kbv',Math.min(innerHeight,VV.height)+'px')}}
function tight(){return Math.min(innerHeight,VV.height)<300}
function sync(){var h=host(),on=!!h&&tight();
  if(on){clearTimeout(offT);offT=null;set(h)}
  else if(cur&&!offT)offT=setTimeout(function(){offT=null;var h2=host();if(h2&&tight())set(h2);else set(null)},380)}
VV.addEventListener('resize',sync);VV.addEventListener('scroll',sync);addEventListener('resize',sync);
D.addEventListener('focusin',function(){sync();setTimeout(sync,350);setTimeout(sync,800)});
D.addEventListener('focusout',function(){setTimeout(sync,80)});
})();
