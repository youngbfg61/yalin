"""Uygulamalarımızı anında açar: arkada hazır bekleyen süreç (dagitim/hazir) kendini çoğaltıp uygulamayı çalıştırır,
Python ve GTK'nın yüklenmesi beklenmez. Hazır süreç yoksa ya da bir terslik olursa uygulama her zamanki gibi açılır."""
import array
import json
import os
import socket
import sys

YER = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/nonexistent", "yalin-hazir")


def dene():
    if os.environ.get("YALIN_HIZLI") == "0" or getattr(sys, "yalin_cocuk", False) or not os.path.exists(YER):
        return
    yol = os.path.realpath(sys.argv[0])
    if not yol.startswith("/usr/bin/"):
        return
    s = socket.socket(socket.AF_UNIX)
    try:
        s.settimeout(3)
        s.connect(YER)
        g = json.dumps({"yol": yol, "arg": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd()}).encode()
        s.sendmsg([len(g).to_bytes(4, "big") + g[:60000]], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", (0, 1, 2)))])
        if len(g) > 60000:
            s.sendall(g[60000:])
        if s.recv(1) != b"+":
            return
    except OSError:
        return
    s.settimeout(None)
    try:
        k = s.recv(8)  # Uygulama kapanınca çıkış kodu gelir
    except KeyboardInterrupt:
        k = b"130"
    sys.stdout.flush()
    os._exit(int(k or 1))
