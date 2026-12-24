"""موتور «کتاب تست تکمیلی چشم‌پزشکی»: موتور جراحی لارنس (که خودش اسکریپت نورولوژی با نام‌های قالب درسنامه/کارت است) + فرق‌های همین کتاب:
گزینه‌های الف/ب/ج/د، کارت‌های .hcard، کادرهای .ebox / .nbox، ردیف عکس .figrow و برچسب‌های «رفرنس/تصحیح/خارج از دو کتاب»."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lawrence'))
import importlib.util
_s = importlib.util.spec_from_file_location('lawrence_engine', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lawrence', 'engine.py'))
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
between = _m.between
P = 'eye-testbook:v1:'

def engine(neuro_js, eye_js):
    n = _m.engine(neuro_js, eye_js)
    def rep(a, b, k=1):
        nonlocal n
        assert n.count(a) == k, (a[:90], n.count(a)); n = n.replace(a, b)
    rep("P='lawrence-2025:v1:'", "P='%s'" % P)
    rep("DK='lib-surgery-note-draft'", "DK='lib-eye-note-draft'")
    # ---------- گزینه‌ها با حرف ----------
    rep("function optName(i){return 'گزینهٔ '+fa(i+1)}", "var LET=['الف','ب','ج','د','ه','و'];function optName(i){return 'گزینهٔ '+(LET[i]||fa(i+1))}")
    rep("li.textContent=fa(i+1)+') '+plain(o.textContent);", "li.textContent=(LET[i]||fa(i+1))+') '+plain(o.textContent);")
    # ---------- برچسب «رفرنس – فصل ۲» جزو اسم مبحث نیست ----------
    rep("$$('.n',c).forEach(function(x){x.remove()});return plain(c.textContent)}var b=$('.sumhero b',tp)",
        "$$('.n,.lbl',c).forEach(function(x){x.remove()});return plain(c.textContent)}var b=$('.sumhero b',tp)")
    # ---------- جای مطالعه ----------
    rep(".tt,.sub2,.gt'", ".tt,.sub2,.gt,.ebox,.ebox-t,.box-t,.kv,figcaption,summary'")
    # ---------- هایلایت: کادرها هم بلوک متن‌اند ----------
    rep(".warnline,.ttl,.sub2,.ssh,.gt,.sub'", ".warnline,.ttl,.sub2,.ssh,.gt,.sub,.ebox-t,.box-t,.ebox,.kv,figcaption,.qex'", 2)
    rep("var HEADSEL='h3,h4,.algo>.ttl,.sub2,.ssh,.gt';", "var HEADSEL='h3,h4,.algo>.ttl,.sub2,.ssh,.gt,.ebox-t,.box-t';")
    # عنوان داخل یک کارت فقط سرنویسِ همان کارت است، نه متن بعد از کارت
    rep("if(h===hd||!(h.compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING))return true;",
        "if(h===hd||!(h.compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING))return true;var hc=h.closest('.hcard,.ss');if(hc&&!hc.contains(el))return false;")
    rep("var cb=el.closest('.st,.split>div,.cards>div'),cl=cb&&$(':scope>.k,:scope>.h',cb);", "var cb=el.closest('.st,.split>div,.cards>div,.ebox'),cl=cb&&$(':scope>.k,:scope>.h,:scope>.ebox-t',cb);")
    # سرنویسِ «مال کجاست» بدون برچسب «رفرنس» و شمارهٔ چسبیدهٔ بخش جمع‌بندی
    rep("function ctxOf(el,HS){", "function ttx(h){var c=h.cloneNode(true);$$('.lbl,.ic,.ui',c).forEach(function(x){x.remove()});return plain(c.textContent)}\nfunction ctxOf(el,HS){")
    rep("if(h3)out.push({t:clip(h3.textContent,70),k:'h'});if(h4&&!hd&&!q)out.push({t:clip(h4.textContent,70),k:'h'});", "if(h3)out.push({t:clip(ttx(h3),70),k:'h'});if(h4&&!hd&&!q)out.push({t:clip(ttx(h4),70),k:'h'});")
    rep("label=h?plain(h.textContent):''}", "label=h?ttx(h):''}")
    # ---------- کادر نئونی: کادرهای این کتاب فهرست جدا (e) دارند تا شمارهٔ کادرهای ذخیره‌شده عوض نشود ----------
    rep("var ALLTR=$$('main tr'),", "var EBSEL='.ebox,.nbox,.kv',ALLEB=$$('main :is('+EBSEL+')').filter(function(l){return !l.closest('.ui')});\nvar ALLTR=$$('main tr'),")
    rep("function bxKey(el){return ", "function bxKey(el){return ALLEB.indexOf(el)>=0?'e'+ALLEB.indexOf(el):")
    rep("function bxEl(k){var i=+k.slice(1);return ", "function bxEl(k){var i=+k.slice(1);return k[0]==='e'?ALLEB[i]:")
    rep("var bx=t.closest('li,'+DMSEL+','+BOXSEL);", "var bx=t.closest('li,'+DMSEL+','+BOXSEL+','+EBSEL);")
    # ---------- تمرکز ----------
    rep(".hcard>.ebox,", ".hcard>.ebox,.blk>.ebox,.hcard>.damrow,.hcard>.figrow,.hcard>.bookfig,.blk>.figrow,.blk>.flow .node,.ss .kv,.chmap-b>p,")
    # ---------- نوت ----------
    rep("var BOXH='.q,.algo,.flow,.tw,.tb,.damrow,", "var BOXH='.q,.algo,.flow,.tw,.tb,.ebox,.figrow,.kv,.damrow,")
    return n
