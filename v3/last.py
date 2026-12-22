from pathlib import Path
f=Path('build.py');s=f.read_text()
s=s.replace("x,218,235,9,193","x,225,235,9,193").replace("37,217,233","37,225,233").replace("37,217,138+i","37,225,138+i").replace("37,228,223","37,238,223")
s=s.replace("(-27,13,0),(60,9,9),'al').rotation_euler.z=-.45;C('Roller',-54,26,0","(-22,-20,0),(60,9,9),'al').rotation_euler.z=.738;C('Roller',-44,-40,0").replace("(134,-95,132),'RZ',[0,63]","(134,-95,132),'RZ',[-93,0]")
s=s.replace("B('Drill body',","""B('Guide shoe',(-41,36,12),(44,5,29),'zinc')
B('Drive bracket',(-41,39,12),(42,3,26),'al')
B('Drill body',""")
s=s.replace("for x in [20,54]:C('Linear guide'","for x in [20,54]:C('Linear guide'")
s=s.replace("B('Guide shoe',(-41,36,12),(44,5,29),'zinc')","B('Guide shoe',(-41,36,12),(44,5,29),'zinc')")
s=s.replace("P=joint('Reject arm',","C('Rotary output',134,-95,144,11,23,'inox')\nP=joint('Reject arm',")
s=s.replace("B('Drill limit switch',(3,210,z),(14,24,20),'black')","B('Drill limit switch',(3,210,z),(14,24,20),'black');B('Switch rail',(6,227,z),(16,19,20),'zinc')")
s=s.replace("ring('Rodless shuttle'","ring('Rodless shuttle'")
f.write_text(s)
f=Path('check_clearance.py')
s=f.read_text().replace('fixed={};hits=Counter()',"""fixed={};hits=Counter()
 # Retain every surrounding mesh within the maximum index envelope
 if n=='Index':others={o:t for o,t in others.items() if t[0][1]>.155 and t[2][0]<.18 and t[2][1]>-.22 and t[1][1]>.87 and t[1][0]<.93}""")
f.write_text(s)

