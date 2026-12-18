import base64, os
web=r"D:\Workspace\OpenCode\Beehive_Box\web"
tpl_path=os.path.join(web,'viewer_template.html')
html_path=os.path.join(web,'beehive_interactive.html')
glb_path=os.path.join(web,'beehive_interactive.glb')

def fix(s):
    old = """  function applyTheme(v){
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
  }"""
    new = """  function applyTheme(v){
    const t = Math.min(100, Math.max(0, Number(v))) / 100;
    const lerp = (a,b)=>Math.round(a + (b-a)*t);
    const mix = (a,b)=>`rgb(${lerp(a[0],b[0])},${lerp(a[1],b[1])},${lerp(a[2],b[2])})`;
    const dark = [[58,65,76],[42,48,57],[27,32,40]];
    const light = [[245,247,250],[220,226,232],[186,195,205]];
    const app = document.getElementById('app');
    app.style.background = `radial-gradient(1100px 720px at 50% 38%, ${mix(dark[0],light[0])} 0%, ${mix(dark[1],light[1])} 46%, ${mix(dark[2],light[2])} 100%)`;
    const top = document.getElementById('topbar');
    const ui = document.getElementById('ui');
    const panelBg = t > 0.55 ? 'rgba(245,248,252,.84)' : 'rgba(17,22,29,.82)';
    const panelFg = t > 0.55 ? '#1e2732' : '#f4f7fb';
    top.style.background = panelBg; top.style.color = panelFg;
    ui.style.background = panelBg; ui.style.color = panelFg;
    document.getElementById('hint').style.color = t > 0.55 ? '#4b5a6b' : '#aab4c2';
    document.getElementById('time').style.color = t > 0.55 ? '#4b5a6b' : '#aab4c2';
  }"""
    assert old in s, 'not found'
    return s.replace(old,new,1)

tpl = fix(open(tpl_path,'r',encoding='utf-8').read())
open(tpl_path,'w',encoding='utf-8').write(tpl)

html = fix(open(html_path,'r',encoding='utf-8').read())
open(html_path,'w',encoding='utf-8').write(html)
print('ok')
