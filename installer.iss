; Inno Setup — instalador do UGC Tracker 45s
; Compile com: ISCC.exe /DMyVersion=2.6.1 installer.iss
; (o executavel portatil dist\UGC Tracker 45s.exe precisa existir — rode build.bat antes)

#define MyAppName "UGC Tracker 45s"
#ifndef MyVersion
  #define MyVersion "0.0.0"
#endif
#define MyAppExe "UGC Tracker 45s.exe"
#define MyPublisher "45s"
#define MyURL "https://github.com/marcorpkz/UGC-Tracker"

[Setup]
AppId={{7E9C2A14-45F0-4B3A-9C1D-2F3A4B5C6D7E}
AppName={#MyAppName}
AppVersion={#MyVersion}
AppPublisher={#MyPublisher}
AppPublisherURL={#MyURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=dist
OutputBaseFilename=UGC Tracker 45s Setup
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExe}
UninstallDisplayName={#MyAppName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
; fecha o app em execucao antes de substituir o exe (evita "DeleteFile falhou; codigo 5")
CloseApplications=force
RestartApplications=no

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Files]
Source: "dist\UGC Tracker 45s.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExe}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  rc: Integer;
begin
  { Garante que o exe nao esteja em uso antes de substituir (fallback caso o
    Restart Manager nao feche o app): encerra o processo e a arvore do WebView2. }
  Exec(ExpandConstant('{cmd}'), '/c taskkill /im "{#MyAppExe}" /f /t >nul 2>&1', '',
       SW_HIDE, ewWaitUntilTerminated, rc);
  Sleep(1000);
  Result := '';
end;
