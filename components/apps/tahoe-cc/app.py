#!/usr/bin/env python3
"""macOS Tahoe style Control Center window (floating glass modules). D-Bus: local.TahoeCC /CC"""
import sys, os, ctypes, subprocess, time
from pathlib import Path
from PySide6.QtCore import QObject, Slot, Signal, ClassInfo, QUrl, QTimer, Qt, QProcess
from PySide6.QtGui import QColor, QRegion, QPainterPath, QFont
from PySide6.QtQuick import QQuickView
from PySide6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage
from PySide6.QtWidgets import QApplication
import shiboken6

HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(HERE.parent / 'tahoe-i18n'))
from tahoe_i18n import tr as i18n_tr

app = QApplication(sys.argv)
app.setDesktopFileName('local.tahoecc')
app.setApplicationName(i18n_tr('control_center_window_title'))
app.setQuitOnLastWindowClosed(False)
app.setQuitLockEnabled(False)
app.setFont(QFont('Inter', 10))

bus = QDBusConnection.sessionBus()
if bus.interface().isServiceRegistered('local.TahoeCC').value():
    QDBusInterface('local.TahoeCC', '/CC', 'local.TahoeCC', bus).call('toggle')
    sys.exit(0)

lib = ctypes.CDLL('libKF6WindowSystem.so.6')
_blur = getattr(lib, '_ZN14KWindowEffects16enableBlurBehindEP7QWindowbRK7QRegion')
_blur.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_void_p]
_contrast = getattr(lib, '_ZN14KWindowEffects24enableBackgroundContrastEP7QWindowbdddRK7QRegion')
_contrast.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_void_p]
_last = None


def apply_shapes(shapes):
    global _last
    region = QRegion()
    for s in shapes:
        x, y, w, h, r = [float(v) for v in s]
        if w < 2 or h < 2:
            continue
        p = QPainterPath()
        p.addRoundedRect(x + 0.5, y + 0.5, w - 1, h - 1, r, r)
        region = region.united(QRegion(p.toFillPolygon().toPolygon()))
    if region.isEmpty() or region == _last:   # an empty region would blur the whole window
        return
    _last = region
    view.setMask(region)
    w, r = shiboken6.getCppPointer(view)[0], shiboken6.getCppPointer(region)[0]
    _blur(w, True, r)
    _contrast(w, True, 1.0, 1.08, 1.8, r)


@ClassInfo({'D-Bus Interface': 'local.TahoeCC'})
class Bridge(QObject):
    hiddenAt = 0.0
    outputReady = Signal(str, str)      # key, stdout  (async command results for QML)

    @Slot()
    def toggle(self):
        if view.isVisible():
            self.dismiss()
        elif time.monotonic() - Bridge.hiddenAt > 0.35:   # the menu click that just closed us
            self.display()

    @Slot()
    def display(self):
        global _last
        _last = None
        # only one menu-bar popup at a time: close any open Tahoe menu right away
        bus.asyncCall(QDBusMessage.createMethodCall('local.TahoeMenus', '/Menus', 'local.TahoeMenus', 'dismiss'))
        _g = (view.screen() or app.primaryScreen()).geometry()   # KWin places CC top-right under the bar
        sampleBackground(_g.x() + _g.width() - view.width() + 14, _g.y() + 38, view.width() - 44, max(200, view.height() - 44))
        root.opened()
        view.show(); view.raise_(); view.requestActivate()

    @Slot()
    def dismiss(self):
        if view.isVisible():
            view.hide()
            Bridge.hiddenAt = time.monotonic()

    @Slot(result=bool)
    def visible(self):
        return view.isVisible()

    @Slot(str)
    def run(self, cmd):
        subprocess.Popen(['sh', '-c', cmd], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    @Slot(str, str)
    def outputAsync(self, key, cmd):
        # never block the GUI thread (a blocking nmcli call stalled the window for >1 s)
        proc = QProcess(self)
        proc.finished.connect(lambda *_: (self.outputReady.emit(key, bytes(proc.readAllStandardOutput()).decode(errors='replace')), proc.deleteLater()))
        proc.start('sh', ['-c', cmd])

    @Slot('QVariantList')
    def setShapes(self, shapes):
        if view.isVisible():
            apply_shapes(shapes)


bridge = Bridge()
view = QQuickView()
view.setColor(QColor('transparent'))
view.setFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
view.setTitle(i18n_tr('control_center_window_title'))
view.engine().addImportPath('@QTQML@')
view.engine().addImportPath(str(Path.home() / '.local/lib/qt6/qml'))
# --- adaptive glass (2026-11-26): QML darkens the glass on light wallpapers so white text stays
# readable (macOS dark-mode style). glassTone.dim: 0 = dark wallpaper (unchanged) .. 1 = white wallpaper.
# Wallpaper lightness comes from tahoe-bartint (local.TahoeBar glassLightness / glassLightnessChanged).
from PySide6.QtCore import Property as _GProp, SLOT as _GSLOT
from PySide6.QtDBus import QDBusInterface as _GQDI
class GlassTone(QObject):
    # dim: 0..1 how much the glass is made more solid so text stays readable
    #   dark appearance: grows on LIGHT wallpapers (glass -> dark); light appearance: grows on DARK wallpapers (glass -> white)
    # light: system appearance is light (black text, light glass)
    dimChanged = Signal()
    lightChanged = Signal()
    def __init__(self):
        super().__init__(); self._d = 0.0; self._v = -1.0; self._light = False
        self._wall = -1.0; self._local = -1.0   # wallpaper lightness / lightness right behind the glass
        b = QDBusConnection.sessionBus()
        b.connect('local.TahoeBar', '/Bar', 'local.TahoeBar', 'glassLightnessChanged', self, _GSLOT('onL(double)'))
        b.connect('local.TahoeBar', '/Bar', 'local.TahoeBar', 'appearanceChanged', self, _GSLOT('onA(QString)'))
        bar = _GQDI('local.TahoeBar', '/Bar', 'local.TahoeBar', b)
        a = bar.call('appearance').arguments()
        if a: self.onA(a[0])
        a = bar.call('glassLightness').arguments()
        if a: self.onL(a[0])
    def _recalc(self):
        v = self._local if self._local >= 0 else self._wall
        if v < 0: d = 0.0
        elif self._light: d = 0.0 if v > 0.55 else min(1.0, (0.55 - v) / 0.35)
        else: d = 0.0 if v < 0.45 else min(1.0, (v - 0.45) / 0.35)
        if abs(d - self._d) > 0.01:
            self._d = d; self.dimChanged.emit()
    @Slot(float)
    def onL(self, v):
        try: self._wall = float(v)
        except (TypeError, ValueError): return
        self._recalc()
    def setLocal(self, v):
        self._local = v; self._recalc()
    @Slot(str)
    def onA(self, a):
        l = (str(a) == 'light')
        if l != self._light:
            self._light = l; self.lightChanged.emit()
        self._recalc()
    def _dim(self): return self._d
    def _lt(self): return self._light
    dim = _GProp(float, _dim, notify=dimChanged)
    light = _GProp(bool, _lt, notify=lightChanged)
glassTone = GlassTone()

# Real background behind the glass (2026-12-04): ~/.local/libexec/tahoe-bgsample (KWin ScreenShot2,
# authorised by ~/.local/share/applications/local.tahoe.bgsample.desktop), sampled just before showing.
_BGSAMPLE = os.path.expanduser('~/.local/libexec/tahoe-bgsample')
def sampleBackground(x, y, w, h):
    try:
        g = (view.screen() or app.primaryScreen()).geometry()
        x = max(g.x(), min(x, g.x() + g.width() - w)); y = max(g.y(), y)
        h = min(h, g.y() + g.height() - y)
        out = subprocess.run([_BGSAMPLE, str(x), str(y), str(w), str(h)], capture_output=True, text=True, timeout=0.5)
        glassTone.setLocal(float(out.stdout.strip()) if out.returncode == 0 else -1.0)
    except Exception:
        glassTone.setLocal(-1.0)
view.rootContext().setContextProperty('glassTone', glassTone)
view.rootContext().setContextProperty('bridge', bridge)
view.setSource(QUrl.fromLocalFile(str(HERE / 'main.qml')))
if view.status() == QQuickView.Error:
    print([e.toString() for e in view.errors()], flush=True)
    sys.exit(1)
root = view.rootObject()
view.setResizeMode(QQuickView.SizeViewToRootObject)


bus.registerService('local.TahoeCC')
bus.registerObject('/CC', bridge, QDBusConnection.ExportAllSlots)
view.activeChanged.connect(lambda: QTimer.singleShot(120, lambda: bridge.dismiss() if view.isVisible() and not view.isActive() else None))
view.visibleChanged.connect(lambda v: root.pushShapes() if v else None)
sys.exit(app.exec())
