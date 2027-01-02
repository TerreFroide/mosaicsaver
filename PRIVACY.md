# Mosaic Saver privacy policy

*[Version française](PRIVACY.fr.md)*

Effective date: January 2, 2027. Applies to Mosaic Saver for Windows and Linux, published by Denis Grenier.

## In short

Mosaic Saver works entirely on your computer. It has no account, advertising, telemetry, analytics, crash reporting or update check, and it contains no feature that sends your photos or any other data over the network. The publisher receives nothing from the software.

## What the software reads

Mosaic Saver reads the image files in the folders you choose, and in their subfolders if that option is on. The first-run assistant suggests your Pictures folder. It opens the photos for reading only: it never modifies, moves or deletes them.

It also reads the technical information it needs to work: screen sizes, system language and, on Linux, whether the session is idle.

## What the software stores

Everything below stays in your user profile.

| Data | Content | Windows | Linux |
|---|---|---|---|
| Image database (`index.sqlite`) | For each photo: file path, modification date, file size, dimensions, mean color, contrast and thumbnail path. Also the screen aspect ratio and the date of the last update. | `%LOCALAPPDATA%\mosaicsaver\` | `~/.cache/mosaicsaver/` |
| Thumbnails (`thumbs`) | A reduced copy of each photo. EXIF data, including camera details and GPS location, is not copied. A text comment embedded in an image file may be kept. | same folder | same folder |
| Working files | The settings used for the last preview, and a lock file while indexing is running. | same folder | same folder |
| Settings (`config.toml`) | Your options, including the chosen folders. | `%APPDATA%\mosaicsaver\` | `~/.config/mosaicsaver/` |

**Windows screen saver settings**: if you set Mosaic Saver as the screen saver, its location, the delay and the "On resume, display logon screen" choice are stored in the standard Windows settings of your account (`HKEY_CURRENT_USER\Control Panel\Desktop`).

**Linux startup and menu**: depending on your choices, a user service (`~/.config/systemd/user/mosaicsaver.service`), a menu entry and an icon (in `~/.local/share/`) are created. Error messages from the service may appear in your system journal and may contain file or folder names.

"Lock on exit" asks the operating system to lock the session. Mosaic Saver never sees or stores your password.

## Transmission and sharing

Mosaic Saver transmits nothing and shares nothing with the publisher or third parties. Some actions outside the software itself can use the network:
- if your photo folder is on a network drive or is synchronized by a cloud service such as OneDrive, reading the photos may make that service download them, under its own privacy policy;
- links in the help open in your web browser, only when you click them;
- downloading the software, for example from GitHub or with winget, is covered by the policies of those services.

If your own backup or synchronization tools cover the folders listed above, they may copy this data.

## Retention and deletion

The data is kept until you delete it; there is no automatic expiry. When a photo is deleted or its folder is removed from the settings, its database entry and thumbnail are removed at the next database update.

To delete everything:
- **Windows**: uninstall Mosaic Saver and answer *Yes* when asked whether to delete its internal data. The default answer is *No*, and a silent uninstall keeps the data. You can also delete the two folders listed above by hand.
- **Linux**: turn off the automatic start in the *Startup* tab, then delete the folders and files listed above, and the AppImage.

Your photos are never affected by these deletions.

## Security

The database, thumbnails and settings are not encrypted by Mosaic Saver. They are protected by your user account's file permissions, and by disk encryption if you use it. Anyone who can access your account or these folders can see the thumbnails and file names.

The screen saver displays your photos on your screens, so anyone nearby can see them. Choose folders whose content you are comfortable showing.

## Your controls

You can at any time:
- choose, change or remove the photo folders, and include subfolders or not;
- turn off the periodic update when the screen saver starts (*Automatic update* option set to 0);
- turn off the automatic start;
- open the folder that contains the database and thumbnails from the application's menu, and delete its content.

## Changes and contact

Changes to this policy are published on this page, and its history is public in the [GitHub repository](https://github.com/TerreFroide/mosaicsaver/commits/main/PRIVACY.md).

For any question, open an [issue on GitHub](https://github.com/TerreFroide/mosaicsaver/issues). Issues are public: do not include personal photos or information.
