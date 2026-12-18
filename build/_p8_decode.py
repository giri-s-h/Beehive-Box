p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding='utf-8').read()
old='''  const loader = new THREE.GLTFLoader();
  try {
  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){'''
new='''  const loader = new THREE.GLTFLoader();
  try {
  loading.textContent = 'Decoding embedded 3D model…';
  setTimeout(function(){
  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){'''
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
s=s.replace(old,new,1)
old2='''  });
  } catch(e) {
    console.error(e);
    loading.classList.add('hidden');
    errBox.style.display='flex';
    errBox.textContent='Could not load the embedded 3D model. Details: '+(e && e.message ? e.message : e);
  }'''
new2='''  });
  }, 30);
  } catch(e) {
    console.error(e);
    loading.classList.add('hidden');
    errBox.style.display='flex';
    errBox.textContent='Could not load the embedded 3D model. Details: '+(e && e.message ? e.message : e);
  }'''
if old2 not in s:
    print('NOT FOUND2')
    raise SystemExit(1)
s=s.replace(old2,new2,1)
open(p,'w',encoding='utf-8').write(s)
print('ok')
