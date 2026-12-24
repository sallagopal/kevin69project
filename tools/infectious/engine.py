"""موتور «بانک سؤال عفونی»: اسکریپت بزرگ نورولوژی + نام‌های خود کتاب عفونی.
engine(neuro_js, inf_js) متن اسکریپت تازه را برمی‌گرداند. هر جایگزینی باید دقیقاً یک بار پیدا شود، وگرنه خطا می‌دهد.
این کتاب بانک سؤال است: درسنامه داخل پاسخ سؤال‌هاست (.q > .ans > .exp)، پس «مال کجاست»، نوت و دو ستونه با همین حساب تنظیم شده‌اند."""

def between(s, a, b):
    i = s.index(a); return s[i:s.index(b, i)]

BOXES = '.damrow,.ntr,.mnm,.tip,.warn,.imp,.starbox,.opinion,.newblk,.remind,.xref,.note'
BLK = '.sn,li,p,td,th,caption,h1,h2,h3,h4,.xh,.tcap,.sumh,.sh,.bt,.fuh,.futitle,.abxh,.node,.tn,.troot,.an,.stem,.qsrc,.chip,.cards>div,.ti,.warnline,.sumhero,' + BOXES
HEAD = 'h3,h4,.xh,.sumh,.tcap,.sh,.bt,.callout-title,.simh,.futitle,.abxh,.slab'

def engine(n, g):
    def rep(a, b, k=1):
        nonlocal n
        assert n.count(a) == k, (a[:90], n.count(a)); n = n.replace(a, b)
    def swap(a, b, new):      # everything from marker a up to marker b
        nonlocal n
        assert n.count(a) == 1, (a[:90], n.count(a))
        i = n.index(a); j = n.index(b, i); n = n[:i] + new + n[j:]
    # ---------- نام کتاب، ذخیره‌ها، اندازهٔ متن، تم ----------
    rep("P='neuro-book:v1:'", "P='inf-qb:v1:'")
    rep("var LET=['الف','ب','ج','د'], root=", "var root=")
    # اندازهٔ گوشی همان پله‌های قبلی کتاب است تا چیزی برای او عوض نشود
    rep("var FS=[10.5,11.5,12.5,13.5,15,16,17,18.5,20], FSM=[11.5,12.5,13.5,14.5,16,17,18,19.5,21];\nif(S.fs===null)S.fs=Math.max(0,Math.min(3,+load('fs',1)||0))+1;",
        "var FS=[10.5,11.5,12.5,13.5,14.5,15.5,16.5,18,19.5], FSM=[11,12,13,14,15,16,17,18.5,20];\nif(S.fs===null)S.fs=4;")
    swap("function topicTitle(tp)", "function norm(s)", between(g, "var LET=['الف'", "\n/* ---------- font / quiz mode"))
    n = n.replace("LET[t.c]", "optName(t.c)"); assert n.count('LET[') == 1
    rep("function applyTheme(t){root.setAttribute('data-theme',t)}", "function applyTheme(t){root.setAttribute('data-theme',t);root.classList.toggle('day',t==='light')}")
    rep("(function(){var t=S.theme||((window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light');applyTheme(t)})();",
        "(function(){var o=null;try{o=localStorage.getItem('ib-theme')}catch(e){}applyTheme(S.theme||(o==='dark'?'dark':'light'))})();")
    # پرش به چیزی که داخل پاسخِ هنوز ندیده یا «پاسخ جزوه»ی بسته است: اول بازش می‌کند (جواب ثبت نمی‌شود)
    rep("var dt=el.closest('details.rc');if(dt)dt.open=true;",
        "var ps=el.closest('.pdfsec');if(ps&&!ps.classList.contains('open')&&!el.matches('.pdfsec')){ps.classList.add('open');var ph=$('.pdfh',ps);if(ph)ph.setAttribute('aria-expanded','true')}var qa=el.closest('.ans');if(qa)qa.closest('.q').classList.add('peekq');var dt=el.closest('details');if(dt)dt.open=true;")
    # ---------- تست‌ها ----------
    rep("var testEls=$$('.q'), T={};\ntestEls.forEach(function(el){T[el.id]={el:el,id:el.id,c:+el.getAttribute('data-a'),o:$$('.opts li',el),ch:el.id.split('-')[0],topic:null}});\nBOOK.forEach(function(ch){ch.topics.forEach(function(tp){var s=document.getElementById(tp.id);if(s)$$('.q',s).forEach(function(q){T[q.id].topic=tp.id})})});",
        between(g, "var testEls=$$('main .q')", "function chStats").rstrip('\n'))
    swap("var tpCache={};", "/* ---------- toc component", between(g, "var tpQ={};", "/* ---------- toc (accordion"))
    rep("+fa(st[0])+' تست'+", "+fa(st[0])+' سؤال'+")
    rep("sd=ss.filter(function(x){return S.done&&S.done[x.id]}).length;", "sd=S.done&&S.done[tp.id+'-h'];")
    rep("'<span class=\"tk2\">✓'+fa(sd)+'/'+fa(ss.length)+'</span>'", "'<span class=\"tk2\">✓</span>'")
    rep("  box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))});\n}\nfunction curChapter",
        "}\n[$('#tocl'),$('#dTocl')].forEach(function(box){box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))})});\nfunction curChapter")
    rep("tp=ch.topics.filter(function(x){return x.id===t.topic})[0];\n  return {ch:ch,tp:tp,n:t.el.querySelector('.qn').textContent,snip:plain(t.el.querySelector('.q-stem')",
        "tp=ch?ch.topics.filter(function(x){return x.id===t.topic})[0]:null;\n  return {ch:ch,tp:tp,n:plain(t.el.querySelector('.qn').textContent),snip:plain(t.el.querySelector('.stem')")
    rep("i.tp.t+' · تست '+i.n", "(i.tp?i.tp.t+' · ':'')+'سؤال '+i.n")
    n = n.replace('هنوز تستی نشان‌دار نکرده‌ای.<br>روی نشانکِ بالای هر تست بزن.', 'هنوز سؤالی نشان‌دار نکرده‌ای.<br>روی نشانکِ بالای هر سؤال بزن.')
    swap("function setAnswer(t,pick,silent){", "var tocTimer=null;", between(g, "function setAnswer(t,pick,silent){", "var tocTimer=null;"))
    swap("testEls.forEach(function(el){\n  var t=T[el.id];", "$('#swQuiz').addEventListener", between(g, "testEls.forEach(function(el){\n  var t=T[el.id];", "$('#swQuiz').addEventListener") +
         "testEls.forEach(function(el){syncStar(el);if(S.ans[el.id]!==undefined&&S.ans[el.id]!==null)setAnswer(T[el.id],S.ans[el.id],true)});\n")
    rep("function syncPre(id){if(!PRE)return;", "function syncPre(id){if(!PRE||!T[id])return;")
    rep("p.textContent=plain(t.el.querySelector('.q-stem').textContent)", "p.textContent=plain(t.el.querySelector('.stem').textContent)")
    # ---------- جای مطالعه: کادرها و کارت‌ها هم واحدند ----------
    rep("var PSEL='h2,h3,h4,p,li,tr,caption,.q-top'", "var PSEL='h2,h3,h4,p,li,tr,caption,.qh,.sn,.xh,.sumh,.tcap,.abxh,.node,.tn,.chip,.cards>div,.ti,.warnline,.sumhero," + BOXES + "'")
    # ---------- هایلایت ----------
    rep("var HEADSEL='h3,h4,.algo>.t';\nvar ATTSEL='.tw,.tw-pair,table,.flow,.algo';",
        """function ptx(el){var c=el.cloneNode(true);$$('.ui,.hyx',c).forEach(function(x){x.remove()});$$('br',c).forEach(function(x){x.replaceWith(' ')});$$('.h,.slab,.dam,.starlab,.oplab,.abl,.abv',c).forEach(function(x){if(x.nextSibling&&!/[:：؛؟]\\s*$/.test(x.textContent))x.after(': ')});return plain(c.textContent)}
var HEADSEL='""" + HEAD + """';
var ATTSEL='.tw,table,.flow,.split,.split3,.ladder,.abx,.tscroll';
var HD3='h3.sub,.ssh',HD4='h4,.xh,.sumh,.sh,.futitle';
function hdT(h){return (h.matches('.ssh')&&$('.tt',h)||h).textContent}""")
    rep("var blk=el.closest(HEADSEL)||el.closest('p,li,div,h2');if(!blk||blk.tagName==='H2'||blk.closest('.tests'))return null;\n  if(!blk.matches(HEADSEL)&&plain(blk.textContent).length>160)return null;\n  var nx=blk.nextElementSibling;while(nx&&nx.matches('.ckp,br,p.ref,.unote,.un-slot'))",
        """if(el.closest('.node,.tn,.troot,.step,.chip,.cards>div,.warnline'))return null;
  var blk=el.closest(HEADSEL)||el.closest('p,li,div,h2');if(!blk||blk.tagName==='H2'||blk.closest('.qcard'))return null;
  if(blk.classList.contains('slab'))blk=blk.parentElement;
  /* a table or flowchart comes along with its title; a line of text counts as a title only when it is short and is not a whole sentence */
  if(!blk.matches(HEADSEL)){var bt=ptx(blk);if(!/[:：]$/.test(bt)&&(bt.length>110||/[.!؟?]$/.test(bt)))return null}
  var nx=blk.nextElementSibling;while(nx&&nx.matches('.ckp,.cbk,br,.unote,.un-slot'))""")
    rep("if(!k||m.closest('caption')){m.replaceWith", "if(!k){m.replaceWith")
    rep("return m.closest('li,p,td,th,caption,h2,h3,h4,.dam,.note')||m.parentElement", "return m.closest('" + BLK + "')||m.parentElement")
    # جدول‌های این کتاب caption ندارند: تیترشان خط یا سرتیتر بالای جدول است
    rep("if(!r.att||!r.m0.closest('caption'))return;var t=r.att.tagName==='TABLE'?r.att:r.att.querySelector('table');if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});",
        "var t=r.att;if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});")
    rep("var t=r.m0.closest('table');if(!t||!TB.has(t)||r.m0.closest('caption'))return true;TB.get(t).inn.push(r);return false});",
        "var t=r.bx?r.m0:r.m0.parentElement;while(t&&!TB.has(t))t=t.parentElement;if(!t)return true;TB.get(t).inn.push(r);return false});")
    rep("out.push(ind+'   هایلایت‌شده در این جدول:')", "out.push(ind+'   هایلایت‌شده در همین '+(g.att.querySelector('table')||g.att.tagName==='TABLE'?'جدول':'بخش')+':')")
    # «مال کجاست»: سرتیترهای داخل پاسخ فقط برای همان سؤال حساب‌اند
    rep("function headsOf(sec){return $$('h3,h4',sec).filter(function(h){return !h.closest('.ui,.q')})}", "function headsOf(sec){return $$(HD3+','+HD4,sec).filter(function(h){return !h.closest('.ui')})}")
    rep("hd=el.closest('h2,h3,h4'),al=el.closest('.algo');\n  if(hd&&hd.tagName!=='H4')return out;", "hd=el.closest('h1,h2,'+HD3+','+HD4),al=null;\n  if(hd&&!hd.matches(HD4))return out;\n  if(q)out.push({t:'سؤال '+plain($('.qn',q).textContent)+(el.closest('.pdfsec')?' (پاسخ جزوه)':el.closest('.ans')?' (پاسخ)':''),k:'h'});")
    rep("if(h===hd||!(h.compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING))return true;if(h.tagName==='H3'){h3=h;h4=null}else h4=h;return false});",
        "if(h===hd||!(h.compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING))return true;if(h.closest('.q')!==q&&(q||h.closest('.q')))return false;var bx=h.closest('.sum,.xbox,.fu,'+DMSEL);if(bx&&!bx.contains(el))return false;if(h.matches(HD3)){h3=h;h4=null}else h4=h;return false});")
    rep("if(h4&&!hd&&!q)out.push(", "if(h4&&!hd)out.push(")
    rep("out.push({t:clip(h3.textContent,70),k:'h'})", "out.push({t:clip(hdT(h3),70),k:'h'})")
    rep("  if(q)out.push({t:'تست '+plain($('.qn',q).textContent)+(el.closest('.exp')?' (پاسخ)':''),k:'h'});\n",
        "  var cb=el.closest('.cards>div'),cl=cb&&$(':scope>.h',cb);if(cl&&!cl.contains(el)&&plain(cl.textContent))out.push({t:clip(cl.textContent,60),k:'h'});\n")
    rep("var hd=r.m0.closest('h3,h4');r.next=", "var hd=r.m0.closest(HD3+','+HD4);r.next=")
    J = lambda s: s.replace("#modal,#fc,.fab'", "#modal,#fc,#noteEd,.fab'")
    swap("function textNodes(){\n", "function textNodesIn(root,base)", J(between(g, "var REJ=", "function textNodesIn(root,base)")))
    # جابه‌جایی هایلایت‌های ذخیره‌شده با نسخه‌های قبلی کتاب (جدول MV) مال خود این کتاب است
    swap("(function initHl(){", "var NAMES=", between(g, "/*MV*/", "var NAMES="))
    rep("el.closest('#hlbar,#drawer,.fab,#modal,.ui')", "el.closest('#hlbar,#drawer,.fab,#modal,#fc,.ui')")
    swap("  if(!w.querySelector('table')&&w.tagName!=='TABLE'){", "  var out=[];$$(w.tagName==='TABLE'",
         between(g, "  if(!w.querySelector('table')&&w.tagName!=='TABLE'){", "  var out=[];$$(w.tagName==='TABLE'").replace("plain(n.textContent)", "ptx(n)"))
    rep("g.txt=g.bx?plain(m0.textContent):", "g.txt=g.bx?ptx(m0):")
    rep("o={t:plain(td.textContent),th:", "o={t:ptx(td),th:")
    rep("[].map.call(m0.cells,function(x){return plain(x.textContent)})", "[].map.call(m0.cells,ptx)")
    rep("function piece(ms){var txt='',h='',p=null;ms.forEach(function(m){if(p&&blockOf(p)!==blockOf(m)){",
        "var LBL='.h,.slab,.ol,.ot,.al,.av,.abl,.abv,.dam,.starlab,.oplab,.stem,.qsrc,.qtl,.qt1';\nfunction apart(a,b){if(blockOf(a)!==blockOf(b)||a.closest(LBL)!==b.closest(LBL))return true;var r=document.createRange();r.setStartAfter(a);r.setEndBefore(b);return !!r.cloneContents().querySelector('br')}\nfunction piece(ms){var txt='',h='',p=null;ms.forEach(function(m){if(p&&apart(p,m)){")
    rep("var p=piece(ms);if(!p.txt)return;", "var p=piece(ms);if(!/[\\p{L}\\p{N}]/u.test(p.txt))return;")
    # ---------- جای‌خالی و تمرکز ----------
    rep("if(!b||b.closest('.tests,.pre'))return;", "if(!b||b.closest(CLZX))return;")
    rep("/* focus */\nvar UNIT='.ss .ssh,.shero,.blk>:not(ul):not(ol):not(.tw):not(.tw-pair):not(.ckp):not(.cbk),.blk>ul>li,.blk>ol>li,.tw caption,.tw tr,.q,.topic>h2,.th',",
        between(g, "var CLZX=", "document.addEventListener('click',function(e){if(!S.cloze)") + "/* focus */\n" +
        between(g, "var UNIT=", ";\nvar fxMates").replace(':not(.xbox):not(.note),.ans>', ':not(.xbox):not(.note):not(.cbk):not(.pdfsec),.pdfsec>:not(.tw):not(ul):not(ol):not(.cbk),.pdfsec>ul>li,.pdfsec>ol>li,.pdfsec>.tw tr,.ans>', 1) + ",")
    # ---------- فلش‌کارت: از کلمه‌های بولد پاسخ‌ها؛ پیش‌فرض خاموش (برای این کتاب گفته بود فلش‌کارت نمی‌خواهد) ----------
    rep("$$('ul,ol,.ref,.l,.pre,.ckp,.ui',c)", "$$('ul,ol,.dam,.starlab,.oplab,.nb,.hyx,.pre,.ckp,.ui',c)")
    rep("return !b.closest('.tests,.pre,.ui,th,caption,.ref,h2,h3,h4,.chapter-head')&&b.closest('.blk,.algo,.dam,.note,.tw')});",
        "return !b.closest(CLZX+',.futitle,.simh,.abl,.abv,.pdfh,.troot')&&b.closest('.exp,.ans,.fu,.ss')});")
    rep("if(t.length<2||t.length>45)return;", "if(t.length<2||t.length>45||/[:：]\\s*$/.test(raw))return;")
    rep("var host=b.closest('li,p,td,.dam,.note,h4,.algo li.st');if(!host)return;", "var host=b.closest('.sn,li,p,td,.node,.chip,.cards>div,.warnline," + BOXES + "');if(!host)return;")
    rep("hk=0;\n  while((n=walker.nextNode())){if(n.tagName==='H3'||n.tagName==='H4')hk++;", "hk=0;\n  while((n=walker.nextNode())){if(n.tagName==='H3'||n.tagName==='H4'||n.matches('.q,.xh'))hk++;")
    rep("cap=tw&&tw.querySelector('caption');", "cap=null;")
    rep("else{var h=null;$$('h3,h4',sec).forEach(function(e){if(e.compareDocumentPosition(host)&Node.DOCUMENT_POSITION_FOLLOWING)h=e});label=h?plain(h.textContent):''}",
        "else{var h=null,hq=host.closest('.q');$$(HD3+','+HD4,sec).forEach(function(e){if(e.closest('.q')===hq&&e.compareDocumentPosition(host)&Node.DOCUMENT_POSITION_FOLLOWING)h=e});label=h?plain(hdT(h)):''}")
    rep("title=title||plain($('h2',sec).textContent).replace(/^[۰-۹\\d]+\\.\\s*/,'');", "title=title||topicTitle(sec);")
    rep("var h=b.closest('li,p,td,.dam,.note,h4');return h&&", "var h=b.closest('.sn,li,p,td,.node,.chip,.cards>div,.warnline," + BOXES + "');return h&&")
    rep("$$('section.topic').forEach(function(sec){var w=document.createElement('div');w.className='fcb ui';", "S.fcOn=load('fcOn',false);function syncFcOn(){body.classList.toggle('fc-on',!!S.fcOn);$('#swFcOn').setAttribute('aria-pressed',!!S.fcOn)}\n$('#swFcOn').addEventListener('click',function(){S.fcOn=!S.fcOn;save('fcOn',S.fcOn);syncFcOn();toast(S.fcOn?'فلش‌کارت آخر هر مبحث اومد':'فلش‌کارت خاموش شد')});syncFcOn();\n$$('section.topic').forEach(function(sec){if(NOFC[sec.id])return;var w=document.createElement('div');w.className='fcb ui';")
    rep("var FC=load('fc',{}),", "var NOFC={};(window.NOFC||[]).forEach(function(k){NOFC[k]=1});window.__deck=function(id){return buildDeck(document.getElementById(id))};\nvar FC=load('fc',{}),")
    # ---------- عکس‌ها ----------
    rep("$$('.fig img[data-src]')", "$$('.bookfig img[data-src]')")
    rep("closest('.fig-b');if(!b)return;var i=$('img',b);ld(i);", "closest('.bookfig img');if(!b)return;var i=b;ld(i);")
    # ---------- کادر نئونی: کلیدها همان متنِ خود کادر، پس کادرهای ذخیره‌شده جابه‌جا نمی‌شوند ----------
    swap("var DMSEL='.dam,.note'", "function bxPaint(el,c)", between(g, "var DMSEL=", "function bxPaint(el,c)")
         .replace("var BXI=null;", "/* the key of a saved box is the text of the box: do not change these lists or the key */\nfunction bxT(el){if(el.querySelector('.unote,.un-slot')){el=el.cloneNode(true);$$('.unote,.un-slot',el).forEach(function(x){x.remove()})}return plain(el.textContent).slice(0,60)}\nvar BXI=null;")
         .replace("var b=el.tagName+'|'+plain(el.textContent).slice(0,60),", "var b=el.tagName+'|'+bxT(el),"))
    assert 'bxT(el),' in n
    rep("Object.keys(S.box).forEach(function(k){var el=bxEl(k);if(el)bxPaint(el,S.box[k])});\nfunction toggleBox", "if(Object.keys(S.box).length)Object.keys(S.box).forEach(function(k){var el=bxEl(k);if(el)bxPaint(el,S.box[k])});\nfunction toggleBox")
    rep("if(/-1$/.test(k))return;", "if(!k)return;")
    rep("&&!li.closest('.ui')&&!li.classList.contains('ar')", "&&!li.closest('.ui')")
    rep("var lb=t.closest('.l');", "var lb=t.closest('.dam');")
    rep("t.closest('li:not(.ar),'+DMSEL", "t.closest('li,'+DMSEL")
    rep("var NOHL='button,a,input,textarea,summary,.ui,.opts,.key,.chips,.fig,#fc';", between(g, "var NOHL=", "\n").replace(",.bookhero'", ",.bookhero,.pdfh,#fc'"))
    rep("function wide(t){var tw=t.closest('.tw');", "function wide(t){var tw=t.closest('.tw,.tscroll');")
    rep(",.opts,.ui,.fig,.key,.chips';", ",.opts,.ui,.bookfig,.pdfh';")
    rep("(a.closest('.ui')&&!a.classList.contains('chip'))", "(a.closest('.ui')&&!a.classList.contains('sgo'))")
    # ---------- نوت‌ها: داخل پاسخ، زیر همان خط یا کادر می‌نشینند ----------
    rep("DK='lib-neuro-note-draft'", "DK='lib-infectious-note-draft'")
    rep("var CAND='h2,h3,h4,p,li,.tw,.tw-pair,.algo,.dam,.note,.fig,.q',BOXH='.q,.algo,.tw-pair,.tw,.dam,.note,.fig';",
        "var BOXH='.qcard,.tw,.tb,.tscroll,.flow,.split,.split3,.ladder,.abx,.ansrow,.qtopic,.bookfig,.cards,.chips,.tl,.warnline,.sumhero," + BOXES + "',CAND='h1,h2,h3,h4,p,li,.xh,.sumh,.tcap,.fuh,.futitle,.bt,.sh,.pdfh,'+BOXH;")
    rep("!h.matches('.th,.meta')", "!h.matches('.toc *,.chmap *,.pdfh')")
    rep("from.closest('tr,.st,.dam,.note')", "from.closest('tr,.node,.tn,.step,li,.cards>div,.chip,.ti')")
    rep("$$('.ui,.ref',c)", "$$('.ui',c)")
    rep("(n.lost?' · جای دقیقش پیدا نشد':'')", "(x.closest('.q')?' · سؤال '+plain($('.qn',x.closest('.q')).textContent):'')+(n.lost?' · جای دقیقش پیدا نشد':'')")
    for bad in ('.q-stem', '.q-top', '.tw-pair', 'neuro'): assert bad not in n, bad
    return n

if __name__ == '__main__':
    import sys
    print(len(engine(open(sys.argv[1]).read(), open(sys.argv[2]).read())))
