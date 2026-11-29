#define MyAppName "PixPress"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "LEART-2k"
#define MyAppURL "https://github.com/LEART-2k/PixPress"
#define MyAppExeName "PixPress.exe"

[Setup]
AppId={{8E4A7C2D-6F1B-4D9A-9C3E-5B2A1F8D4E70}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=output
OutputBaseFilename=PixPress-Setup-{#MyAppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\PixPress\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
var
  DeleteUserData: Boolean;

procedure AskDeleteUserData();
var
  Form: TSetupForm;
  InfoLabel: TNewStaticText;
  DataCheckBox: TNewCheckBox;
  OkButton: TNewButton;
  UserDataDir: String;
begin
  DeleteUserData := False;
  UserDataDir := ExpandConstant('{localappdata}\PixPress');

  if not DirExists(UserDataDir) then
    Exit;

  Form := CreateCustomForm();
  try
    Form.ClientWidth := ScaleX(430);
    Form.ClientHeight := ScaleY(165);
    Form.Caption := 'Удаление данных PixPress';
    Form.Center;

    InfoLabel := TNewStaticText.Create(Form);
    InfoLabel.Parent := Form;
    InfoLabel.Left := ScaleX(16);
    InfoLabel.Top := ScaleY(16);
    InfoLabel.Width := Form.ClientWidth - ScaleX(32);
    InfoLabel.WordWrap := True;
    InfoLabel.Caption := 'Обнаружена папка с настройками и пользовательскими обоями PixPress:';

    DataCheckBox := TNewCheckBox.Create(Form);
    DataCheckBox.Parent := Form;
    DataCheckBox.Left := ScaleX(16);
    DataCheckBox.Top := ScaleY(56);
    DataCheckBox.Width := Form.ClientWidth - ScaleX(32);
    DataCheckBox.Caption := 'Удалить настройки (settings.json) и пользовательские обои';
    DataCheckBox.Checked := False;

    OkButton := TNewButton.Create(Form);
    OkButton.Parent := Form;
    OkButton.Width := ScaleX(100);
    OkButton.Height := ScaleY(28);
    OkButton.Left := (Form.ClientWidth - OkButton.Width) div 2;
    OkButton.Top := Form.ClientHeight - ScaleY(42);
    OkButton.Caption := 'Продолжить';
    OkButton.ModalResult := mrOk;
    OkButton.Default := True;

    if Form.ShowModal() = mrOk then
      DeleteUserData := DataCheckBox.Checked;
  finally
    Form.Free;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  UserDataDir: String;
begin
  if CurUninstallStep = usUninstall then
    AskDeleteUserData();

  if (CurUninstallStep = usPostUninstall) and DeleteUserData then
  begin
    UserDataDir := ExpandConstant('{localappdata}\PixPress');
    if DirExists(UserDataDir) then
      DelTree(UserDataDir, True, True, True);
  end;
end;