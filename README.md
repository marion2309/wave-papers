# 🌀 Loopaper
**Turn any video into a live wallpaper.** Give it a clip (a Loki POV, a rain loop, anything) and it plays forever behind your icons.

| Platform | Folder | Stack |
|---|---|---|
| Windows PC | `desktop/` | Python + PyQt5 |
| Android phone | `android/` | Kotlin + WallpaperService |

Both show an animated **Loopaper loading screen** on launch.

## PC (Windows 10/11)
```bash
cd desktop
pip install -r requirements.txt
python loopaper.py            # pick a video in the dialog
python loopaper.py my.mp4     # or pass it directly
```
Right-click the tray icon to change the video, mute/unmute, or quit. Your last video is remembered.
Tip: if a video won't play, install [LAV Filters](https://github.com/Nevcairiel/LAVFilters/releases) for codecs. Re-encoding to H.264 MP4 always works.

## Phone (Android 7+)
1. Open `android/` in **Android Studio** and press Run (or Build > Build APK).
2. Open Loopaper > **Pick video** > **Set as live wallpaper** > Apply.

The video loops silently, pauses when the screen is off (saves battery), and crops to fill the screen.

## iPhone note
iOS does not allow third-party apps to set live wallpapers from video. Convert the video to a Live Photo and set it from Photos instead.

## License
MIT
