"""Loopaper for Windows: plays a video as a live desktop wallpaper (behind icons)."""
import sys, os, json, ctypes
from PyQt5.QtCore import Qt, QTimer, QUrl
from PyQt5.QtGui import QColor, QFont, QPainter, QIcon, QPixmap
from PyQt5.QtWidgets import (QApplication, QFileDialog, QMenu, QSplashScreen,
                             QSystemTrayIcon, QAction)
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget

CFG = os.path.join(os.path.expanduser("~"), ".loopaper.json")


class Loading(QSplashScreen):
    """Animated loading screen: pulsing logo + progress bar."""
    def __init__(self):
        pm = QPixmap(520, 300); pm.fill(Qt.transparent)
        super().__init__(pm, Qt.WindowStaysOnTopHint)
        self.t = 0
        self.timer = QTimer(self, timeout=self.tick); self.timer.start(30)

    def tick(self):
        self.t += 1; self.repaint()

    def drawContents(self, p):
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor(15, 12, 30)); p.setPen(Qt.NoPen)
        p.drawRoundedRect(0, 0, 520, 300, 24, 24)
        for i in range(3):  # pulsing rings
            r = 30 + ((self.t * 2 + i * 25) % 75)
            c = QColor(140, 90, 255, max(0, 200 - int(r * 2.2)))
            p.setBrush(Qt.NoBrush); p.setPen(c)
            p.drawEllipse(260 - r, 105 - r, 2 * r, 2 * r)
        p.setPen(QColor("white")); p.setFont(QFont("Segoe UI", 30, QFont.Bold))
        p.drawText(0, 160, 520, 50, Qt.AlignCenter, "LOOPAPER")
        p.setFont(QFont("Segoe UI", 10)); p.setPen(QColor(170, 160, 210))
        p.drawText(0, 205, 520, 25, Qt.AlignCenter, "Weaving your video into a wallpaper" + "." * (self.t // 10 % 4))
        p.setBrush(QColor(50, 40, 90)); p.setPen(Qt.NoPen)
        p.drawRoundedRect(110, 255, 300, 8, 4, 4)
        p.setBrush(QColor(140, 90, 255))
        p.drawRoundedRect(110, 255, min(300, self.t * 3), 8, 4, 4)


def find_workerw():
    u = ctypes.windll.user32
    u.FindWindowW.restype = u.FindWindowExW.restype = ctypes.c_void_p
    u.FindWindowExW.argtypes = [ctypes.c_void_p] * 2 + [ctypes.c_wchar_p, ctypes.c_wchar_p]
    progman = u.FindWindowW("Progman", None)
    u.SendMessageTimeoutW(ctypes.c_void_p(progman), 0x052C, 0, 0, 0, 1000, None)
    found = []
    cb_t = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(hwnd, _):
        if u.FindWindowExW(hwnd, None, "SHELLDLL_DefView", None):
            found.append(u.FindWindowExW(None, hwnd, "WorkerW", None))
        return True
    u.EnumWindows(cb_t(cb), 0)
    return found[0] if found and found[0] else progman


def load_cfg():
    try: return json.load(open(CFG))
    except Exception: return {}


def main():
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
    splash = Loading(); splash.show(); app.processEvents()

    cfg = load_cfg()
    path = sys.argv[1] if len(sys.argv) > 1 else cfg.get("video")

    def pick():
        f, _ = QFileDialog.getOpenFileName(None, "Choose a video", "", "Videos (*.mp4 *.mkv *.mov *.avi *.webm)")
        return f
    if not path or not os.path.exists(path):
        path = pick()
    if not path: sys.exit(0)

    view = QVideoWidget(); view.setWindowFlags(Qt.FramelessWindowHint)
    view.setAspectRatioMode(Qt.KeepAspectRatioByExpanding)  # fill screen, crop edges
    player = QMediaPlayer(None, QMediaPlayer.VideoSurface)
    player.setVideoOutput(view); player.setMuted(True)
    player.mediaStatusChanged.connect(
        lambda s: (player.setPosition(0), player.play()) if s == QMediaPlayer.EndOfMedia else None)

    def play(p):
        player.setMedia(QMediaContent(QUrl.fromLocalFile(os.path.abspath(p)))); player.play()
        json.dump({"video": p}, open(CFG, "w"))

    view.show()
    if sys.platform == "win32":
        ctypes.windll.user32.SetParent(int(view.winId()), find_workerw())
        g = app.primaryScreen().geometry(); view.setGeometry(0, 0, g.width(), g.height())
    else:
        view.showFullScreen()  # Mac/Linux: fullscreen fallback
    play(path)

    tray = QSystemTrayIcon(QIcon(app.style().standardIcon(app.style().SP_MediaPlay)), app)
    menu = QMenu()
    menu.addAction("Change video", lambda: (lambda f: f and play(f))(pick()))
    mute = QAction("Sound on", checkable=True)
    mute.toggled.connect(lambda on: player.setMuted(not on)); menu.addAction(mute)
    menu.addAction("Quit Loopaper", app.quit)
    tray.setContextMenu(menu); tray.show()

    QTimer.singleShot(2200, splash.close)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
