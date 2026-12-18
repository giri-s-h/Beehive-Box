p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding='utf-8').read()
idx=s.rfind('<script>')
end=s.rfind('</script>')
open(r"D:\Workspace\OpenCode\Beehive_Box\build\_app_check2.js",'w',encoding='utf-8').write(s[idx+8:end])
print('len', end-idx-8)
