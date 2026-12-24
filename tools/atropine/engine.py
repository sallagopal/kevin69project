"""موتور کتاب «ارولوژی آتروپین (بازنویسی)»: اسکریپت بزرگ نورولوژی + نام‌ها و چیزهای خاص خود آتروپین
(کلید چندگزینه‌ای، کلید کادرها، انتقال هایلایت از آتروپین قبلی). هر جایگزینی باید دقیقاً یک بار پیدا شود، وگرنه خطا می‌دهد."""

def between(s, a, b):
    assert s.count(a) >= 1, a
    i = s.index(a); return s[i:s.index(b, i)]

# کوچک‌ترین تکه‌های متن: برای هایلایت، نوت و لیست‌ها
BLK = "li,p,td,th,caption,h1,h2,h3,h4,.node,.flab,.damrow,.warnline,.cards>div,.chip,.stem,.qsrc,.ansrow,.warn,.imp"
CLZX = ".sumhero,.node.main,.q,.pre,.ui,h1,h2,h3,h4,th,.toc,.tcap,.flab"
UNIT = (".blk>.pre,.blk>p,.blk>h4,.blk>ul>li,.blk>ol>li,.blk>.damrow,.blk>.warn,.blk>.imp,.blk>.cards>div,.blk>.chips,.flow .node,.flow .flab,.tw tr,"
        ".ss .ssh,.ss .static>p,.ss .tb tr,.ss .cards>div,.ss .chips,.ss .warnline,.sumhero,.q,.topic>h2,.tests-h")

ANT = """افقی/عمودی قدام/خلف اورژانسی/الکتیو اورژانس/الکتیو فوری/الکتیو نافذ/بلانت مدیال/لترال ممنوعه/مجازه پایدار/ناپایدار کامل/ناقص کامله/ناکامله اسیدی/قلیایی
هیپررفلکسی/آرفلکسی غالب/مغلوب سمپاتیک/پاراسمپاتیک دختر/پسر دخترها/پسرها دختربچه/پسربچه زن/مرد کودک/بزرگسال مقاوم/حساس موضعی/سیستمیک انسدادی/تحریکی همیشه/هرگز محیطی/ترانزیشنال
سمینوم/غیرسمینوم بولبار/پروستاتوممبرانوس پنایل/پنواسکروتال کم‌خطر/پرخطر وریدی/خوراکی داره/نداره آدرنال/هیپوفیز کورتیزول/آلدوسترون نارنجی/آبی رادیولوسنت/رادیواوپک برادی‌کاردی/تاکی‌کاردی
بزرگ‌تر/کوچک‌تر خارج/داخل نسبی/مطلق پارشیال/رادیکال ESWL/PCNL VCUG/RUG DMSA/DTPA MRI/CT پروتئوس/E.coli دردناک/بی‌درد راحت/سخت  هماتوژن/بالارونده صعودی/هماتوژن
هیپوگنادوتروپیک/هیپرگنادوتروپیک لازمه/لازم‌نیست سفت/شل متفاوت/یکسان تهاجمی/غیرتهاجمی اینگوینال/اسکروتال""".split()
ANT = ','.join("['%s','%s']" % tuple(x.split('/')) for x in ANT)

def engine(n, g):
    def rep(a, b, k=1):
        nonlocal n
        assert n.count(a) == k, (a[:90], n.count(a)); n = n.replace(a, b)
    def swap(a, b, new):
        nonlocal n
        assert n.count(a) == 1, (a[:90], n.count(a))
        i = n.index(a); j = n.index(b, i); n = n[:i] + new + n[j:]
    # ---------- نام کتاب، ذخیره‌ها، اندازهٔ متن ----------
    rep("P='neuro-book:v1:'", "P='uro-atr2:v1:'")
    rep("var LET=['الف','ب','ج','د'], root=", "var root=")
    # پله‌ها همان ۹ تای قبلی‌اند و هر پله تقریباً همان اندازهٔ قبل را نشان می‌دهد؛ فقط سه پلهٔ آخر بزرگ‌ترند
    rep("var FS=[10.5,11.5,12.5,13.5,15,16,17,18.5,20], FSM=[11.5,12.5,13.5,14.5,16,17,18,19.5,21];\nif(S.fs===null)S.fs=Math.max(0,Math.min(3,+load('fs',1)||0))+1;",
        "var FS=[9,10,10.8,11.6,12.5,13.4,14.5,16,18], FSM=[9.2,10.2,11.2,12,13,14,15.2,17,19];\nif(S.fs===null)S.fs=4;")
    swap("function topicTitle(tp)", "function norm(s)", between(g, "function topicTitle(tp)", "/* ---------- font / quiz mode"))
    rep("function norm(s)", between(g, "var LET=[", "function topicTitle(tp)") + "function norm(s)")
    # روز/شب قبلی کتاب (کلید uro-atr2:theme) می‌ماند تا وقتی خودش عوض کند
    rep("function applyTheme(t){root.setAttribute('data-theme',t)}", "function applyTheme(t){root.setAttribute('data-theme',t);root.classList.toggle('day',t==='light')}")
    rep("(function(){var t=S.theme||((window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light');applyTheme(t)})();",
        "(function(){var o=null;try{o=localStorage.getItem('uro-atr2:theme')}catch(e){}applyTheme(S.theme||(o==='dark'?'dark':'light'))})();")
    # ---------- تست‌ها: کلید می‌تواند دو گزینه داشته باشد یا اصلاً نباشد ----------
    rep("var testEls=$$('.q'), T={};\ntestEls.forEach(function(el){T[el.id]={el:el,id:el.id,c:+el.getAttribute('data-a'),o:$$('.opts li',el),ch:el.id.split('-')[0],topic:null}});\nBOOK.forEach(function(ch){ch.topics.forEach(function(tp){var s=document.getElementById(tp.id);if(s)$$('.q',s).forEach(function(q){T[q.id].topic=tp.id})})});",
        "var testEls=$$('main .q'), T={};\n" + between(g, "testEls.forEach(function(el){var tp=el.closest", "function chStats"))
    swap("var tpCache={};", "/* ---------- toc component", between(g, "var tpQ={};", "/* ---------- toc (accordion"))
    rep("  box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))});\n}\nfunction curChapter",
        "}\n[$('#tocl'),$('#dTocl')].forEach(function(box){box.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();closeDrawer();goTo(a.getAttribute('data-go'))})});\nfunction curChapter")
    rep("sd=ss.filter(function(x){return S.done&&S.done[x.id]}).length;", "sd=S.done&&S.done[tp.id+'-h'];")
    rep("(sd?'<span class=\"tk2\">✓'+fa(sd)+'/'+fa(ss.length)+'</span>':'')", "(sd?'<span class=\"tk2\">✓</span>':'')")
    rep("n:t.el.querySelector('.qn').textContent,snip:plain(t.el.querySelector('.q-stem')", "n:plain(t.el.querySelector('.qn').textContent),snip:plain(t.el.querySelector('.stem')")
    rep("(S.ans[id]!==undefined&&S.ans[id]>=0&&S.ans[id]!==T[id].c)", "(S.ans[id]!==undefined&&S.ans[id]>=0&&T[id].m.length&&T[id].m.indexOf(S.ans[id])<0)")
    swap("function counts(){", "function renderStats()", between(g, "function counts(){", "function renderStats()"))
    swap("/* ---------- quiz ---------- */", "/* ---------- topic positions", between(g, "/* ---------- quiz ---------- */", "/* ---------- topic positions"))
    assert 'refreshProgress()' not in n.replace('function refreshProgress(){}', '')
    # ---------- جای مطالعه ----------
    rep("var PSEL='h2,h3,h4,p,li,tr,caption,.q-top'", "var PSEL='h2,h3,h4,p,li,tr,.qh,.node,.flab,.damrow,.warnline,.cards>div,.chips'")
    # ---------- هایلایت ----------
    rep("var HEADSEL='h3,h4,.algo>.t';\nvar ATTSEL='.tw,.tw-pair,table,.flow,.algo';",
        "var HEADSEL='h3,h4,.tcap';\nvar ATTSEL='.tw,table,.flow,.cards';\nvar BLKS='" + BLK + "';\n"
        "/* the title line that stands right above a table or flowchart */\n"
        "function capOf(el){var w=el.closest('.tw,.flow'),p=w&&w.previousElementSibling;while(p&&p.matches('.ui'))p=p.previousElementSibling;return p&&p.matches('.tcap')?p:null}")
    swap("  if(el.closest('td,th'))return null;\n  var blk=el.closest(HEADSEL)", "function cleanClone(n)",
"""  if(el.closest('td,th,.q,.flow'))return null;
  var blk=el.closest(HEADSEL)||el.closest(BLKS);if(!blk||blk.matches('h1,h2')||blk.matches('.ssh'))return null;
  if(!blk.matches(HEADSEL)&&plain(blk.textContent).length>160)return null;
  var nx=blk.nextElementSibling;while(nx&&nx.matches('.ckp,br,.pre,.cbk,.unote,.un-slot'))nx=nx.nextElementSibling;
  return nx&&nx.matches('.tw,table,.flow')?nx:null}
""")
    rep("if(!k||m.closest('caption')){m.replaceWith", "if(!k){m.replaceWith")
    rep("return m.closest('li,p,td,th,caption,h2,h3,h4,.dam,.note')||m.parentElement", "return m.closest(BLKS)||m.parentElement")
    # جدول‌ها caption ندارند: تیترشان خط tcap بالای جدول است؛ تیترِ هایلایت‌شده هایلایت‌های داخل همان جدول/فلوچارت را هم در خودش جمع می‌کند
    rep("if(!r.att||!r.m0.closest('caption'))return;var t=r.att.tagName==='TABLE'?r.att:r.att.querySelector('table');if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});",
        "var t=r.att;if(t&&!TB.has(t)&&r.m0.closest(HEADSEL)){TB.set(t,r);r.inn=[]}});")
    rep("var t=r.m0.closest('table');if(!t||!TB.has(t)||r.m0.closest('caption'))return true;TB.get(t).inn.push(r);return false});",
        "var t=r.bx?r.m0:r.m0.parentElement;while(t&&!TB.has(t))t=t.parentElement;if(!t)return true;TB.get(t).inn.push(r);return false});")
    rep("out.push(ind+'   هایلایت‌شده در این جدول:')", "out.push(ind+'   هایلایت‌شده در همین '+(g.att.matches('.flow')?'فلوچارت':'جدول')+':')")
    rep("function clip(t,n)", "function hTxt(h){return plain(($('.tt',h)||h).textContent)}\nfunction clip(t,n)")
    rep("clip(h3.textContent,70)", "clip(hTxt(h3),70)")
    rep("if(tb&&tb.caption&&!el.closest('caption'))out.push({t:clip(tb.caption.textContent,90),k:'h'});\n  else{",
        "var cap=capOf(el);if(cap)out.push({t:clip(cap.textContent,90),k:'h'});\n  else{")
    rep("var at=al&&$(':scope>.t',al);if(at&&!at.contains(el))out.push({t:clip(at.textContent,70),k:'h'})}",
        "}\n  var fb=el.closest('.fb'),fl=fb&&$(':scope>.flab',fb);if(fl&&!fl.contains(el))out.push({t:clip(fl.textContent,60),k:'h'});\n  var cb=el.closest('.cards>div'),cl=cb&&$(':scope>.h',cb);if(cl&&!cl.contains(el))out.push({t:clip(cl.textContent,60),k:'h'});")
    rep("(el.closest('.exp')?' (پاسخ)':'')", "(el.closest('.ans')?' (پاسخ)':'')")
    swap("function textNodes(){\n", "function textNodesIn(root,base)", between(g, "var REJ=", "function textNodesIn(root,base)"))
    rep("  if(!w.querySelector('table')&&w.tagName!=='TABLE'){var st=$$('.st',w);if(!st.length)return ['- '+plain(w.textContent)];var res=[];\n    st.forEach(function(n){var c=n.cloneNode(true),sub=$$('li',c).map(function(x){return plain(x.textContent)});$$('ul,ol',c).forEach(function(x){x.remove()});var t=plain(c.textContent);if(t)res.push('- '+t);sub.forEach(function(x){res.push('   - '+x)})});return res}",
        "  if(!w.querySelector('table')&&w.tagName!=='TABLE'){var st=$$('.node,.flab,.cards>div',w),res=[],inb=false;if(!st.length)return ['- '+ptx(w)];\n    st.forEach(function(n){var t=ptx(n);if(!t)return;if(n.matches('.flab')){res.push('— '+t+':');return}res.push((n.closest('.fb')?'   - ':'- ')+t)});return res}")
    # متن خروجی: برچسب «از رفرنس» و «دام» از جمله جدا می‌ماند
    rep("var HEADSEL='h3,h4", "function ptx(el){var c=el.cloneNode(true);$$('.ui,.rf',c).forEach(function(x){x.remove()});$$('br',c).forEach(function(x){x.replaceWith(' ')});$$('.dam,.h,.cl',c).forEach(function(x){x.textContent=x.textContent.replace(/\\s*[:：]?\\s*$/,'')+': '});return plain(c.textContent)}\nvar HEADSEL='h3,h4")
    rep("g.txt=g.bx?plain(m0.textContent):", "g.txt=g.bx?ptx(m0):")
    rep("o={t:plain(td.textContent),th:", "o={t:ptx(td),th:")
    rep("[].map.call(m0.cells,function(x){return plain(x.textContent)})", "[].map.call(m0.cells,ptx)")
    rep("var p=piece(ms);if(!p.txt)return;", "var p=piece(ms);if(!/[\\p{L}\\p{N}]/u.test(p.txt))return;")
    # ---------- جای‌خالی و تمرکز ----------
    rep("if(!b||b.closest('.tests,.pre'))return;", "if(!b||b.closest('" + CLZX + "'))return;")
    rep("/* focus */\nvar UNIT='.ss .ssh,.shero,.blk>:not(ul):not(ol):not(.tw):not(.tw-pair):not(.ckp):not(.cbk),.blk>ul>li,.blk>ol>li,.tw caption,.tw tr,.q,.topic>h2,.th',",
        "/* focus */\nvar UNIT='" + UNIT + "',")
    rep(".filter(function(u){return !u.closest('.ui:not(.pre)')})", ".filter(function(u){return u.matches('.tests-h')||!u.closest('.ui:not(.pre)')})")
    # ---------- سؤال قبل از متن (h2 و h4) ----------
    pre = between(g, "/* pre-questions */", "/* answers saved earlier").replace("$$('h3[data-pre]')", "$$('.topic [data-pre]')")
    for a, b in (("<a href=\"#'+id+'\">'+n+'</a>", "<a href=\"#'+id+'\">تست '+n+'</a>"), ("(LET[i]||fa(i+1))+') '+plain(o.textContent)", "(LET[i]||fa(i+1))+') '+plain(($('.ot',o)||o).textContent)")):
        assert pre.count(a) == 1, a; pre = pre.replace(a, b)
    a = "h.parentNode.insertBefore(box,h.nextSibling);"; assert pre.count(a) == 1   # سؤالِ زیر تیتر مبحث، اولِ خود درسنامه می‌نشیند
    pre = pre.replace(a, "var bk=h.tagName==='H2'&&h.nextElementSibling;if(bk&&bk.matches('.blk'))bk.insertBefore(box,bk.firstChild);else h.parentNode.insertBefore(box,h.nextSibling);")
    swap("/* pre-questions */", "/* ---------- flashcards", pre + between(g, "/* answers saved earlier", "syncModes();") + "syncModes();\n\n")
    # ---------- فلش‌کارت ----------
    rep("$$('ul,ol,.ref,.l,.pre,.ckp,.ui',c)", "$$('ul,ol,.dam,.rf,.h,.pre,.ckp,.ui',c)")
    rep("return !b.closest('.tests,.pre,.ui,th,caption,.ref,h2,h3,h4,.chapter-head')&&b.closest('.blk,.algo,.dam,.note,.tw')", "return !b.closest('" + CLZX + "')&&b.closest('.blk,.ss .static')")
    rep("b.closest('li,p,td,.dam,.note,h4,.algo li.st')", "b.closest('li,p,td,.damrow,.warnline,.warn,.imp,.node,.cards>div,.chip')")
    rep("b.closest('li,p,td,.dam,.note,h4');return h&&", "b.closest('li,p,td,.damrow,.warnline,.warn,.imp,.node,.cards>div,.chip');return h&&")
    rep("cap=tw&&tw.querySelector('caption');", "cap=capOf(td);")
    rep("label=h?plain(h.textContent):''}", "label=h?hTxt(h):'';var ch=host.matches('.cards>div')&&$('.h',host),fb=host.closest('.fb'),fl=fb&&$('.flab',fb),cp=capOf(host);\n      if(cp)label=plain(cp.textContent);if(ch||fl)label=(label?label+' · ':'')+plain((ch||fl).textContent)}")
    rep("title=title||plain($('h2',sec).textContent).replace(/^[۰-۹\\d]+\\.\\s*/,'');", "title=title||topicTitle(sec);")
    # جفت‌های متضاد خود ارولوژی، و شکل محاوره‌ای («کمتره»، «نمی‌شه»)
    rep("['کودکان','بزرگسالان']]", "['کودکان','بزرگسالان']," + ANT + "]")
    rep("var w=toks[i];\n    if(ANT[w]){toks[i]=ANT[w];hit=true;break}",
        "var w=toks[i],w0=w.slice(0,-1);\n    if(ANT[w]){toks[i]=ANT[w];hit=true;break}if(/ه$/.test(w)&&ANT[w0]&&!/ه$/.test(ANT[w0])){toks[i]=ANT[w0]+(/ی$/.test(ANT[w0])||!/[اوه]$/.test(ANT[w0])?'ه':'');hit=true;break}")
    rep("function antonym(t){var toks=t.split(/(\\s+)/),hit=false;", "function antonym(t){var toks=t.split(/(\\s+)/),hit=false,z=toks.length-1;if(/^ن?می\u200c/.test(toks[z])){toks[z]=/^ن/.test(toks[z])?toks[z].slice(1):'ن'+toks[z];return toks.join('')}")
    rep("var an=antonym(x.t);if(an)return", "var an=antonym(x.t);if(an&&ctx.L.indexOf(an)<0&&ctx.R.indexOf(an)<0)return")
    rep("var p=q.t;if(used[p]||p===x.t)return;", "var p=q.t;if(used[p]||p===x.t||/^(ممنوعه|لازمه|هرگز|همیشه|اضافه)$/.test(p))return;")
    # مبحثی که نکتهٔ بولد کافی ندارد دکمهٔ فلش‌کارت هم ندارد
    rep("$$('section.topic').forEach(function(sec){var w=document.createElement('div');w.className='fcb ui';", "$$('section.topic').forEach(function(sec){if(!buildDeck(sec).length)return;var w=document.createElement('div');w.className='fcb ui';")
    # ---------- کادر نئونی: کلیدش متن خود کادر است؛ همان دو فهرست قبلی، تا کادرهای ذخیره‌شده جابه‌جا نشوند ----------
    swap("var DMSEL='.dam,.note'", "function bxPaint(el,c)", between(g, "var DMSEL=", "function bxPaint(el,c)").replace("var BXI=null", "\n/* the key of a saved box is its text and its place among equal ones: do not change these two lists */\nvar BXI=null"))
    rep("var k=bxKey(el);if(/-1$/.test(k))return;", "var k=bxKey(el);if(!k)return;")
    rep("&&!li.closest('.ui')&&!li.classList.contains('ar')", "&&!li.closest('.ui')")
    rep("var lb=t.closest('.l');", "var lb=t.closest('.dam');")
    rep("t.closest('li:not(.ar),'+DMSEL", "t.closest('li,'+DMSEL")
    rep("var NOHL='button,a,input,textarea,summary,.ui,.opts,.key,.chips,.fig,#fc';", "var NOHL='button,a,input,textarea,summary,.ui,.opts,#fc,.booktoc,.toc,.bookhero';")
    rep(",.opts,.ui,.fig,.key,.chips';", ",.opts,.ui,.toc,.bookhero';")
    rep("(a.closest('.ui')&&!a.classList.contains('chip'))", "(a.closest('.ui')&&!a.classList.contains('sgo'))")
    # ---------- نوت‌ها ----------
    rep("DK='lib-neuro-note-draft'", "DK='lib-uro2-note-draft'")
    rep("var CAND='h2,h3,h4,p,li,.tw,.tw-pair,.algo,.dam,.note,.fig,.q',BOXH='.q,.algo,.tw-pair,.tw,.dam,.note,.fig';",
        "var BOXH='.q,.flow,.tw,.tb,.damrow,.warnline,.warn,.imp,.cards,.chips',CAND='h1,h2,h3,h4,p,li,'+BOXH;")
    rep("while(w&&w.matches('.pre'))w=w.previousElementSibling;el=w;if(!el)return null}", "var bk0=w.parentElement;while(w&&w.matches('.pre'))w=w.previousElementSibling;el=w||(bk0.matches('.blk')?bk0.previousElementSibling:null);if(!el)return null}")
    rep("!h.matches('.th,.meta')", "!h.matches('.sumhero *,.toc *,.booktoc *,.bookhero *')")
    rep("from.closest('tr,.st,.dam,.note')", "from.closest('tr,.node,.cards>div,.chip')")
    rep("$$('.ui,.ref',c)", "$$('.ui',c)")
    # ---------- انتقال هایلایت از «آتروپین قبلی» ----------
    i = g.index("/* ---------- bring highlights over from the older edition"); j = g.index("\n})();", g.index("if(!M.done&&!M.off)setTimeout", i)) + 6
    rep("/* ---------- init ---------- */", g[i:j] + "\n/* ---------- init ---------- */")
    assert "neuro" not in n, n[n.index("neuro") - 60:][:120]
    return n
