Set FSO = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")

BaseDir = FSO.GetParentFolderName(WScript.ScriptFullName)
AppScript = BaseDir & "\app\main.py"
VenvPyw = BaseDir & "\.venv\Scripts\pythonw.exe"

If FSO.FileExists(VenvPyw) Then
    PyCmd = """" & VenvPyw & """"
Else
    PyCmd = "pythonw"
End If

WshShell.CurrentDirectory = BaseDir & "\app"
WshShell.Run PyCmd & " """ & AppScript & """", 0, False
