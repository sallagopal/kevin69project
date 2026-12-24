"""برای هر مبحث چند فلش‌کارت ساخته می‌شود؟ مبحث‌های کمتر از ۳ کارت در nofc.txt می‌روند تا دکمه نداشته باشند.  decks.py FILE OUT"""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file://'+sys.argv[1]);pg.wait_for_timeout(1500)
    r=pg.evaluate("[...document.querySelectorAll('section.topic')].map(t=>{var d=window.__deck(t.id);return [t.id,d.length,d.slice(0,3).map(c=>c.L+' «'+c.a+'|'+c.d+'» '+c.R)]})")
    if len(sys.argv)>2: open(sys.argv[2],'w').write(' '.join(x[0] for x in r if x[1]<3)+'\n')
    print('topics',len(r),'<3',sum(x[1]<3 for x in r),'cards',sum(x[1] for x in r))
    for x in r[8:200:14]: print(x[0],x[1]);[print('    ',c[:230]) for c in x[2]]
