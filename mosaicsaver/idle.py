# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Détection d'inactivité sous Linux, sans dépendance à installer.

Ordre d'essai :
1. Wayland, protocole standard ext-idle-notify-v1 (KDE Plasma, Sway, Hyprland, niri,
   COSMIC, labwc…), parlé directement sur le socket Wayland en Python pur. Le
   compositeur tient compte des inhibitions (vidéo en cours…).
2. GNOME (Mutter) : D-Bus org.gnome.Mutter.IdleMonitor + inhibitions de session.
3. X11 : extension MIT-SCREEN-SAVER (libXss), par interrogation périodique.
4. swayidle, s'il est installé.

Chaque moteur expose wait_idle(timeout_s) : bloque jusqu'à ce que l'utilisateur soit
inactif depuis timeout_s secondes, puis revient. L'appelant lance l'économiseur,
attend qu'il se ferme, et recommence."""
import ctypes
import ctypes.util
import os
import shutil
import socket
import struct
import subprocess
import sys
import time

from . import config as C


class Unavailable(Exception):
    pass


# --------------------------------------------------------------------- Wayland
class WaylandIdle:
    """Client Wayland minimal : wl_registry, wl_seat, ext_idle_notifier_v1."""
    name = "wayland ext-idle-notify-v1"

    def __init__(self):
        disp = os.environ.get("WAYLAND_DISPLAY")
        if not disp:
            raise Unavailable("WAYLAND_DISPLAY absent")
        path = disp if disp.startswith("/") else os.path.join(
            os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"), disp)
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.sock.connect(path)
        except OSError as e:
            raise Unavailable(f"{path}: {e}")
        self.buf = b""
        self.next_id = 2                     # 1 = wl_display
        self.globals = {}                    # interface -> (name, version)
        self.registry = self._new_id()
        self._send(1, 1, struct.pack("=I", self.registry))      # wl_display.get_registry
        self._roundtrip()
        if "ext_idle_notifier_v1" not in self.globals or "wl_seat" not in self.globals:
            self.sock.close()
            raise Unavailable("ext_idle_notifier_v1 non proposé par le compositeur")
        self.seat = self._bind("wl_seat", 1)
        self.notifier = self._bind("ext_idle_notifier_v1", 1)
        self.notification = None
        self.idle = False

    # -- protocole
    def _new_id(self):
        self.next_id += 1
        return self.next_id - 1

    @staticmethod
    def _string(s):
        b = s.encode() + b"\0"
        return struct.pack("=I", len(b)) + b + b"\0" * (-len(b) % 4)

    def _send(self, obj, opcode, payload=b""):
        self.sock.sendall(struct.pack("=II", obj, ((8 + len(payload)) << 16) | opcode) + payload)

    def _bind(self, iface, version):
        name, _ = self.globals[iface]
        new = self._new_id()
        self._send(self.registry, 0, struct.pack("=I", name) + self._string(iface)
                   + struct.pack("=II", version, new))
        return new

    def _read_event(self):
        while True:
            if len(self.buf) >= 8:
                obj, word = struct.unpack_from("=II", self.buf)
                size = word >> 16
                if len(self.buf) >= size:
                    body, self.buf = self.buf[8:size], self.buf[size:]
                    return obj, word & 0xFFFF, body
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("connexion Wayland fermée")
            self.buf += chunk

    def _dispatch(self, obj, op, body):
        if obj == 1 and op == 0:                                   # wl_display.error
            oid, code, ln = struct.unpack_from("=III", body)
            raise RuntimeError(f"wayland error {code} on {oid}: {body[12:12 + ln - 1].decode()}")
        if obj == self.registry and op == 0:                      # wl_registry.global
            name, ln = struct.unpack_from("=II", body)
            iface = body[8:8 + ln - 1].decode()
            ver = struct.unpack_from("=I", body, 8 + ln + (-ln % 4))[0]
            self.globals[iface] = (name, ver)
        elif obj == self.notification:
            if op == 0:
                self.idle = True                                   # idled
            elif op == 1:
                self.idle = False                                  # resumed

    def _roundtrip(self):
        cb = self._new_id()
        self._send(1, 0, struct.pack("=I", cb))                    # wl_display.sync
        while True:
            obj, op, body = self._read_event()
            if obj == cb:
                return
            self._dispatch(obj, op, body)

    def wait_idle(self, timeout_s):
        if self.notification is not None:
            self._send(self.notification, 0)                       # destroy
        self.notification = self._new_id()
        self.idle = False
        self._send(self.notifier, 1, struct.pack("=III", self.notification,
                                                 max(1, int(timeout_s * 1000)), self.seat))
        while not self.idle:
            self._dispatch(*self._read_event())


# ----------------------------------------------------------------------- GNOME
def _gdbus(*args):
    r = subprocess.run(["gdbus", "call", "--session", *args], capture_output=True,
                       text=True, timeout=5, env=C.system_env())
    if r.returncode:
        raise Unavailable(r.stderr.strip())
    return r.stdout.strip()


class GnomeIdle:
    name = "GNOME Mutter IdleMonitor"

    def __init__(self):
        if not shutil.which("gdbus"):
            raise Unavailable("gdbus absent")
        self.idle_ms()

    def idle_ms(self):
        out = _gdbus("--dest", "org.gnome.Mutter.IdleMonitor", "--object-path",
                     "/org/gnome/Mutter/IdleMonitor/Core", "--method",
                     "org.gnome.Mutter.IdleMonitor.GetIdletime")
        return int(out.strip("(),").split()[-1])

    def inhibited(self):
        try:   # 8 = inhibition de la mise en veille d'inactivité
            return "true" in _gdbus("--dest", "org.gnome.SessionManager", "--object-path",
                                    "/org/gnome/SessionManager", "--method",
                                    "org.gnome.SessionManager.IsInhibited", "8")
        except Exception:
            return False

    def wait_idle(self, timeout_s):
        _poll(lambda: self.idle_ms() / 1000, self.inhibited, timeout_s)


# ------------------------------------------------------------------------- X11
class X11Idle:
    name = "X11 MIT-SCREEN-SAVER"

    class _Info(ctypes.Structure):
        _fields_ = [("window", ctypes.c_ulong), ("state", ctypes.c_int),
                    ("kind", ctypes.c_int), ("til_or_since", ctypes.c_ulong),
                    ("idle", ctypes.c_ulong), ("eventMask", ctypes.c_ulong)]

    def __init__(self):
        if not os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
            raise Unavailable("pas de session X11")   # sous XWayland, l'inactivité est fausse
        xlib = ctypes.util.find_library("X11")
        xss = ctypes.util.find_library("Xss")
        if not (xlib and xss):
            raise Unavailable("libX11/libXss absentes")
        self.x = ctypes.CDLL(xlib)
        self.s = ctypes.CDLL(xss)
        self.x.XOpenDisplay.restype = ctypes.c_void_p
        self.x.XDefaultRootWindow.restype = ctypes.c_ulong
        self.x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        self.s.XScreenSaverAllocInfo.restype = ctypes.POINTER(self._Info)
        self.s.XScreenSaverQueryInfo.argtypes = [ctypes.c_void_p, ctypes.c_ulong,
                                                 ctypes.POINTER(self._Info)]
        self.dpy = self.x.XOpenDisplay(None)
        if not self.dpy:
            raise Unavailable("XOpenDisplay")
        ev, err = ctypes.c_int(), ctypes.c_int()
        self.s.XScreenSaverQueryExtension.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                                                      ctypes.POINTER(ctypes.c_int)]
        if not self.s.XScreenSaverQueryExtension(self.dpy, ctypes.byref(ev), ctypes.byref(err)):
            raise Unavailable("extension MIT-SCREEN-SAVER absente")
        self.root = self.x.XDefaultRootWindow(self.dpy)
        self.info = self.s.XScreenSaverAllocInfo()

    def idle_s(self):
        self.s.XScreenSaverQueryInfo(self.dpy, self.root, self.info)
        return self.info.contents.idle / 1000

    def wait_idle(self, timeout_s):
        _poll(self.idle_s, lambda: False, timeout_s)


def _poll(idle_s, inhibited, timeout_s):
    while True:
        left = timeout_s - idle_s()
        if left <= 0 and not inhibited():
            return
        time.sleep(min(max(left, 5.0), 30.0))


# -------------------------------------------------------------------- swayidle
class SwayIdle:
    name = "swayidle"

    def __init__(self):
        self.path = shutil.which("swayidle")
        if not self.path:
            raise Unavailable("swayidle absent")

    def wait_idle(self, timeout_s):
        # swayidle affiche une ligne quand le délai est atteint, puis on l'arrête
        p = subprocess.Popen([self.path, "-w", "timeout", str(max(1, int(timeout_s))),
                              "echo idle"], stdout=subprocess.PIPE, text=True,
                             env=C.system_env())
        try:
            for line in p.stdout:
                if line.strip() == "idle":
                    return
            raise RuntimeError("swayidle s'est arrêté")
        finally:
            p.terminate()
            p.wait()


BACKENDS = (WaylandIdle, GnomeIdle, X11Idle, SwayIdle)


def detect():
    """Premier moteur disponible, ou None. -> (instance|None, [raisons d'échec])."""
    errors = []
    for cls in BACKENDS:
        try:
            return cls(), errors
        except Exception as e:
            errors.append(f"{cls.name}: {e}")
    return None, errors


def available():
    """Indique sans effet de bord durable si l'inactivité peut être détectée."""
    eng, _ = detect()
    if eng is not None and hasattr(eng, "sock"):
        eng.sock.close()
    return eng is not None


if __name__ == "__main__":   # test : python -m mosaicsaver.idle [secondes]
    eng, errs = detect()
    print("moteur :", eng.name if eng else None, *errs, sep="\n  ")
    if eng:
        t = float(sys.argv[1]) if len(sys.argv) > 1 else 5
        for _ in range(2):
            eng.wait_idle(t)
            print(time.strftime("%H:%M:%S"), f"inactif depuis {t:g} s")
