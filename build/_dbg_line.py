p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
lines=open(p,encoding='utf-8').read().splitlines()
for i in range(4829,4850):
    l=lines[i]
    print(i+1, repr(l[:220]))
