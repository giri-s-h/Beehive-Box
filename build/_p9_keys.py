import base64, os, re
web=r"D:\Workspace\OpenCode\Beehive_Box\web"
tpl_path=os.path.join(web,'viewer_template.html')
html_path=os.path.join(web,'beehive_interactive.html')
glb_path=os.path.join(web,'beehive_interactive.glb')

def patch(s):
    # fix setTime to apply even while paused
    old = """  function setTime(t){
    if(!mixer) return;
    t = Math.min(Math.max(0,t), duration);
    mixer.setTime(t);
    scrub.value = String(t);
  }"""
    new = """  function setTime(t){
    if(!mixer) return;
    t = Math.min(Math.max(0,t), duration);
    mixer.setTime(t);
    // ensure pose updates in realtime even when paused
    mixer.update(0);
    scrub.value = String(t);
  }"""
    if old not in s:
        print('NOT FOUND setTime')
    else:
        s=s.replace(old,new,1)

    # make scrub respond smoothly/realtime
    old2 = """  speed.onchange = function(){ if(mixer) mixer.timeScale = parseFloat(this.value); };
  scrub.oninput = function(){ setTime(parseFloat(this.value)); setPlay(true); };"""
    new2 = """  speed.addEventListener('input', function(){ if(mixer) mixer.timeScale = parseFloat(this.value); });
  speed.addEventListener('change', function(){ if(mixer) mixer.timeScale = parseFloat(this.value); });
  scrub.addEventListener('input', function(){ setTime(parseFloat(this.value)); setPlay(true); });
  scrub.addEventListener('change', function(){ setTime(parseFloat(this.value)); });"""
    if old2 not in s:
        print('NOT FOUND scrub/speed')
    else:
        s=s.replace(old2,new2,1)

    # add keyboard shortcuts and helper actions
    old3 = """  btnPlay.onclick = function(){
    if(!actions.length) return;
    if(paused && mixer && mixer.time >= duration-0.05) setTime(0);
    setPlay(!paused);
  };
  document.getElementById('btnAssembled').onclick = function(){
    setTime(1.0); setPlay(true); setView(DEFAULT_CAM.clone(), defaultTarget.clone());
  };
  document.getElementById('btnExploded').onclick = function(){
    setTime(11.75); setPlay(true);
    setView(new THREE.Vector3(defaultTarget.x + 2.25, defaultTarget.y + 0.84, defaultTarget.z + 2.90), defaultTarget.clone());
  };
  document.getElementById('btnView').onclick = function(){
    setView(DEFAULT_CAM.clone(), defaultTarget.clone());
  };
  document.getElementById('btnDims').onclick = function(){
    dimsMode = dimsMode === 'auto' ? 'on' : (dimsMode === 'on' ? 'off' : 'auto');
    this.textContent = 'Dimensions: ' + dimsMode;
    this.classList.toggle('active', dimsMode !== 'auto');
  };
  document.getElementById('btnPan').onclick = function(){
    const panOn = controls.mouseButtons.LEFT === THREE.MOUSE.PAN;
    if(panOn){
      controls.mouseButtons.LEFT = THREE.MOUSE.ROTATE;
      this.textContent = 'Pan: off';
      this.classList.remove('active');
      renderer.domElement.style.cursor = '';
    } else {
      controls.mouseButtons.LEFT = THREE.MOUSE.PAN;
      this.textContent = 'Pan: on';
      this.classList.add('active');
      renderer.domElement.style.cursor = 'grab';
    }
  };"""
    new3 = """  function togglePlay(){
    if(!actions.length) return;
    if(paused && mixer && mixer.time >= duration-0.05) setTime(0);
    setPlay(!paused);
  }
  function showAssembled(){
    setTime(1.0); setPlay(true); setView(DEFAULT_CAM.clone(), defaultTarget.clone());
  }
  function showExploded(){
    setTime(11.75); setPlay(true);
    setView(new THREE.Vector3(defaultTarget.x + 2.25, defaultTarget.y + 0.84, defaultTarget.z + 2.90), defaultTarget.clone());
  }
  function toggleDims(){
    dimsMode = dimsMode === 'auto' ? 'on' : (dimsMode === 'on' ? 'off' : 'auto');
    const b = document.getElementById('btnDims');
    b.textContent = 'Dimensions: ' + dimsMode;
    b.classList.toggle('active', dimsMode !== 'auto');
  }
  function togglePan(){
    const panOn = controls.mouseButtons.LEFT === THREE.MOUSE.PAN;
    const b = document.getElementById('btnPan');
    if(panOn){
      controls.mouseButtons.LEFT = THREE.MOUSE.ROTATE;
      b.textContent = 'Pan: off';
      b.classList.remove('active');
      renderer.domElement.style.cursor = '';
    } else {
      controls.mouseButtons.LEFT = THREE.MOUSE.PAN;
      b.textContent = 'Pan: on';
      b.classList.add('active');
      renderer.domElement.style.cursor = 'grab';
    }
  }

  btnPlay.onclick = togglePlay;
  document.getElementById('btnAssembled').onclick = showAssembled;
  document.getElementById('btnExploded').onclick = showExploded;
  document.getElementById('btnView').onclick = function(){ setView(DEFAULT_CAM.clone(), defaultTarget.clone()); };
  document.getElementById('btnDims').onclick = toggleDims;
  document.getElementById('btnPan').onclick = togglePan;

  window.addEventListener('keydown', function(e){
    const tag = (e.target && e.target.tagName || '').toLowerCase();
    if(tag === 'input' || tag === 'select' || tag === 'textarea' || e.target.isContentEditable) return;
    if(e.code === 'Space'){ e.preventDefault(); togglePlay(); }
    else if(e.key === 'a' || e.key === 'A'){ showAssembled(); }
    else if(e.key === 'e' || e.key === 'E'){ showExploded(); }
    else if(e.key === 'd' || e.key === 'D'){ toggleDims(); }
    else if(e.key === 'p' || e.key === 'P'){ togglePan(); }
  });"""
    if old3 not in s:
        print('NOT FOUND btns')
    else:
        s=s.replace(old3,new3,1)

    # update hint text
    s=s.replace('Dimensions fade in only during the exploded pause.', 'Shortcuts: Space play/pause, A assembled, E exploded, D dimensions, P pan.', 1)
    s=s.replace('Left-drag orbits around model center. Use Pan to drag with pointer.', 'Shortcuts: Space play/pause, A assembled, E exploded, D dimensions, P pan. Left-drag orbits model center.', 1)
    return s

tpl = open(tpl_path,'r',encoding='utf-8').read()
tpl2 = patch(tpl)
open(tpl_path,'w',encoding='utf-8').write(tpl2)

html = open(html_path,'r',encoding='utf-8').read()
html2 = patch(html)
open(html_path,'w',encoding='utf-8').write(html2)

print('ok')
print('tpl changed', tpl!=tpl2)
print('html changed', html!=html2)
