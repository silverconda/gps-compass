Sub Main()
With Units
.Geometry "mm"
.Frequency "GHz"
End With
Component.New "antenna"
StoreParameter "side", "49.88"
StoreParameter "hsub", "3.2"
StoreParameter "feedR", "12"
StoreParameter "pinR", "0.5"
StoreParameter "gap", "0.25"
StoreParameter "depth", "47.57"
StoreParameter "floorT", "2"
With Material
.Reset
.Name "StudySubstrate"
.Folder ""
.Type "Normal"
.Epsilon "3.55"
.Mue "1"
.TanD "0.0027"
.TanDFreq "1.57542"
.Create
End With

With Cylinder
.Reset
.Name "ground"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "0"
.OuterRadius "96"
.InnerRadius "0"
.Zrange "-depth-floorT", "0"
.Segments "0"
.Create
End With

With Cylinder
.Reset
.Name "groove0"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "0"
.OuterRadius "66"
.InnerRadius "54"
.Zrange "-depth", "0"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:ground", "antenna:groove0"
With Cylinder
.Reset
.Name "groove1"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "0"
.OuterRadius "80"
.InnerRadius "68"
.Zrange "-depth", "0"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:ground", "antenna:groove1"
With Cylinder
.Reset
.Name "groove2"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "0"
.OuterRadius "94"
.InnerRadius "82"
.Zrange "-depth", "0"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:ground", "antenna:groove2"
With Cylinder
.Reset
.Name "substrate"
.Component "antenna"
.Material "StudySubstrate"
.Axis "z"
.Xcenter "0"
.Ycenter "0"
.OuterRadius "40"
.InnerRadius "0"
.Zrange "0", "hsub"
.Segments "0"
.Create
End With

With Brick
.Reset
.Name "patch"
.Component "antenna"
.Material "PEC"
.Xrange "-side/2","side/2"
.Yrange "-side/2","side/2"
.Zrange "hsub","hsub+0.035"
.Create
End With

With Cylinder
.Reset
.Name "hole1"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "feedR"
.Ycenter "0"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:substrate", "antenna:hole1"
With Cylinder
.Reset
.Name "pin1"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "feedR"
.Ycenter "0"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

With DiscretePort
.Reset
.PortNumber "1"
.Type "SParameter"
.Impedance "50"
.SetP1 "False","feedR","0","0"
.SetP2 "False","feedR","0","gap"
.Create
End With

With Cylinder
.Reset
.Name "hole2"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "feedR"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:substrate", "antenna:hole2"
With Cylinder
.Reset
.Name "pin2"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "feedR"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

With DiscretePort
.Reset
.PortNumber "2"
.Type "SParameter"
.Impedance "50"
.SetP1 "False","0","feedR","0"
.SetP2 "False","0","feedR","gap"
.Create
End With

With Cylinder
.Reset
.Name "hole3"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "-feedR"
.Ycenter "0"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:substrate", "antenna:hole3"
With Cylinder
.Reset
.Name "pin3"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "-feedR"
.Ycenter "0"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

With DiscretePort
.Reset
.PortNumber "3"
.Type "SParameter"
.Impedance "50"
.SetP1 "False","-feedR","0","0"
.SetP2 "False","-feedR","0","gap"
.Create
End With

With Cylinder
.Reset
.Name "hole4"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "-feedR"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

Solid.Subtract "antenna:substrate", "antenna:hole4"
With Cylinder
.Reset
.Name "pin4"
.Component "antenna"
.Material "PEC"
.Axis "z"
.Xcenter "0"
.Ycenter "-feedR"
.OuterRadius "pinR"
.InnerRadius "0"
.Zrange "gap", "hsub"
.Segments "0"
.Create
End With

With DiscretePort
.Reset
.PortNumber "4"
.Type "SParameter"
.Impedance "50"
.SetP1 "False","0","-feedR","0"
.SetP2 "False","0","-feedR","gap"
.Create
End With

Solver.FrequencyRange "1.45","1.70"
With Boundary
.Xmin "expanded open"
.Xmax "expanded open"
.Ymin "expanded open"
.Ymax "expanded open"
.Zmin "expanded open"
.Zmax "expanded open"
End With
With Monitor
.Reset
.Name "farfield (f=1.57)"
.Domain "Frequency"
.FieldType "Farfield"
.Frequency "1.57"
.Create
End With

With Monitor
.Reset
.Name "farfield (f=1.57542)"
.Domain "Frequency"
.FieldType "Farfield"
.Frequency "1.57542"
.Create
End With

With Monitor
.Reset
.Name "farfield (f=1.58)"
.Domain "Frequency"
.FieldType "Farfield"
.Frequency "1.58"
.Create
End With

Rebuild
End Sub
