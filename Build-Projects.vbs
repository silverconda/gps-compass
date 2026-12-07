Option Explicit
Dim fs, root, outDir, app, name, project, source, script, dest, names, stamp
Set fs = CreateObject("Scripting.FileSystemObject")
root = fs.GetParentFolderName(WScript.ScriptFullName)
stamp = Year(Now) & "-" & Right("0" & Month(Now),2) & "-" & Right("0" & Day(Now),2) & "_" & Right("0" & Hour(Now),2) & Right("0" & Minute(Now),2) & Right("0" & Second(Now),2)
outDir = fs.BuildPath(root, "CST-projects-" & stamp)
If fs.FolderExists(outDir) Then WScript.Quit 2
fs.CreateFolder outDir
Set app = CreateObject("CSTStudio.Application")
names = Array("A_dual_flat","B_quad_flat","C_dual_choke","D_quad_choke","Pair_flat","Pair_choke")
For Each name In names
    WScript.Echo "Building " & name
    Set source = fs.OpenTextFile(fs.BuildPath(fs.BuildPath(root,"models"), name & ".txt"),1)
    script = source.ReadAll
    source.Close
    Set project = app.NewMWS
    project.AddToHistory "Build " & name, script
    dest = fs.BuildPath(outDir,name & ".cst")
    project.SaveAs dest, True
    If Not fs.FileExists(dest) Then
        WScript.Echo "CST did not save " & dest
        WScript.Quit 3
    End If
    Set project = Nothing
Next
WScript.Echo "Projects saved in " & outDir
