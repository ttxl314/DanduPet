' 无黑窗启动 DanduPet（源码版）：优先 pythonw，其次 pyw（Python Launcher）
On Error Resume Next
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir

script = dir & "\pet.pyw"

sh.Run "pythonw.exe """ & script & """", 0, False
If Err.Number <> 0 Then
    Err.Clear
    sh.Run "pyw.exe """ & script & """", 0, False
    If Err.Number <> 0 Then
        Err.Clear
        MsgBox "没有找到 pythonw.exe —— 请先安装 Python 3.9+ 并勾选 Add to PATH。", 48, "DanduPet"
    End If
End If
