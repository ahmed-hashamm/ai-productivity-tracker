[Setup]
AppName=AI Productivity Tracker
AppVersion=1.0.0
AppPublisher=Hasham Ahmed
DefaultDirName={autopf}\AI Productivity Tracker
DefaultGroupName=AI Productivity Tracker
AllowNoIcons=yes
OutputDir=Output
OutputBaseFilename=AIProductivityTracker-Setup
SetupIconFile=dashboard\public\favicon.ico
UninstallDisplayIcon={app}\AIProductivityTracker.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\AIProductivityTracker\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AI Productivity Tracker"; Filename: "{app}\AIProductivityTracker.exe"
Name: "{group}\{cm:UninstallProgram,AI Productivity Tracker}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\AI Productivity Tracker"; Filename: "{app}\AIProductivityTracker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AIProductivityTracker.exe"; Description: "{cm:LaunchProgram,AI Productivity Tracker}"; Flags: nowait postinstall skipifsilent
