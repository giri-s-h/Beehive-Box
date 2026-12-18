import base64, os

web = r"D:\Workspace\OpenCode\Beehive_Box\web"
tpl_path = os.path.join(web, "viewer_template.html")
html_path = os.path.join(web, "beehive_interactive.html")
glb_path = os.path.join(web, "beehive_interactive.glb")

tpl = open(tpl_path, "r", encoding="utf-8").read()

old = """  #topbar{position:absolute;top:14px;left:50%;transform:translateX(-50%);
    padding:9px 15px;border-radius:999px;background:var(--panel);border:1px solid rgba(255,255,255,.09);
    box-shadow:0 8px 30px rgba(0,0,0,.35);white-space:nowrap;z-index:5}
  #topbar strong{font-size:13px;letter-spacing:.35px}
  #topbar small{margin-left:10px;color:var(--muted);font-size:11px}

  #ui{position:absolute;left:16px;right:16px;bottom:16px;z-index:6;
    display:flex;gap:10px;align-items:center;flex-wrap:wrap;
    padding:10px 12px;border-radius:13px;background:var(--panel);
    border:1px solid rgba(255,255,255,.09);box-shadow:0 10px 34px rgba(0,0,0,.4);
    backdrop-filter:blur(9px);-webkit-backdrop-filter:blur(9px)}
  button,select{appearance:none;border:1px solid rgba(255,255,255,.14);background:#26303c;color:#eef3f9;
    border-radius:8px;padding:7px 11px;font-size:12px;cursor:pointer;transition:.15s ease}
  button:hover,select:hover{background:#334050;border-color:rgba(255,230,163,.45)}
  button.primary{background:#c9a24a;border-color:#e8c87b;color:#15181d;font-weight:700}
  button.primary:hover{background:#e0bc69}
  #scrub{flex:1 1 260px;min-width:180px;accent-color:#e2c06d}
  #time{min-width:92px;text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;font-size:12px}
  #hint{color:var(--muted);font-size:11px;margin-left:4px}"""

new = """  #topbar{position:absolute;top:14px;left:50%;transform:translateX(-50%);
    padding:9px 15px;border-radius:999px;background:var(--panel);border:1px solid rgba(255,255,255,.09);
    box-shadow:0 8px 30px rgba(0,0,0,.35);white-space:nowrap;z-index:5}
  #topbar strong{font-size:13px;letter-spacing:.35px}
  #topbar small{margin-left:10px;color:var(--muted);font-size:11px}

  #ui{position:absolute;left:16px;right:16px;bottom:16px;z-index:6;
    display:flex;gap:10px;align-items:center;flex-wrap:wrap;
    padding:10px 12px;border-radius:13px;background:var(--panel);
    border:1px solid rgba(255,255,255,.09);box-shadow:0 10px 34px rgba(0,0,0,.4);
    backdrop-filter:blur(9px);-webkit-backdrop-filter:blur(9px)}
  button,select{appearance:none;border:1px solid rgba(255,255,255,.14);background:#26303c;color:#eef3f9;
    border-radius:8px;padding:7px 11px;font-size:12px;cursor:pointer;transition:.15s ease}
  button:hover,select:hover{background:#334050;border-color:rgba(255,230,163,.45)}
  button.primary{background:#c9a24a;border-color:#e8c87b;color:#15181d;font-weight:700}
  button.primary:hover{background:#e0bc69}
  button.active{background:#3a5f7a;border-color:#8fd3ff;color:#f2faff}
  #scrub{flex:1 1 220px;min-width:160px;accent-color:#e2c06d}
  #time{min-width:92px;text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;font-size:12px}
  #hint{color:var(--muted);font-size:11px;margin-left:4px}
  .ctrl{display:flex;align-items:center;gap:7px;color:var(--muted);font-size:12px}
  #themeSlider{width:110px;accent-color:#e2c06d}"""
assert old in tpl, "style block not found"
tpl = tpl.replace(old, new, 1)

old_ui = """  <div id="ui">
    <button id="btnPlay" class="primary">▶ Play</button>
    <button id="btnAssembled">Assembled</button>
    <button id="btnExploded">Exploded + dimensions</button>
    <input id="scrub" type="range" min="0" max="19" step="0.01" value="0">
    <span id="time">0.0s / 19.0s</span>
    <select id="speed" title="Playback speed">
      <option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option>
    </select>
    <button id="btnSpin">Auto-rotate: off</button>
    <button id="btnView">Reset view</button>
    <span id="hint">Dimensions fade in only during the exploded pause.</span>
  </div>"""
if old_ui not in tpl:
    # try to locate by markers due to encoding oddities
    import re
    m = re.search(r'  <div id="ui">.*?</div>\s*<div id="loading">', tpl, re.S)
    assert m, 'ui not found'
    old_ui = m.group(0).replace('\n  <div id="loading">','')
new_ui = """  <div id="ui">
    <button id="btnPlay" class="primary">Play</button>
    <button id="btnAssembled">Assembled</button>
    <button id="btnExploded">Exploded</button>
    <button id="btnDims">Dimensions: auto</button>
    <button id="btnPan">Pan: off</button>
    <input id="scrub" type="range" min="0" max="19" step="0.01" value="0">
    <span id="time">0.0s / 19.0s</span>
    <select id="speed" title="Playback speed">
      <option value="0.5">0.5x</option><option value="1" selected>1x</option><option value="2">2x</option>
    </select>
    <label class="ctrl" title="Background theme">Theme
      <input id="themeSlider" type="range" min="0" max="100" value="0">
    </label>
    <button id="btnView">Reset view</button>
    <span id="hint">Left-drag orbits around model center. Use Pan to drag with pointer.</span>
  </div>"""
tpl = tpl.replace(old_ui, new_ui, 1)

old_js = """  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true, powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setClearColor(0x000000, 0);
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.18;
  wrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, window.innerWidth/window.innerHeight, 0.01, 100);
  const DEFAULT_CAM = new THREE.Vector3(2.35, -2.85, 1.35);
  const DEFAULT_TARGET = new THREE.Vector3(0, 0, 0.46);
  camera.position.copy(DEFAULT_CAM);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.copy(DEFAULT_TARGET);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.minDistance = 0.9;
  controls.maxDistance = 9;
  controls.maxPolarAngle = Math.PI * 0.93;
  controls.autoRotateSpeed = 0.85;
  controls.update();"""
new_js = """  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true, powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setClearColor(0x000000, 0);
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.18;
  wrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, window.innerWidth/window.innerHeight, 0.01, 100);
  const DEFAULT_CAM = new THREE.Vector3(2.35, -2.85, 1.35);
  let defaultTarget = new THREE.Vector3(0, 0, 0.46);
  camera.position.copy(DEFAULT_CAM);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.copy(defaultTarget);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.minDistance = 0.9;
  controls.maxDistance = 9;
  controls.maxPolarAngle = Math.PI * 0.93;
  controls.enablePan = true;
  controls.screenSpacePanning = true;
  controls.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
  controls.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN };
  controls.update();

  function applyTheme(v){
    const t = Math.min(100, Math.max(0, Number(v))) / 100;
    const lerp = (a,b)=>Math.round(a + (b-a)*t);
    const c = (r,g,b)=>`rgb(${lerp(r[0],g[0],b[0])},${lerp(r[1],g[1],b[1])},${lerp(r[2],g[2],b[2])})`;
    const dark = [[58,65,76],[42,48,57],[27,32,40]];
    const light = [[245,247,250],[220,226,232],[186,195,205]];
    const app = document.getElementById('app');
    app.style.background = `radial-gradient(1100px 720px at 50% 38%, ${c(dark[0],light[0])} 0%, ${c(dark[1],light[1])} 46%, ${c(dark[2],light[2])} 100%)`;
    const top = document.getElementById('topbar');
    const ui = document.getElementById('ui');
    const panelBg = t > 0.55 ? 'rgba(245,248,252,.84)' : 'rgba(17,22,29,.82)';
    const panelFg = t > 0.55 ? '#1e2732' : '#f4f7fb';
    top.style.background = panelBg; top.style.color = panelFg;
    ui.style.background = panelBg; ui.style.color = panelFg;
    document.getElementById('hint').style.color = t > 0.55 ? '#4b5a6b' : '#aab4c2';
    document.getElementById('time').style.color = t > 0.55 ? '#4b5a6b' : '#aab4c2';
  }
  const themeSlider = document.getElementById('themeSlider');
  themeSlider.addEventListener('input', e => applyTheme(e.target.value));
  applyTheme(themeSlider.value);"""
assert old_js in tpl, "js setup not found"
tpl = tpl.replace(old_js, new_js, 1)

old_dims = """  function smoothstep(a,b,x){
    const t = Math.min(1, Math.max(0, (x-a)/(b-a)));
    return t*t*(3-2*t);
  }
  // labels appear slowly only inside the exploded hold, then fade away
  const FADE_IN_A=10.65, FADE_IN_B=11.35, FADE_OUT_A=12.15, FADE_OUT_B=12.70;
  function labelOpacity(t){
    return smoothstep(FADE_IN_A,FADE_IN_B,t) * (1-smoothstep(FADE_OUT_A,FADE_OUT_B,t));
  }"""
new_dims = """  function smoothstep(a,b,x){
    const t = Math.min(1, Math.max(0, (x-a)/(b-a)));
    return t*t*(3-2*t);
  }
  // labels appear slowly only inside the exploded hold, then fade away
  const FADE_IN_A=10.65, FADE_IN_B=11.35, FADE_OUT_A=12.15, FADE_OUT_B=12.70;
  let dimsMode = 'auto'; // auto | on | off
  function labelOpacity(t){
    if(dimsMode === 'on') return 1;
    if(dimsMode === 'off') return 0;
    return smoothstep(FADE_IN_A,FADE_IN_B,t) * (1-smoothstep(FADE_OUT_A,FADE_OUT_B,t));
  }"""
assert old_dims in tpl, "dims not found"
tpl = tpl.replace(old_dims, new_dims, 1)

old_load = """  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){
    model = gltf.scene;
    scene.add(model);
    mixer = new THREE.AnimationMixer(model);
    if(gltf.animations && gltf.animations.length){
      duration = 0;
      for(const clip of gltf.animations){
        const a = mixer.clipAction(clip);
        a.play();
        actions.push(a);
        duration = Math.max(duration, clip.duration || 0);
      }
      if(duration <= 0) duration = 19;
    }
    scrub.max = String(duration);
    setPlay(true);
    loading.classList.add('hidden');
  }, function(e){"""
new_load = """  loader.parse(b64ToBuffer(GLB_DATA), '', function(gltf){
    model = gltf.scene;
    scene.add(model);

    // center orbit on the actual model center
    const box = new THREE.Box3().setFromObject(model);
    const center = new THREE.Vector3();
    box.getCenter(center);
    const size = new THREE.Vector3();
    box.getSize(size);
    if(isFinite(center.x) && isFinite(center.y) && isFinite(center.z)){
      defaultTarget.copy(center);
      const maxDim = Math.max(size.x, size.y, size.z, 0.5);
      const dist = maxDim * 2.2;
      DEFAULT_CAM.set(center.x + dist*0.55, center.y + dist*0.35, center.z + dist*0.72);
      camera.position.copy(DEFAULT_CAM);
      controls.target.copy(defaultTarget);
      camera.near = Math.max(0.01, dist/100);
      camera.far = dist * 20;
      camera.updateProjectionMatrix();
      controls.minDistance = maxDim * 0.35;
      controls.maxDistance = maxDim * 8;
      controls.update();
    }

    mixer = new THREE.AnimationMixer(model);
    if(gltf.animations && gltf.animations.length){
      duration = 0;
      for(const clip of gltf.animations){
        const a = mixer.clipAction(clip);
        a.play();
        actions.push(a);
        duration = Math.max(duration, clip.duration || 0);
      }
      if(duration <= 0) duration = 19;
    }
    scrub.max = String(duration);
    setPlay(true);
    loading.classList.add('hidden');
  }, function(e){"""
assert old_load in tpl, "load not found"
tpl = tpl.replace(old_load, new_load, 1)

old_btns = """  btnPlay.onclick = function(){
    if(!actions.length) return;
    if(paused && mixer && mixer.time >= duration-0.05) setTime(0);
    setPlay(!paused);
  };
  document.getElementById('btnAssembled').onclick = function(){
    setTime(1.0); setPlay(true); setView(DEFAULT_CAM, DEFAULT_TARGET);
  };
  document.getElementById('btnExploded').onclick = function(){
    setTime(11.75); setPlay(true);
    setView(new THREE.Vector3(2.25,-2.90,1.38), new THREE.Vector3(0,0,0.54));
  };
  document.getElementById('btnView').onclick = function(){
    setView(DEFAULT_CAM.clone(), DEFAULT_TARGET.clone());
  };
  document.getElementById('btnSpin').onclick = function(){
    controls.autoRotate = !controls.autoRotate;
    this.textContent = 'Auto-rotate: ' + (controls.autoRotate ? 'on' : 'off');
  };"""
new_btns = """  btnPlay.onclick = function(){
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
assert old_btns in tpl, "btns not found"
tpl = tpl.replace(old_btns, new_btns, 1)

open(tpl_path, "w", encoding="utf-8").write(tpl)

# Rebuild standalone html with embedded libs + glb
html = tpl
lib_dir = os.path.join(web, "lib")
for token, filename in [
    ("/*__THREE__*/", "three.min.js"),
    ("/*__ORBIT__*/", "OrbitControls.js"),
    ("/*__GLTFLOADER__*/", "GLTFLoader.js"),
]:
    html = html.replace(token, open(os.path.join(lib_dir, filename), "r", encoding="utf-8").read(), 1)
html = html.replace("__GLB_DATA__", base64.b64encode(open(glb_path, "rb").read()).decode("ascii"), 1)
open(html_path, "w", encoding="utf-8").write(html)
print("ok")
print("template", os.path.getsize(tpl_path))
print("html", os.path.getsize(html_path))
