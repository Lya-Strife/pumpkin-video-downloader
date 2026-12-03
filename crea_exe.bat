@echo off
setlocal
cd /d "%~dp0"

py --version >nul 2>&1 || (echo Python non trovato: installalo da python.org e riprova. & goto fine)
if not exist video_downloader.py (echo Manca video_downloader.py in questa cartella. & goto fine)
if not exist iconpump.ico (echo Manca iconpump.ico in questa cartella. & goto fine)

echo [1/4] Installo yt-dlp e PyInstaller...
py -m pip install -U "yt-dlp[default]" pyinstaller || goto errore

echo [2/4] Scarico FFmpeg, circa 200 MB...
if not exist ffmpeg.exe (
    curl -L --fail -o ffmpeg.zip https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip || goto errore
    tar -xf ffmpeg.zip || goto errore
    copy /y ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe . >nul || goto errore
    copy /y ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe . >nul || goto errore
)
if not exist ffmpeg.exe goto errore
if not exist ffprobe.exe goto errore

echo [3/4] Scarico Deno, serve a yt-dlp per YouTube...
if not exist deno.exe (
    curl -L --fail -o deno.zip https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip || goto errore
    tar -xf deno.zip || goto errore
)
if not exist deno.exe goto errore

echo [4/4] Creo il programma, ci vuole qualche minuto...
py -m PyInstaller --noconfirm --clean --onedir --windowed --name VideoDownloader --icon iconpump.ico --collect-all yt_dlp_ejs --add-binary "ffmpeg.exe;." --add-binary "ffprobe.exe;." --add-binary "deno.exe;." video_downloader.py || goto errore

echo.
echo Fatto! Il programma si trova in: %~dp0dist\VideoDownloader\VideoDownloader.exe
goto fine

:errore
echo.
echo Qualcosa non ha funzionato: copia o fotografa il messaggio qui sopra.

:fine
pause