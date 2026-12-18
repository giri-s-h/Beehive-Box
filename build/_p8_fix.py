import base64, os
web=r"D:\Workspace\OpenCode\Beehive_Box\web"
tpl_path=os.path.join(web,'viewer_template.html')
html_path=os.path.join(web,'beehive_interactive.html')
glb_path=os.path.join(web,'beehive_interactive.glb')
tpl=open(tpl_path,'r',encoding='utf-8').read()

old='''(function(){
  "use strict";
  const GLB_DATA = "__GLB_DATA__";'''
new='''(function(){
  "use strict";
  window.addEventListener('error', function(ev){
    var box=document.getElementById('err'); var ld=document.getElementById('loading');
    if(ld) ld.classList.add('hidden');
    if(box){ box.style.display='flex'; box.textContent='Viewer error: ' + (ev && ev.message ? ev.message : String(ev)) + (ev && ev.filename ? ' ('+ev.filename+':'+ev.lineno+')' : ''); }
  });
  window.addEventListener('unhandledrejection', function(ev){
    var box=document.getElementById('err'); var ld=document.getElementById('loading');
    if(ld) ld.classList.add('hidden');
    var msg = ev && ev.reason ? (ev.reason.message || String(ev.reason)) : String(ev);
    if(box){ box.style.display='flex'; box.textContent='Viewer error: ' + msg; }
  });
  const GLB_DATA = "__GLB_DATA__";'''
if old not in tpl:
    print('NOT FOUND')
    raise SystemExit(1)
tpl=tpl.replace(old,new,1)

old2='''  const loader = new THREE.GLTFLoader();
  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){'''
new2='''  const loader = new THREE.GLTFLoader();
  try {
  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){'''
if old2 not in tpl:
    print('NOT FOUND2')
    raise SystemExit(1)
tpl=tpl.replace(old2,new2,1)

old3='''  }, function(e){
    console.error(e);
    loading.classList.add('hidden');
    errBox.style.display='flex';
    errBox.textContent='Could not load the embedded 3D model. Details: '+(e && e.message ? e.message : e);
  });'''
new3='''  }, function(e){
    console.error(e);
    loading.classList.add('hidden');
    errBox.style.display='flex';
    errBox.textContent='Could not load the embedded 3D model. Details: '+(e && e.message ? e.message : e);
  });
  } catch(e) {
    console.error(e);
    loading.classList.add('hidden');
    errBox.style.display='flex';
    errBox.textContent='Could not load the embedded 3D model. Details: '+(e && e.message ? e.message : e);
  }'''
if old3 not in tpl:
    print('NOT FOUND3')
    raise SystemExit(1)
tpl=tpl.replace(old3,new3,1)

open(tpl_path,'w',encoding='utf-8').write(tpl)

html=tpl
lib_dir=os.path.join(web,'lib')
for token,filename in [("/*__THREE__*/","three.min.js"),("/*__ORBIT__*/","OrbitControls.js"),("/*__GLTFLOADER__*/","GLTFLoader.js")]:
    html=html.replace(token,open(os.path.join(lib_dir,filename),'r',encoding='utf-8').read(),1)
html=html.replace('__GLB_DATA__', base64.b64encode(open(glb_path,'rb').read()).decode('ascii'),1)
open(html_path,'w',encoding='utf-8').write(html)
print('ok')
