# Windows compilation

This files gives commands intended to compile this application on Windows using MSYS/UCRTW64.

The following references have been used:
* https://devinsights.iblogger.org/msys2-environment-differences/
* https://geopjr.dev/blog/compiling-crystal-gtk4-apps-for-windows
* https://stackoverflow.com/questions/31492799/cross-compile-a-rust-application-from-linux-to-windows
* https://gtk-rs.org/docs-src/tutorial/cross
* https://github.com/qarmin/Instrukcje-i-Tutoriale/blob/master/GtkRsCross.md
* https://stackoverflow.com/questions/45444811/how-to-compiling-c-gtk3-program-in-linux-mint-for-windows

In MSYS2 UCRT64 (will clone the repo into `C:\msys64\home\$USER\SongRec-main` and build in `C:\msys64\home\$USER\SongRec-main\dist`):

```bash
A="mingw-w64-ucrt-x86_64-"
pacman -Sy ${A}git ${A}blueprint-compiler ${A}upx ${A}7zip unzip \
    grep ${A}sed diffutils ${A}gettext-runtime gettext ${A}gcc ${A}libadwaita \
    ${A}glib2 ${A}gtk4 ${A}pkgconf ${A}dbus ${A}openssl ${A}libsoup3 ${A}nsis \
    ${A}adwaita-icon-theme

# Clone repo if you didn't do it outside of MSYS2 already
git clone https://github.com/marin-m/SongRec.git SongRec-main
cd SongRec-main

./packaging/windows/build_msys2.sh # Build standalone binary + archive for installer

./dist/SongRec-standalone.exe # Test standalone binary

./packaging/windows/build_nsis.sh # Build installer

./dist/SongRec-installer.exe # Test installer
```

If you want to generate a MSIX bundle for the app, run in PowerShell (PowerShell needs to be launched as administrator or else will quit immediatly):

```powershell
winget install "MSIX Packaging Tool"
winget install Microsoft.WinAppCLI --source winget

MsixPackagingTool.exe create-package --template 'C:\msys64\home\Nvram\SongRec-main\packaging\windows\songrec_msix_template.xml'

winapp sign 'C:\msys64\home\Nvram\SongRec-main\dist\SongRec.msix' 'C:\msys64\home\Nvram\$CERTNAME.pfx' --password $PASSWORD
```
