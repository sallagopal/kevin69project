#!/usr/bin/env python3
"""خروجی بلندِ «کپی» هایلایت‌ها: python3 tools/neuro-model/longcopy.py in.html out.html
جایی که سالا پیست می‌کند متن را بعد از ۲۰٬۰۰۰ نویسه می‌بُرد (۲۵ دسامبر ۲۰۲۶، هایلایت رمز نورولوژی نصفه رسید).
اگر خروجی از LIM بلندتر باشد، به‌جای کپیِ یک‌جا یک برگه باز می‌شود: «فایل متنی» (share یا دانلود) و «بخش k از n»
(بُرش روی مرز فصل ■، بعد تیتر ◆، بعد خط). خروجی کوتاه مثل قبل یک‌جا کپی می‌شود.
برگه را خودِ اسکریپت می‌سازد، پس کتاب‌هایی که اسکریپت نورولوژی را عیناً می‌آورند (gi، epi، amar) چیز دیگری لازم ندارند."""
import sys
CSS = """<style id="lout-css">#lout{position:fixed;inset:0;z-index:61;background:rgba(10,16,40,.6);display:flex;align-items:center;justify-content:center;padding:16px}
#lout[hidden]{display:none}
#lout>div{background:var(--card);color:var(--ink);border-radius:16px;padding:16px;width:min(420px,100%);max-height:86vh;overflow:auto;display:flex;flex-direction:column;gap:10px}
#lout p{margin:0;font-size:.88rem;line-height:1.9}
#lout .lo-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}
#lout .btn{width:100%}
#lout .btn.done{opacity:.55}</style>
"""
HTML = '<div id="lout" class="ui" hidden><div><p></p><button class="btn" type="button" data-lo="file">فایل متنی (کامل)</button><div class="lo-g"></div><button class="btn" type="button" data-lo="x">بستن</button></div></div>\n'
JS = r"""
/* ---------- long export: file or parts (paste targets cut text at 20,000 chars) ---------- */
var LO_LIM=18000,loCur=null;
if(!$('#lout'))document.body.insertAdjacentHTML('beforeend',LO_UI);
function loSplit(text){var parts=[],cur='';
  function add(piece,sep){if(cur&&(cur.length+sep.length+piece.length)>LO_LIM){parts.push(cur);cur=piece}else cur=cur?cur+sep+piece:piece}
  function cut(block,seps){if(block.length<=LO_LIM||!seps.length){if(block.length<=LO_LIM)return add(block,'\n\n');
      for(var i=0;i<block.length;i+=LO_LIM)add(block.slice(i,i+LO_LIM),'\n');return}
    var sep=seps[0],bits=block.split(sep);if(bits.length<2)return cut(block,seps.slice(1));
    bits.forEach(function(b,i){var piece=(i?sep.replace(/^\n+/,''):'')+b;if(piece.length>LO_LIM)cut(piece,seps.slice(1));else add(piece,'\n\n')})}
  cut(text,['\n\n■ ','\n\n◆ ','\n']);if(cur)parts.push(cur);return parts}
function sendOut(text,okMsg,name){
  if(text.length<=LO_LIM){copyText(text).then(function(ok){if(ok)toast(okMsg);else{var md=$('#modal');$('textarea',md).value=text;md.hidden=false}});return}
  var parts=loSplit(text),n=parts.length,box=$('#lout'),g=$('.lo-g',box);loCur={text:text,name:name,parts:parts};
  $('p',box).textContent='خروجی بلنده ('+fa(text.length)+' نویسه) و اگه یک‌جا پیست بشه، از ۲۰ هزار نویسه به بعدش بریده می‌شه. یا فایل متنی رو بفرست، یا '+fa(n)+' بخش رو یکی‌یکی کپی و پیست کن.';
  g.innerHTML='';parts.forEach(function(p,i){var b=document.createElement('button');b.type='button';b.className='btn';b.setAttribute('data-lo',i);b.textContent='بخش '+fa(i+1)+' از '+fa(n);g.appendChild(b)});
  box.hidden=false}
function loFile(){var name=loCur.name+'.txt',blob=new Blob(['\ufeff'+loCur.text],{type:'text/plain;charset=utf-8'});
  function down(){var a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download=name;a.className='ui';document.body.appendChild(a);a.click();setTimeout(function(){document.body.removeChild(a);URL.revokeObjectURL(u)},4000);toast('فایل ذخیره شد ✓')}
  try{var f=new File([blob],name,{type:'text/plain'});if(navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],title:loCur.name}).catch(function(e){if(!e||e.name!=='AbortError')down()});return}}catch(e){}
  down()}
$('#lout').addEventListener('click',function(e){var b=e.target.closest('[data-lo]');if(!b){if(e.target===this)this.hidden=true;return}var k=b.getAttribute('data-lo');
  if(k==='x'){this.hidden=true;return}if(!loCur)return;if(k==='file')return loFile();
  var i=+k,n=loCur.parts.length,t='(بخش '+fa(i+1)+' از '+fa(n)+')\n'+loCur.parts[i];
  copyText(t).then(function(ok){if(ok){b.classList.add('done');toast('بخش '+fa(i+1)+' از '+fa(n)+' کپی شد ✓')}else{var md=$('#modal');$('textarea',md).value=t;md.hidden=false}})});
"""
OLD_R = "copyText(r.text).then(function(ok){if(ok)toast('کپی شد ✓');else{var md=$('#modal');$('textarea',md).value=r.text;md.hidden=false}})});\n$('#btnExport')"
NEW_R = "sendOut(r.text,'کپی شد ✓','highlight-ramz')});\n$('#btnExport')"
OLD_H = "copyText(r.text).then(function(ok){if(ok)toast('کپی شد ✓ ('+fa(r.n)+' مورد)');else{var md=$('#modal');$('textarea',md).value=r.text;md.hidden=false}})});\n$('#modal button')"
JS = JS.replace('LO_UI', __import__('json').dumps((CSS + HTML).replace('\n', ''), ensure_ascii=False).replace('</', '<\\/'))
NEW_H = "sendOut(r.text,'کپی شد ✓ ('+fa(r.n)+' مورد)','highlights')});\n" + JS.strip('\n') + "\n$('#modal button')"
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60])
    return s.replace(a, b)
s = open(sys.argv[1], encoding='utf8').read()
assert 'LO_LIM' not in s, 'قبلاً زده شده'
s = one(s, OLD_R, NEW_R); s = one(s, OLD_H, NEW_H); open(sys.argv[2], 'w', encoding='utf8').write(s)
print('ok')
