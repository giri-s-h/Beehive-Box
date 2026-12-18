p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# make sure frame top bar is thinner in config comment? no config used except length/height.
# also ensure the frame top bar doesn't visually peek outside box width: top bar length is 482.6 (spec) > inner length 466.7 but ears rest in end-wall rabbet area (within wall). That's fine.
# But user said "inner deep frames have got extra width which made it peek outside of the Box's outer wall" - likely because we placed frames along X before and they stuck out; we fixed orientation.
# Also the frame side bar depth (X) was 35mm maybe too wide visually; we set to 38mm which is fine as long as inside box. But better keep sideW as 35 (spec) and sideT as 10.
s=s.replace("""    topW = mm(22.0)    # depth of top bar (along Y)
    topT = mm(10.0)    # thinner top bar thickness Z
    sideT = mm(10.0)   # thickness along Y (visible edge)
    sideW = mm(38.0)   # thicker side bar depth along X (vertical side members)""",
"""    topW = mm(22.0)    # depth of top bar (along Y)
    topT = mm(10.0)    # thinner top bar thickness Z
    sideT = mm(10.0)   # thickness along Y (visible edge)
    sideW = mm(35.0)   # side bar depth along X (matches spec)""")
open(p,'w',encoding='utf-8').write(s)
print('ok')
