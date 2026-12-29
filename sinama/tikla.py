"""QEMU'da mutlak konuma tıklar. Kullanım: tikla.py QMP_SOKETİ X Y  (1280x800 ekran)"""
import json
import socket
import sys
import time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
f = s.makefile("rw")


def gonder(komut, **a):
    f.write(json.dumps({"execute": komut, "arguments": a}) + "\n")
    f.flush()
    f.readline()


f.readline()
gonder("qmp_capabilities")
x, y = int(sys.argv[2]) * 32767 // 1280, int(sys.argv[3]) * 32767 // 800
gonder("input-send-event", events=[{"type": "abs", "data": {"axis": e, "value": v}} for e, v in (("x", x), ("y", y))])
time.sleep(0.3)
for b in (True, False):
    gonder("input-send-event", events=[{"type": "btn", "data": {"down": b, "button": "left"}}])
    time.sleep(0.15)
