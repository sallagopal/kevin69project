"""موتور کتاب «جراحی لارنس»: اسکریپت بزرگ نورولوژی + نام‌های خود کتاب جراحی.
engine(neuro_js, surg_js, bak=...) متن اسکریپت تازه را برمی‌گرداند. هر جایگزینی باید دقیقاً یک بار پیدا شود، وگرنه خطا می‌دهد."""

def between(s, a, b):
    i = s.index(a); return s[i:s.index(b, i)]

def engine(n, g):
    def rep(a, b, k=1):
        nonlocal n
        assert n.count(a) == k, (a[:90], n.count(a)); n = n.replace(a, b)
    def swap(a, b, new):      # everything from marker a up to marker b
        nonlocal n
        assert n.count(a) == 1, (a[:90], n.count(a))
        i = n.index(a); j = n.index(b, i); n = n[:i] + new + n[j:]
    # ---------- نام کتاب، ذخیره‌ها، اندازهٔ متن ----------
    rep("P='neuro-book:v1:'", "P='lawrence-2025:v1:'")
    rep("var LET=['الف','ب','ج','د'], root=", "var root=")
    rep("var FS=[10.5,11.5,12.5,13.5,15,16,17,18.5,20], FSM=[11.5,12.5,13.5,14.5,16,17,18,19.5,21];\nif(S.fs===null)S.fs=Math.max(0,Math.min(3,+load('fs',1)||0))+1;",
        "var FS=[10,11,12,13,14,15,16,17.5,19], FSM=[11,12,13,14,15,16,17,18.5,20];\nif(S.fs===null)S.fs=4;")
    swap("function topicTitle(tp)", "function norm(s)", between(g, "function topicTitle(tp)", "/* ---------- font / quiz mode"))
    rep("function norm(s)", "function optName(i){return 'گزینهٔ '+fa(i+1)}\nfunction norm(s)")
    n = n.replace("LET[t.c]", "optName(t.c)"); assert 'LET' not in n.replace('DELET', '')
    # تم: روز/شب قبلی کتاب (کلید theme) تا وقتی خودش عوض نکرده می‌ماند
    rep("function applyTheme(t){root.setAttribute('data-theme',t)}", "function applyTheme(t){root.setAttribute('data-theme',t);root.classList.toggle('day',t==='light')}")
    rep("(function(){var t=S.theme||((window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light');applyTheme(t)})();",
        "(function(){var o=null;try{o=localStorage.getItem('theme')}catch(e){}applyTheme(S.theme||(o==='day'?'light':'dark'))})();")
    # ---------- تست‌ها ----------
    rep("var testEls=$$('.q'), T={};\ntestEls.forEach(function(el){T[el.id]={el:el,id:el.id,c:+el.getAttribute('data-a'),o:$$('.opts li',el),ch:el.id.split('-')[0],topic:null}});\nBOOK.forEach(function(ch){ch.topics.forEach(function(tp){var s=document.getElementById(tp.id);if(s)$$('.q',s).forEach(function(q){T[q.id].topic=tp.id})})});",
        "var testEls=$$('main .q'), T={};\n" + between(g, "testEls.forEach(function(el){var tp=el.closest", "function chStats"))
    swap("var tpCache={};", "/* ---------- toc component", between(g, "var tpQ={};", "/* ---------- toc (accordion"))
    rep("  box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))});\n}\nfunction curChapter",
        "}\n[$('#tocl'),$('#dTocl')].forEach(function(box){box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))})});\nfunction curChapter")
    rep("n:t.el.querySelector('.qn').textContent,snip:plain(t.el.querySelector('.q-stem')", "n:plain(t.el.querySelector('.qn').textContent),snip:plain(t.el.querySelector('.stem')")
    rep("i.tp.t+' · تست '+i.n", "(i.tp?i.tp.t+' · ':'')+i.n")
    rep("if(!ok)t.o[pick].classList.add('o-no')", "if(!ok&&t.o[pick])t.o[pick].classList.add('o-no')")
    rep("var el=t.el;if(el.classList.contains('answered'))return;\n  el.classList.add('answered');", "var el=t.el;if(el.classList.contains('answered')||!t.o[t.c])return;\n  el.classList.add('answered');")
    rep("var anchor=$('.exp',el)||$('.key',el);", "var anchor=$('.ans',el);")
    swap("  var sh=document.createElement('button');sh.type='button';sh.className='q-show ui'", "  var st=$('.star',el);", "  var sh=$('button.show',el);if(sh)sh.addEventListener('click',function(){setAnswer(t,-1)});\n")
    rep("p.textContent=plain(t.el.querySelector('.q-stem').textContent)", "p.textContent=plain(t.el.querySelector('.stem').textContent)")
    rep("var n=t.el.querySelector('.qn').textContent;", "var n=plain(t.el.querySelector('.qn').textContent);")
    rep("<a href=\"#'+id+'\">تست '+n+'</a>", "<a href=\"#'+id+'\">'+n+'</a>")
    rep("li.textContent=plain(o.textContent);", "li.textContent=fa(i+1)+') '+plain(o.textContent);")
    # ---------- جای مطالعه: قدم‌های الگوریتم، کادرها و کارت‌ها هم واحدند ----------
    rep("var PSEL='h2,h3,h4,p,li,tr,caption,.q-top'", "var PSEL='h2,h3,h4,p,li,tr,caption,.qh,.st,.damrow,.box,.case,.warnline,.node,.ti,.chip,.split>div,.cards>div,.tt,.sub2,.gt'")
    # ---------- هایلایت ----------
    BLK = "li,p,td,th,caption,h1,h2,h3,h4,.st,.split>div,.cards>div,.node,.dn,.lab,.ti,.chip,.damrow,.box,.case,.warnline,.ttl,.sub2,.ssh,.gt,.sub"
    rep("var HEADSEL='h3,h4,.algo>.t';\nvar ATTSEL='.tw,.tw-pair,table,.flow,.algo';",
        "var HEADSEL='h3,h4,.algo>.ttl,.sub2,.ssh,.gt';\nvar ATTSEL='.tw,table,.flow,.algo';\nvar HD3='h3,.ssh',HD4='h4,.sub2,.gt';")
    rep("""  if(el.closest('td,th'))return null;
  var blk=el.closest(HEADSEL)||el.closest('p,li,div,h2');if(!blk||blk.tagName==='H2'||blk.closest('.tests'))return null;
  if(!blk.matches(HEADSEL)&&plain(blk.textContent).length>160)return null;
  var nx=blk.nextElementSibling;while(nx&&nx.matches('.ckp,br,p.ref,.unote,.un-slot'))nx=nx.nextElementSibling;
  if(nx&&nx.matches(ATTSEL))return nx;""",
"""  if(el.closest('td,th'))return null;
  var blk=el.closest(HEADSEL)||el.closest('""" + BLK + """');if(!blk||blk.closest('.q'))return null;
  /* a table or flowchart comes along with its title; a line of text brings it only when it ends in a colon */
  if(!blk.matches(HEADSEL)&&!(blk.tagName==='P'&&/[:：]$/.test(plain(blk.textContent))))return null;
  if(blk.matches('.ttl'))return blk.parentElement;
  if(blk.matches('.ssh'))return null;
  var nx=blk.nextElementSibling;while(nx&&nx.matches('.ckp,br,.pre,.cbk,.unote,.un-slot'))nx=nx.nextElementSibling;
  if(nx&&nx.matches(ATTSEL))return nx;""")
    rep("if(!k||m.closest('caption')){m.replaceWith", "if(!k||m.closest('caption,.ttl')){m.replaceWith")
    rep("return m.closest('li,p,td,th,caption,h2,h3,h4,.dam,.note')||m.parentElement", "return m.closest('" + BLK + "')||m.parentElement")
    # جدول‌های این کتاب caption ندارند: تیترشان h3/h4 بالای جدول است
    rep("if(!r.att||!r.m0.closest('caption'))return;var t=r.att.tagName==='TABLE'?r.att:r.att.querySelector('table');if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});",
        "var t=r.att;if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});")
    rep("var t=r.m0.closest('table');if(!t||!TB.has(t)||r.m0.closest('caption'))return true;TB.get(t).inn.push(r);return false});",
        "var t=r.m0.parentElement;if(r.bx)t=r.m0;while(t&&!TB.has(t))t=t.parentElement;if(!t)return true;TB.get(t).inn.push(r);return false});")
    rep("out.push(ind+'   هایلایت‌شده در این جدول:')", "out.push(ind+'   هایلایت‌شده در همین '+(g.att.querySelector('table')||g.att.tagName==='TABLE'?'جدول':'فلوچارت')+':')")
    rep("function headsOf(sec){return $$('h3,h4',sec).filter(function(h){return !h.closest('.ui,.q')})}", "function headsOf(sec){return $$(HD3+','+HD4,sec).filter(function(h){return !h.closest('.ui,.q')})}")
    rep("hd=el.closest('h2,h3,h4'),al=el.closest('.algo');\n  if(hd&&hd.tagName!=='H4')return out;", "hd=el.closest('h1,h2,'+HD3+','+HD4),al=el.closest('.algo');\n  if(hd&&!hd.matches(HD4))return out;")
    rep("if(h.tagName==='H3'){h3=h;h4=null}else h4=h;return false});", "if(h.matches(HD3)){h3=h;h4=null}else h4=h;return false});")
    rep("var at=al&&$(':scope>.t',al);", "var at=al&&$(':scope>.ttl',al);")
    rep("if(q)out.push({t:'تست '+plain($('.qn',q).textContent)+(el.closest('.exp')?' (پاسخ)':''),k:'h'});",
        "if(q)out.push({t:plain($('.qn',q).textContent)+(el.closest('.ans')?' (پاسخ)':''),k:'h'});\n  var cb=el.closest('.st,.split>div,.cards>div'),cl=cb&&$(':scope>.k,:scope>.h',cb);if(cl&&!cl.contains(el)&&plain(cl.textContent))out.push({t:clip(cl.textContent,60),k:'h'});")
    rep("var hd=r.m0.closest('h3,h4');r.next=", "var hd=r.m0.closest(HD3+','+HD4);r.next=")
    rep("if(p&&p.closest('.cv-art'))", "") if "if(p&&p.closest('.cv-art'))" in n else None
    swap("function textNodes(){\n", "function textNodesIn(root,base)", between(g, "var REJ=", "function textNodesIn(root,base)").replace("'script,style,.ui,", "'script,style,.ui,#tocl,"))
    rep("if(!w.querySelector('table')&&w.tagName!=='TABLE'){var st=$$('.st',w);if(!st.length)return ['- '+plain(w.textContent)];var res=[];",
        "if(!w.querySelector('table')&&w.tagName!=='TABLE'){var st=$$('.st,.split>div,.node,.dn,.lab,.ti',w).filter(function(x){return !x.parentElement.closest('.st,.split>div,.node')&&/[^\\s⬇↓←→]/.test(x.textContent)});if(!st.length)return ['- '+plain(w.textContent)];var res=[];")
    # متن خروجی: <br> فاصله می‌شود و برچسب قدم/کارت با دونقطه از متنش جدا می‌ماند
    rep("var HEADSEL='h3,h4", "function ptx(el){var c=el.cloneNode(true);$$('.ui',c).forEach(function(x){x.remove()});$$('br',c).forEach(function(x){x.replaceWith(' ')});$$('.k,.h',c).forEach(function(x){if(x.nextSibling&&!/[:：؛]\\s*$/.test(x.textContent))x.after(': ')});return plain(c.textContent)}\nvar HEADSEL='h3,h4")
    rep("g.txt=g.bx?plain(m0.textContent):", "g.txt=g.bx?ptx(m0):")
    rep("return ['- '+plain(w.textContent)];var res=[];", "return ['- '+ptx(w)];var res=[];")
    rep("var t=plain(c.textContent);if(t)res.push('- '+t)", "var t=ptx(c);if(t)res.push('- '+t)")
    rep("o={t:plain(td.textContent),th:", "o={t:ptx(td),th:")
    rep("[].map.call(m0.cells,function(x){return plain(x.textContent)})", "[].map.call(m0.cells,ptx)")
    rep("function piece(ms){var txt='',h='',p=null;ms.forEach(function(m){if(p&&blockOf(p)!==blockOf(m)){", "function apart(a,b){if(blockOf(a)!==blockOf(b)||a.closest('.k,.h')!==b.closest('.k,.h'))return true;var r=document.createRange();r.setStartAfter(a);r.setEndBefore(b);return !!r.cloneContents().querySelector('br')}\nfunction piece(ms){var txt='',h='',p=null;ms.forEach(function(m){if(p&&apart(p,m)){")
    rep("var p=piece(ms);if(!p.txt)return;", "var p=piece(ms);if(!/[\\p{L}\\p{N}]/u.test(p.txt))return;")
    # ---------- جای‌خالی و تمرکز ----------
    rep("if(!b||b.closest('.tests,.pre'))return;", "if(!b||b.closest(CLZX))return;")
    rep("/* focus */\nvar UNIT='.ss .ssh,.shero,.blk>:not(ul):not(ol):not(.tw):not(.tw-pair):not(.ckp):not(.cbk),.blk>ul>li,.blk>ol>li,.tw caption,.tw tr,.q,.topic>h2,.th',",
        between(g, "var CLZX=", "document.addEventListener('click',function(e){if(!S.cloze)") + "/* focus */\n" +
        between(g, "var UNIT=", ";\nvar fxMates").replace('.topic>', '.blk>').replace('.blk>h2', '.topic>h2').replace(".blk>.box", ".tests-h,.blk>.tl .ti,.blk>.split>div,.blk>.warnline,.blk>.sumgrp,.blk>.box") + ",")
    # ---------- فلش‌کارت: نسخهٔ خود جراحی (نام کادرها و قدم‌های همین کتاب) ----------
    fc = between(g, "/* ---------- flashcards (true/false", "/* ---------- book figures: tap to enlarge")
    a = "e.target.closest('[data-del]');if(del)"; assert fc.count(a) == 1
    fc = fc.replace(a, "e.target.closest('#fcwList [data-del]');if(del)")
    swap("/* ---------- flashcards (two-choice", "/* ---------- figures: lazy load + viewer", fc)
    rep("$$('.fig img[data-src]')", "$$('.bookfig img[data-src]')")
    rep("closest('.fig-b');if(!b)return;var i=$('img',b);ld(i);", "closest('.bookfig img');if(!b)return;var i=b;ld(i);")
    # ---------- کادر نئونی: فهرست‌ها همان ترتیب قبلی، تا کادرهای ذخیره‌شده جابه‌جا نشوند ----------
    swap("var DMSEL='.dam,.note'", "function bxPaint(el,c)", between(g, "var DMSEL=", "function bxPaint(el,c)").replace("function bxKey", "/* the order of these lists is the key of the saved boxes: do not change it */\nfunction bxKey"))
    rep("&&!li.closest('.ui')&&!li.classList.contains('ar')", "&&!li.closest('.ui')")
    rep("var lb=t.closest('.l');", "var lb=t.closest('.dam');")
    rep("t.closest('li:not(.ar),'+DMSEL", "t.closest('li,'+DMSEL")
    rep("var NOHL='button,a,input,textarea,summary,.ui,.opts,.key,.chips,.fig,#fc';", "var NOHL='button,a,input,textarea,summary,.ui,.opts,.qz,.modebar,.legend,.bookfig,#fc,.cover,.booktoc,.toc';")
    rep(",.opts,.ui,.fig,.key,.chips';", ",.opts,.ui,.bookfig,.cover,.modebar,.toc';")
    rep("(a.closest('.ui')&&!a.classList.contains('chip'))", "(a.closest('.ui')&&!a.classList.contains('sgo'))")
    # ---------- نوت‌ها ----------
    rep("DK='lib-neuro-note-draft'", "DK='lib-surgery-note-draft'")
    rep("var CAND='h2,h3,h4,p,li,.tw,.tw-pair,.algo,.dam,.note,.fig,.q',BOXH='.q,.algo,.tw-pair,.tw,.dam,.note,.fig';",
        "var BOXH='.q,.algo,.flow,.tw,.tb,.damrow,.box,.case,.warnline,.bookfig,.cards,.split,.tl,.chips,.br,.sumgrp',CAND='h1,h2,h3,h4,p,li,.sub2,.ssh,'+BOXH;")
    rep("!h.matches('.th,.meta')", "!h.matches('.sumhero *,.toc *,.booktoc *')")
    rep("from.closest('tr,.st,.dam,.note')", "from.closest('tr,.st,.node,.ti,.chip,.split>div,.cards>div')")
    rep("$$('.ui,.ref',c)", "$$('.ui',c)")
    return n

if __name__ == '__main__':
    import sys
    print(len(engine(open(sys.argv[1]).read(), open(sys.argv[2]).read())))
