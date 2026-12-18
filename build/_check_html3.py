p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding="utf-8").read()
idx=s.rfind("<script>"); end=s.rfind("</script>")
open(r"D:\Workspace\OpenCode\Beehive_Box\build\_app_check3.js","w",encoding="utf-8").write(s[idx+8:end])
print("extracted", end-idx-8)
for txt in ["solid ramp block","full-height wedge ramp","btnPan","btnDims","themeSlider","mixer.update(0)","addEventListener('keydown'","dimsMode","defaultTarget"]:
    print(txt, "->", txt in s)
