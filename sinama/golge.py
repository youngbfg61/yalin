"""_() çeviri işlevini aynı adlı bir değişken gölgeliyor mu? Gölgeliyorsa o satır çalışırken çöker."""
import ast
import pathlib
import sys

kok = pathlib.Path(__file__).resolve().parent.parent / "sistem/dosyalar/usr"
hata = 0


def adlar(dugum):
    """İşlevin kendi kapsamında bağlanan adlar."""
    a = dugum.args
    s = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y]}
    yigin = [dugum.body] if isinstance(dugum, ast.Lambda) else list(dugum.body)
    while yigin:
        n = yigin.pop()
        if isinstance(n, (ast.FunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            s.add(n.id)
        yigin += ast.iter_child_nodes(n)
    return s


def gez(n, golge, dosya):
    global hata
    if isinstance(n, (ast.FunctionDef, ast.Lambda)):
        golge = golge or "_" in adlar(n)
    if golge and isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_":
        print(f"{dosya}:{n.lineno}: _() gölgelenmiş")
        hata += 1
    for c in ast.iter_child_nodes(n):
        gez(c, golge, dosya)


for f in sorted([*kok.glob("bin/*"), *kok.glob("lib/dagitim/*")]):
    m = f.read_text(encoding="utf-8")
    if m.startswith("#!/usr/bin/python3"):
        gez(ast.parse(m), False, f.name)
sys.exit(1 if hata else 0)
