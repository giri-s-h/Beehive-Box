p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding='utf-8').read()
# last script block
idx=s.rfind('<script>')
end=s.rfind('</script>')
open(r"D:\Workspace\OpenCode\Beehive_Box\build\_app_check.js",'w',encoding='utf-8').write(s[idx+8:end])
print('extracted', end-idx-8)
