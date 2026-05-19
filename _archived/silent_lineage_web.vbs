Dim shell, fso, scriptDir, bat
Set shell = CreateObject("Wscript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
bat = scriptDir & "\start_lineage_web.bat"
shell.Run Chr(34) & bat & Chr(34), 0, False
