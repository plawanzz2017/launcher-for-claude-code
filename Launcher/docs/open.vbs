' เป้าหมายของ Start Menu shortcut — รัน open.ps1 แบบไม่มีหน้าต่างดำแวบ
' windowStyle 0 + waitOnReturn False (แบบเดียวกับ tools\autostart\workspace_autostart.vbs)
Set fso = CreateObject("Scripting.FileSystemObject")
here = fso.GetParentFolderName(WScript.ScriptFullName)
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "pwsh.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & here & "\open.ps1""", 0, False
