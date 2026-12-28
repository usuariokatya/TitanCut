; Inno Setup: iscc /DVersion=0.2.0 instalador\titancut.iss
#ifndef Version
  #define Version "0.0.0"
#endif
[Setup]
AppId={{7B0E6C1E-3B5C-4C5B-9B55-71A0C5C71919}
AppName=TitanCut
AppVersion={#Version}
AppPublisher=TitanKatya19
DefaultDirName={autopf}\TitanCut
DefaultGroupName=TitanCut
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=TitanCut-Instalador
SetupIconFile=..\marca\icono.ico
UninstallDisplayIcon={app}\TitanCut.exe
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
[Tasks]
Name: "escritorio"; Description: "Crear un icono en el escritorio"
[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"
[Files]
Source: "..\dist\TitanCut\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\TitanCut"; Filename: "{app}\TitanCut.exe"
Name: "{autodesktop}\TitanCut"; Filename: "{app}\TitanCut.exe"; Tasks: escritorio
[Run]
Filename: "{app}\TitanCut.exe"; Description: "Abrir TitanCut"; Flags: nowait postinstall skipifsilent
