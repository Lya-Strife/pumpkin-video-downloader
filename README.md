# 🎃 Pumpkin Video Downloader

> 🤖 Heavily vibe-coded project.

Video and audio downloader for Windows built on [yt-dlp](https://github.com/yt-dlp/yt-dlp), with support for whole playlists and a Halloween theme.

## Features

- Video downloads up to 4K, merged into MP4
- Audio-only downloads: mp3, m4a, wav, flac, opus
- Whole playlists, saved in their own folder with numbered files
- Checks for a new yt-dlp release and installs it automatically
- Candy corn progress bar 🍬

## Download

Get the latest ZIP from [Releases](../../releases/latest), extract it and run `Pumpkin Video Downloader.exe`.

## Build

Requirements: Windows 10 or 11, [Python](https://www.python.org/downloads/) 3.10 or newer, and an internet connection.

1. Click **Code → Download ZIP** and extract it.
2. Double-click `crea_exe.bat`. It installs yt-dlp and PyInstaller, downloads FFmpeg and Deno, and builds the program.
3. When it finishes, the script shows where the program is.

Keep the whole program folder together: the `.exe` does not work on its own.

The build script's messages are in Italian.

## Usage

1. Paste a video or playlist URL.
2. Choose video quality or audio format.
3. Tick **Download entire playlist** if needed.
4. Click **Download**. Files are saved to your `Downloads` folder unless you pick another one.

## Automatic updates

On the first download of each session, the app asks GitHub for the latest yt-dlp release. If there is a new one, it downloads it, verifies its checksum and stores it in `%LOCALAPPDATA%\PumpkinDownloader`.

## Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/) ([yt-dlp builds](https://github.com/yt-dlp/FFmpeg-Builds))
- [Deno](https://deno.com/)

These tools are covered by their own licenses.

## Disclaimer

Only download content you have the right to download, and respect the terms of service of the websites you use.

## License

[The Unlicense](LICENSE), for the code in this repository.
