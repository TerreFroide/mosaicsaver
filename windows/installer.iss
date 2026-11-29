; Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic) — licence PolyForm Noncommercial 1.0.0
; Installateur Inno Setup 6 : installe pour l'utilisateur courant (pas de droits admin),
; enregistre l'écran de veille et ajoute un raccourci « Mosaic Saver » au menu Démarrer.
#define AppName "Mosaic Saver"
#define AppVersion "0.1.0"

[Setup]
AppId={{6F3B2C1E-8A4D-4E5B-9C7A-2D1E0F4B5A69}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Denis Grenier & Claude AI (Anthropic)
AppCopyright=Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
DefaultDirName={localappdata}\Programs\MosaicSaver
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
LicenseFile=..\LICENSE
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\MosaicSaver.exe
OutputDir=..\dist
OutputBaseFilename=MosaicSaver-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
ShowLanguageDialog=auto

[Languages]
; Langues fournies officiellement par Inno Setup ; pour les autres (chinois, hindi,
; arabe, bengali, ourdou) l'installateur s'affiche en anglais, le logiciel lui-même
; suit ensuite la langue de Windows.
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "pt"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"

[CustomMessages]
en.SetSaver=Set Mosaic Saver as the screen saver
fr.SetSaver=Définir Mosaic Saver comme écran de veille
es.SetSaver=Establecer Mosaic Saver como protector de pantalla
pt.SetSaver=Definir o Mosaic Saver como proteção de ecrã
ptbr.SetSaver=Definir o Mosaic Saver como proteção de tela
ru.SetSaver=Сделать Mosaic Saver заставкой
en.Configure=Open the settings (choose your image folders)
fr.Configure=Ouvrir la configuration (choisir vos répertoires d'images)
es.Configure=Abrir la configuración (elegir sus carpetas de imágenes)
pt.Configure=Abrir a configuração (escolher as pastas de imagens)
ptbr.Configure=Abrir a configuração (escolher as pastas de imagens)
ru.Configure=Открыть настройки (выбрать папки с изображениями)

[Tasks]
Name: "setsaver"; Description: "{cm:SetSaver}"

[Files]
Source: "..\dist\MosaicSaver\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\MosaicSaver.exe"; Parameters: "config"
Name: "{autoprograms}\{#AppName} (test)"; Filename: "{app}\MosaicSaver.exe"; Parameters: "run"

[Registry]
Root: HKCU; Subkey: "Control Panel\Desktop"; ValueType: string; ValueName: "SCRNSAVE.EXE"; ValueData: "{code:ScrPath}"; Tasks: setsaver
Root: HKCU; Subkey: "Control Panel\Desktop"; ValueType: string; ValueName: "ScreenSaveActive"; ValueData: "1"; Tasks: setsaver

[Run]
Filename: "{app}\MosaicSaver.exe"; Parameters: "config"; Description: "{cm:Configure}"; Flags: postinstall nowait skipifsilent

[Code]
function ScrPath(Param: String): String;
begin
  Result := GetShortName(ExpandConstant('{app}\MosaicSaver.scr'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Current: String;
begin
  { À la désinstallation, on retire l'écran de veille seulement s'il s'agit du nôtre. }
  if CurUninstallStep = usUninstall then
    if RegQueryStringValue(HKCU, 'Control Panel\Desktop', 'SCRNSAVE.EXE', Current) then
      if (CompareText(Current, ScrPath('')) = 0) or
         (CompareText(Current, ExpandConstant('{app}\MosaicSaver.scr')) = 0) then
        RegDeleteValue(HKCU, 'Control Panel\Desktop', 'SCRNSAVE.EXE');
end;
