; Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic) — licence PolyForm Noncommercial 1.0.0
; Installateur Inno Setup 6 : installe pour l'utilisateur courant (pas de droits admin),
; enregistre l'écran de veille et ajoute un raccourci « Mosaic Saver » au menu Démarrer.
#define AppName "Mosaic Saver"
#define AppVersion "0.2.1"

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
; Question posée à la désinstallation : %1 = taille, %2 et %3 = dossiers
en.AskDelData=Also delete Mosaic Saver's internal data?%n%nThis is only Mosaic Saver's own database: the color analysis of your images, the thumbnails it created and its settings (%1 in total), in:%n%2%n%3%n%nYour photos themselves are NOT affected: they will be neither deleted nor modified.%n%nChoose "No" to keep this data (useful if you reinstall: no need to analyze your images again).
fr.AskDelData=Supprimer aussi les données internes de Mosaic Saver ?%n%nIl s'agit uniquement de la base de données propre à Mosaic Saver : l'analyse des couleurs de vos images, les vignettes qu'il a créées et sa configuration (%1 au total), dans :%n%2%n%3%n%nVos photos elles-mêmes ne sont PAS concernées : elles ne seront ni supprimées ni modifiées.%n%nChoisissez « Non » pour garder ces données (utile en cas de réinstallation : pas besoin de réanalyser vos images).
es.AskDelData=¿Eliminar también los datos internos de Mosaic Saver?%n%nSe trata solo de la base de datos propia de Mosaic Saver: el análisis de color de sus imágenes, las miniaturas que creó y su configuración (%1 en total), en:%n%2%n%3%n%nSus fotos NO se ven afectadas: no se eliminarán ni se modificarán.%n%nElija «No» para conservar estos datos (útil si reinstala: no habrá que volver a analizar las imágenes).
pt.AskDelData=Eliminar também os dados internos do Mosaic Saver?%n%nTrata-se apenas da base de dados própria do Mosaic Saver: a análise de cores das suas imagens, as miniaturas que criou e a sua configuração (%1 no total), em:%n%2%n%3%n%nAs suas fotografias NÃO são afetadas: não serão eliminadas nem modificadas.%n%nEscolha «Não» para manter estes dados (útil se reinstalar: não será preciso analisar as imagens de novo).
ptbr.AskDelData=Excluir também os dados internos do Mosaic Saver?%n%nTrata-se apenas do banco de dados próprio do Mosaic Saver: a análise de cores das suas imagens, as miniaturas que ele criou e a configuração (%1 no total), em:%n%2%n%3%n%nSuas fotos NÃO são afetadas: elas não serão excluídas nem modificadas.%n%nEscolha "Não" para manter esses dados (útil se reinstalar: não será preciso analisar as imagens de novo).
ru.AskDelData=Удалить также внутренние данные Mosaic Saver?%n%nЭто только собственная база данных Mosaic Saver: цветовой анализ ваших изображений, созданные им миниатюры и настройки (всего %1), в папках:%n%2%n%3%n%nСами фотографии НЕ затрагиваются: они не будут ни удалены, ни изменены.%n%nВыберите «Нет», чтобы сохранить эти данные (пригодится при переустановке: не придётся заново анализировать изображения).
en.DelDataFailed=Some files could not be deleted. You can remove these folders by hand:%n%1%n%2
fr.DelDataFailed=Certains fichiers n'ont pas pu être supprimés. Vous pouvez effacer ces dossiers à la main :%n%1%n%2
es.DelDataFailed=No se pudieron eliminar algunos archivos. Puede borrar estas carpetas a mano:%n%1%n%2
pt.DelDataFailed=Não foi possível eliminar alguns ficheiros. Pode apagar estas pastas manualmente:%n%1%n%2
ptbr.DelDataFailed=Não foi possível excluir alguns arquivos. Você pode apagar estas pastas manualmente:%n%1%n%2
ru.DelDataFailed=Не удалось удалить некоторые файлы. Эти папки можно удалить вручную:%n%1%n%2
; Unités de taille et séparateur décimal
en.UnitKB=KB
fr.UnitKB=Ko
es.UnitKB=KB
pt.UnitKB=KB
ptbr.UnitKB=KB
ru.UnitKB=КБ
en.UnitMB=MB
fr.UnitMB=Mo
es.UnitMB=MB
pt.UnitMB=MB
ptbr.UnitMB=MB
ru.UnitMB=МБ
en.UnitGB=GB
fr.UnitGB=Go
es.UnitGB=GB
pt.UnitGB=GB
ptbr.UnitGB=GB
ru.UnitGB=ГБ
en.DecSep=.
fr.DecSep=,
es.DecSep=,
pt.DecSep=,
ptbr.DecSep=,
ru.DecSep=,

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

{ Taille totale (octets) d'un dossier et de ses sous-dossiers ; 0 s'il n'existe pas. }
function DirSize(const Dir: String): Int64;
var
  FR: TFindRec;
  Hi: Int64;
begin
  Result := 0;
  if FindFirst(AddBackslash(Dir) + '*', FR) then
    try
      repeat
        if (FR.Name <> '.') and (FR.Name <> '..') then
          if (FR.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0 then
            Result := Result + DirSize(AddBackslash(Dir) + FR.Name)
          else
          begin
            Hi := FR.SizeHigh;
            Result := Result + Hi * 65536 * 65536 + FR.SizeLow;
          end;
      until not FindNext(FR);
    finally
      FindClose(FR);
    end;
end;

{ Taille lisible : « 850 Ko », « 37 Mo », « 2,4 Go » (unités et virgule selon la langue). }
function SizeText(Bytes: Int64): String;
var
  KB, MB, GB: Int64;
begin
  KB := 1024;
  MB := KB * 1024;
  GB := MB * 1024;
  if Bytes < MB then
    Result := IntToStr((Bytes + KB - 1) div KB) + ' ' + CustomMessage('UnitKB')
  else if Bytes < GB then
    Result := IntToStr((Bytes + MB div 2) div MB) + ' ' + CustomMessage('UnitMB')
  else
    Result := IntToStr(Bytes div GB) + CustomMessage('DecSep')
              + IntToStr((Bytes mod GB) * 10 div GB) + ' ' + CustomMessage('UnitGB');
end;

{ Propose de supprimer la base, les vignettes et la configuration (jamais les photos).
  « Non » par défaut ; rien n'est demandé ni supprimé en désinstallation silencieuse. }
procedure AskDeleteData;
var
  ConfDir, CacheDir, Size, Question: String;
begin
  ConfDir := ExpandConstant('{userappdata}\mosaicsaver');
  CacheDir := ExpandConstant('{localappdata}\mosaicsaver');
  if UninstallSilent or not (DirExists(ConfDir) or DirExists(CacheDir)) then
    Exit;
  { Pas de ligne commençant par « [ » ici : Inno Setup la prendrait pour une section. }
  Size := SizeText(DirSize(ConfDir) + DirSize(CacheDir));
  Question := FmtMessage(CustomMessage('AskDelData'), [Size, ConfDir, CacheDir]);
  if MsgBox(Question, mbConfirmation, MB_YESNO or MB_DEFBUTTON2) <> IDYES then
    Exit;
  DelTree(ConfDir, True, True, True);
  DelTree(CacheDir, True, True, True);
  if DirExists(ConfDir) or DirExists(CacheDir) then
    MsgBox(FmtMessage(CustomMessage('DelDataFailed'), [ConfDir, CacheDir]), mbError, MB_OK);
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
  { Une fois le programme retiré : plus aucun processus ne tient la base ouverte. }
  if CurUninstallStep = usPostUninstall then
    AskDeleteData;
end;
