"""Generate editable CST VBA macro sources. Run macros individually in blank MWS projects."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]/"models"/"starters"
def block(obj,commands):
    return "With "+obj+"\n.Reset\n"+"\n".join(commands)+"\nEnd With\n"
def cyl(name,outer,inner,z1,z2,mat="PEC",x="0",y="0"):
    return block("Cylinder",[f'.Name "{name}"','.Component "antenna"',f'.Material "{mat}"','.Axis "z"',f'.Xcenter "{x}"',f'.Ycenter "{y}"',f'.OuterRadius "{outer}"',f'.InnerRadius "{inner}"',f'.Zrange "{z1}", "{z2}"','.Segments "0"','.Create'])
def build(ring):
    lines=['Sub Main()', 'With Units','.Geometry "mm"','.Frequency "GHz"','End With','Component.New "antenna"']
    for name,val in dict(side=49.88,hsub=3.2,feedR=12,pinR=.5,gap=.25,depth=47.57,floorT=2).items():
        lines.append(f'StoreParameter "{name}", "{val}"')
    lines.append(block("Material",['.Name "StudySubstrate"','.Folder ""','.Type "Normal"','.Epsilon "3.55"','.Mue "1"','.TanD "0.0027"','.TanDFreq "1.57542"','.Create']))
    lines.append(cyl("ground",96,0,"-depth-floorT",0))
    if ring:
        for k,(a,b) in enumerate([(54,66),(68,80),(82,94)]):
            lines+= [cyl(f"groove{k}",b,a,"-depth",0),f'Solid.Subtract "antenna:ground", "antenna:groove{k}"']
    lines.append(cyl("substrate",40,0,0,"hsub","StudySubstrate"))
    lines.append(block("Brick",['.Name "patch"','.Component "antenna"','.Material "PEC"','.Xrange "-side/2","side/2"','.Yrange "-side/2","side/2"','.Zrange "hsub","hsub+0.035"','.Create']))
    for i,(x,y) in enumerate([("feedR","0"),("0","feedR"),("-feedR","0"),("0","-feedR")],1):
        lines.extend([cyl(f"hole{i}","pinR",0,"gap","hsub",x=x,y=y),f'Solid.Subtract "antenna:substrate", "antenna:hole{i}"',cyl(f"pin{i}","pinR",0,"gap","hsub",x=x,y=y),block("DiscretePort",[f'.PortNumber "{i}"','.Type "SParameter"','.Impedance "50"',f'.SetP1 "False","{x}","{y}","0"',f'.SetP2 "False","{x}","{y}","gap"','.Create'])])
    lines += ['Solver.FrequencyRange "1.45","1.70"','With Boundary']+[f'.{s} "expanded open"' for s in ['Xmin','Xmax','Ymin','Ymax','Zmin','Zmax']]+['End With']
    for f in [1.570,1.57542,1.580]:
        lines.append(block("Monitor",[f'.Name "farfield (f={f})"','.Domain "Frequency"','.FieldType "Farfield"',f'.Frequency "{f}"','.Create']))
    return '\n'.join(lines+['Rebuild','End Sub',''])
if __name__=='__main__':
    for name,ring in [('Flat',False),('Choke',True)]:
        (ROOT/f'Build_{name}.bas').write_text(build(ring))
