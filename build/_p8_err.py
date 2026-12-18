p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding='utf-8').read()
old = """(function(){
  "use strict";
  const GLB_DATA = \""""
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
new = """(function(){
  "use strict";
  window.addEventListener('error', function(ev){
    var box=document.getElementById('err'); var ld=document.getElementById('loading');
    if(ld) ld.classList.add('hidden');
    if(box){ box.style.display='flex'; box.textContent='Viewer error: ' + (ev && ev.message ? ev.message : ev) + (ev && ev.filename ? ' ('+ev.filename+':'+ev.lineno+')' : ''); }
  });
  window.addEventListener('unhandledrejection', function(ev){
    var box=document.getElementById('err'); var ld=document.getElementById('loading');
    if(ld) ld.classList.add('hidden');
    var msg = ev && ev.reason ? (ev.reason.message || String(ev.reason)) : String(ev);
    if(box){ box.style.display='flex'; box.textContent='Viewer error: ' + msg; }
  });
  const GLB_DATA = \""""
s=s.replace(old,new,1)
open(p,'w',encoding='utf-8').write(s)
print('ok')
