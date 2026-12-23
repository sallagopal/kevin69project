"""هایلایت معمولی داخل جدولی که تیترش هایلایت شده: جدا لیست نمی‌شود، داخل همان جدولِ پیوست رنگی می‌شود."""
def apply(s):
    if 'function hlClone(' in s: return s
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
    # 1) rows inside a table whose caption is highlighted fold into that table
    rep("""    var hd=r.m0.closest('h3,h4');r.next=hd&&plain(hd.textContent)===r.txt?(r.key?r.key+'|':'')+clip(r.txt,70):r.key});
  return rows}""",
"""    var hd=r.m0.closest('h3,h4');r.next=hd&&plain(hd.textContent)===r.txt?(r.key?r.key+'|':'')+clip(r.txt,70):r.key});
  /* a table whose title is highlighted is listed whole: what is highlighted inside it is coloured there, not listed a second time */
  var TB=new Map();rows.forEach(function(r){if(!r.att||!r.m0.closest('caption'))return;var t=r.att.tagName==='TABLE'?r.att:r.att.querySelector('table');if(t&&!TB.has(t)){TB.set(t,r);r.inn=[]}});
  if(TB.size)rows=rows.filter(function(r){if(r.inn)return true;var t=r.m0.closest('table');if(!t||!TB.has(t)||r.m0.closest('caption'))return true;TB.get(t).inn.push(r);return false});
  return rows}""")
    # 2) the attached copy keeps the colours
    rep("function blockOf(m){",
"""function hlClone(n){var c=n.cloneNode(true);$$('mark.hl',c).forEach(function(m){var k=(m.className.match(/\\bhl-([a-z])\\b/)||[])[1];
    if(!k||m.closest('caption')){m.replaceWith(document.createTextNode(m.textContent));return}var s=document.createElement('span');s.className='hp hp-'+k;while(m.firstChild)s.appendChild(m.firstChild);m.replaceWith(s)});
  $$('.ui',c).forEach(function(x){x.remove()});$$('[id]',c).forEach(function(x){x.removeAttribute('id')});return c}
function blockOf(m){""")
    a="var att=g.att?'<div class=\"hlatt\">'+cleanClone(g.att).outerHTML+'</div>':'';"
    i=s.index('function renderHl(');j=s.index(a,i);assert j-i<1500
    s=s[:j]+"var att=g.att?'<div class=\"hlatt\">'+(g.inn&&g.inn.length?hlClone(g.att):cleanClone(g.att)).outerHTML+'</div>':'';"+s[j+len(a):]
    # 3) copy/export: the table, then which parts of it were highlighted
    a="if(g.att)tableLines(g.att).forEach(function(l){out.push(ind+'   '+l)})});"
    i=s.index('function exportText(');j=s.index(a,i);assert j-i<1500
    s=s[:j]+"if(g.att)tableLines(g.att).forEach(function(l){out.push(ind+'   '+l)});\n    if(g.inn&&g.inn.length){out.push(ind+'   هایلایت‌شده در این جدول:');g.inn.forEach(function(x){out.push(ind+'   ★ '+(x.c==='y'?'':'['+(NAMES[x.c]||x.c)+'] ')+x.txt)})}});"+s[j+len(a):]
    rep('تیتر جدول رو هایلایت کنی، خود جدول هم میاد','تیتر جدول رو هایلایت کنی، خود جدول هم میاد و هر چی داخلش هایلایت کرده باشی توی همون جدول رنگی می‌شه، نه جدا')
    return s
