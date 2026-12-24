"""متن کتاب با نسخهٔ قبل یکی است؟ + هایلایت/رمز/کادر/جواب/نشان/جای مطالعهٔ ساخته‌شده در نسخهٔ قبل، در نسخهٔ تازه سر جایش است؟  same.py OLD NEW"""
import json, os, random, sys
from playwright.sync_api import sync_playwright
ST = """()=>{var R='script,style,.ui,#drawer,#hlbar,#toast,#modal,#fc,.fab';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(R)?2:1}),p=[],n;while(n=w.nextNode())p.push(n.nodeValue);
 var D='.damrow,.ntr,.mnm,.tip,.warn,.imp,.starbox,.opinion,.newblk,.remind,.xref,.note,.rows>.sn',B='td,th,.node,.step>.b,.split>div,h1,h2,h3,h4,.xh,.sumh,.sh,.tcap,.bt,.abx li,.fuh,.slab,.tn,.troot,.ttl,.sub2,.ssh,.tests-h,.sumhero';
 var seen={},keys=[];document.querySelectorAll('main tr,main li,main :is('+D+'),main :is('+B+')').forEach(el=>{if(el.closest('.ui'))return;var t=el.textContent.replace(/<[^>]+>/g,'').replace(/\\s+/g,' ').trim(),b=el.tagName+'|'+t.slice(0,60);seen[b]=(seen[b]||0)+1;keys.push(b+'|'+seen[b])});
 return {text:p.join(''),keys:keys}}"""
MK = """()=>{var o={};o.marks=[...document.querySelectorAll('mark.hl')].map(m=>m.className+'|'+m.textContent);o.bx=[...document.querySelectorAll('.bx')].map(m=>m.className.match(/bx-\\w/)[0]+'|'+m.textContent.slice(0,40));o.ans=[...document.querySelectorAll('.q.answered')].map(m=>m.id+(m.classList.contains('right')?'R':m.classList.contains('wrong')?'W':'S'));o.bm=[...document.querySelectorAll('.q.marked')].map(m=>m.id);o.done=[...document.querySelectorAll('.ckp .done')].length;
 document.querySelector('#navBtn').click();document.querySelector('.tabs [data-t=mk]').click();document.querySelector('.sub-tabs [data-m=rz]').click();o.rz=[...document.querySelectorAll('#mkList .rzi .snip')].map(x=>x.textContent);document.querySelector('.dr-x').click();return o}"""
with sync_playwright() as p:
    b = p.chromium.launch(); res = []
    for f in sys.argv[1:3]:
        pg = b.new_page(viewport={'width': 412, 'height': 880}); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
        pg.goto('file://' + f); pg.wait_for_timeout(2500); res.append(pg.evaluate(ST)); print(os.path.basename(f), 'errors', er, len(res[-1]['text'])); pg.close()
    A, B = res[0]['text'], res[1]['text']; k = len(os.path.commonprefix([A, B])); print('متن مشترک تا', k, '؛ باقی فقط فاصله:', not (A[k:] + B[k:]).strip())
    print('box keys', len(res[0]['keys']), res[0]['keys'] == res[1]['keys'])
    random.seed(4); hl = []; pos = 2000; L = len(A)
    while pos < L - 500:
        pos += random.randint(2500, 7000); a = pos
        while a < L and not A[a].isalpha(): a += 1
        e = a + random.randint(4, 60)
        if a < L - 100: hl.append({'s': a, 'e': e, 'c': random.choice('ygpbsRY'), 'k': 'k%d' % a, 't': A[a:a + 30]})
    rk = [h['k'] for h in hl if h['c'] in 'RY']
    kv = {'hl': hl, 'box': {k: random.choice('ygpbs') for k in random.sample(res[0]['keys'], 60)}, 'ans': {'ch4-q1': 3, 'ch3-q3': 0, 'ch5-q9': 1, 'ch26-q2': -1}, 'bm': {'ch3-q4': 1}, 'done': {'ch4-s1-h': 1}, 'fs2': 5, 'pdfhl1': True, 'rzfix2': True,
          'rze': {rk[5]: 'متن ویرایش‌شدهٔ خودم'}, 'rzm': {rk[8]: [rk[9]]} if rk[8] and True else {}, 'pos': None}
    out = []
    for f in sys.argv[1:3]:
        c = b.new_context(viewport={'width': 412, 'height': 880})
        c.add_init_script("if(!localStorage.getItem('seed')){localStorage.setItem('seed','1');localStorage.setItem('ib-theme','dark');var kv=%s;for(var k in kv)localStorage.setItem('inf-qb:v1:'+k,JSON.stringify(kv[k]))}" % json.dumps(kv))
        pg = c.new_page(); pg.goto('file://' + f); pg.wait_for_timeout(2500); out.append(pg.evaluate(MK)); print('theme', pg.evaluate("document.documentElement.getAttribute('data-theme')"), 'body px', pg.evaluate("(()=>{var r=document.createRange();var t=document.querySelector('#ch4-q1 .stem').firstChild;return getComputedStyle(document.querySelector('#ch4-q1 .stem')).fontSize+' z'+getComputedStyle(document.querySelector('main')).zoom})()")); c.close()
    for k in out[0]:
        x, y = out[0][k], out[1][k]; print('saved', k, len(x) if hasattr(x, '__len__') else x, 'SAME' if x == y else 'DIFF', '' if x == y else [(i, j) for i, j in zip(x, y) if i != j][:4] if hasattr(x, '__len__') else y, '' if x == y or not hasattr(x, '__len__') else (len(x), len(y)))
    print('rz edited kept', any('متن ویرایش‌شدهٔ خودم' in x for x in out[1]['rz']))
    # جای مطالعه: در نسخهٔ قبل ذخیره، در نسخهٔ تازه باز
    c = b.new_context(viewport={'width': 412, 'height': 880}); pg = c.new_page(); pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#ch10-q8').scrollIntoView()"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('#ch10-q8').scrollIntoView();window.scrollBy(0,-120)"); pg.wait_for_timeout(700)
    print('pos', pg.evaluate("localStorage.getItem('inf-qb:v1:pos')"), pg.evaluate("Math.round(document.querySelector('#ch10-q8').getBoundingClientRect().top)"))
    pos = pg.evaluate("localStorage.getItem('inf-qb:v1:pos')"); c.close(); c = b.new_context(viewport={'width': 412, 'height': 880}); c.add_init_script("if(!localStorage.getItem('inf-qb:v1:pos'))localStorage.setItem('inf-qb:v1:pos',%s)" % json.dumps(pos))
    pg = c.new_page(); pg.goto('file://' + sys.argv[2]); pg.wait_for_timeout(3000); print('reopened at', pg.evaluate("Math.round(document.querySelector('#ch10-q8').getBoundingClientRect().top)"))
