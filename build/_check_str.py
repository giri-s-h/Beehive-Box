p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding='utf-8').read()
i=s.find('const GLB_DATA = "')
# find the end quote of that string
j=i+len('const GLB_DATA = "')
# scan to next unescaped quote
k=j
while k < len(s):
    if s[k] == '"' and s[k-1] != '\\':
        break
    k+=1
print('start', i)
print('end_quote', k)
print('after:', repr(s[k:k+30]))
print('len_data', k-j)
