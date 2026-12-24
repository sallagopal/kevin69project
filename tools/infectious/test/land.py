"""حالت افقی: ردیف بلندتر از صفحه؟ خطای اسکریپت؟ متن دست‌نخورده؟ دو ستون هم‌سطح؟  land.py FILE 900 405 [fs2]"""
import collections, json, sys
from playwright.sync_api import sync_playwright
f, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4] if len(sys.argv) > 4 else '4'
JS = """()=>{var out=[],H=Math.max(220,innerHeight-26),al=[];
document.querySelectorAll('.blk').forEach(function(b){var r=b.getBoundingClientRect();if(!r.height)return;var two=getComputedStyle(b).columnCount==='2';
 var marks=[].slice.call(b.querySelectorAll('.cbk'));[].forEach.call(b.children,function(k){if(!k.classList.contains('cbk')&&getComputedStyle(k).columnSpan==='all'&&k.getBoundingClientRect().height)marks.push(k)});
 marks=marks.map(function(e){return e.getBoundingClientRect()}).sort(function(p,q){return p.top-q.top});
 var top=r.top,mx=0,rows=[];marks.forEach(function(q){mx=Math.max(mx,q.top-top);rows.push([top,q.top]);top=q.bottom});mx=Math.max(mx,r.bottom-top);rows.push([top,r.bottom]);
 var t=b.closest('.q');out.push({t:t?t.id:'',done:b.__h!=null,two:two,n:b.querySelectorAll('.cbk').length,mx:Math.round(mx),h:Math.round(r.height)});if(!two)return;
 var mid=r.left+r.width/2,w=document.createTreeWalker(b,4),n,R=[];while(n=w.nextNode()){if(!n.nodeValue.trim()||n.parentElement.closest('.ui,.tw,.tscroll,.flow,.split,.fu,.sum,.bookfig,.cbw,.pdfh,.damrow,.tip,.warn,.imp,.starbox,.opinion,.newblk,.xh,.tcap,.xbox,.hyb,.kq,b'))continue;var g=document.createRange();g.selectNodeContents(n);[].forEach.call(g.getClientRects(),function(q){if(q.height>8&&q.width>2)R.push(q)})}
 rows.forEach(function(o){if(o[1]-o[0]<20)return;var a=1e9,c=1e9;R.forEach(function(q){if(q.top<o[0]-1||q.top>=o[1])return;if((q.left+q.right)/2>mid)a=Math.min(a,q.top);else c=Math.min(c,q.top)});if(a<1e9&&c<1e9)al.push([t?t.id:'',Math.round(c-a)])})});
return {H:H,b:out,al:al}}"""
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
    pg.add_init_script("localStorage.setItem('inf-qb:v1:fs2','%s');localStorage.setItem('inf-qb:v1:quiz','false')" % fs); pg.goto('file://' + f); pg.wait_for_timeout(2500); T = "document.querySelector('main').textContent.length"; t0 = pg.evaluate(T)
    pg.evaluate("document.querySelectorAll('.pdfsec').forEach(x=>x.classList.add('open'))"); ids = pg.evaluate("[...document.querySelectorAll('section.topic')].map(t=>t.id)")
    # بخش‌های خیلی بلند را هم قدم‌به‌قدم می‌بیند
    for k in range(2):
        for i in ids: pg.evaluate("i=>document.getElementById(i).scrollIntoView()", i); pg.wait_for_timeout(130)
    pg.wait_for_timeout(600); r = pg.evaluate(JS); B = r['b']; two = [x for x in B if x['two']]
    print('blk', len(B), 'laid', sum(x['done'] for x in B), 'two-col', len(two), 'cuts', sum(x['n'] for x in B), 'text same', t0 == pg.evaluate(T), 'overflow-x', pg.evaluate("document.documentElement.scrollWidth-innerWidth"))
    bad = sorted([x for x in two if x['mx'] > r['H'] + 10], key=lambda x: -x['mx']); print('rows too tall', len(bad), bad[:12])
    al = r['al']; print('aligned', sum(abs(x[1]) <= 2 for x in al), 'of', len(al), collections.Counter(x[1] for x in al if abs(x[1]) > 2).most_common(8), [x for x in al if abs(x[1]) > 6][:8]); print('errors', er); b.close()
