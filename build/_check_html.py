p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(p,encoding="utf-8").read()
checks=[
    "id=\"btnPan\"",
    "id=\"btnDims\"",
    "id=\"themeSlider\"",
    "let defaultTarget",
    "function applyTheme",
    "loader.parse(b64ToBuffer(GLB_DATA)",
    "__GLB_DATA__",
    "/*__THREE__*/",
    "const GLB_DATA = \"",
]
for c in checks:
    print(c, "->", c in s)
i=s.find("const GLB_DATA = \"")
print("GLB_DATA at", i)
print("size", len(s))
