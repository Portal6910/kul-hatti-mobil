"""Paketi kurar:  python yap.py mac | linux   (mac yalnız Mac'te, linux yalnız Linux'ta: kısayollar ve izinler bozulmasın)
Python, pygame ve oyun resmi yerlerinden iner; sabit özetleri tutmayan dosya kullanılmaz."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cikti")
GAME = "https://kul-hatti.onrender.com/guncelle/"
PBS = "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.11.18%2B20261215-{}-install_only_stripped.tar.gz"
FONT = "https://raw.githubusercontent.com/google/fonts/a04e6ec99c9aed70c07bcefd8ef4de8b17673cdc/ofl/barlowsemicondensed/"
PY = {"arm64": ("aarch64-apple-darwin", "4532afc17efb9c01267f8ff8e691b5cbd7479e5dfa77c8987043c8d6124af2c8", ["macosx_11_0_arm64", "macosx_10_11_universal2"]),
      "x86_64": ("x86_64-apple-darwin", "56b1ed9e7e9a6b70e827026058a0fdba5bbaab843df22d0da376a05a99feea15", ["macosx_10_9_x86_64", "macosx_10_11_universal2"])}
LINUX = {"x86_64": ("x86_64-unknown-linux-gnu", "5f30d27b1b62ad31d6a229d8da25a8d331fecde5ee64f8aef0ed53be0dadd0a3", ["manylinux2014_x86_64", "manylinux_2_17_x86_64"])}
NEED = ["pygame-ce==2.5.8", "numpy==1.26.4", "certifi==2026.11.20"]
CODE = ("audio.py", "baslat.py", "figures.py", "guncelle.py", "guns.py", "hizir.py", "main.py", "net.py", "render.py", "world.py")


def get(url):
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.read()


def game(to):
    """Oyuncuların indirdiği canlı sürüm."""
    os.makedirs(to)
    m = json.loads(get(GAME + "surum.json"))
    for n, h in m["dosyalar"].items():
        if n not in CODE + ("BENIOKU.txt",):
            continue
        d = get(GAME + n)
        assert hashlib.sha256(d).hexdigest() == h, n
        with open(os.path.join(to, n), "wb") as f:
            f.write(d)
    assert all(os.path.exists(os.path.join(to, n)) for n in CODE)
    with open(os.path.join(to, "dosyalar.json"), "w", encoding="utf-8") as f:
        json.dump({n: hashlib.sha256(open(os.path.join(to, n), "rb").read().replace(b"\r\n", b"\n")).hexdigest() for n in CODE}, f, indent=1)
    return int(m["surum"])


def python(to, arch, kind):
    name, digest, plats = kind[arch]
    d = get(PBS.format(name))
    assert hashlib.sha256(d).hexdigest() == digest, name
    tgz, tmp = os.path.join(OUT, arch + ".tgz"), os.path.join(OUT, "ac-" + arch)
    with open(tgz, "wb") as f:
        f.write(d)
    with tarfile.open(tgz) as t:
        t.extractall(tmp, filter="tar")
    p = os.path.join(to, "python-" + arch)
    shutil.move(os.path.join(tmp, "python"), p)
    shutil.rmtree(tmp)
    os.remove(tgz)
    lib = os.path.join(p, "lib", "python3.11")
    site = os.path.join(lib, "site-packages")
    shutil.rmtree(site)
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-compile", "--no-deps", "--only-binary", ":all:", "--implementation", "cp", "--python-version", "3.11",
                    *[x for q in plats for x in ("--platform", q)], "--target", site, *NEED], check=True)
    # oyunun kullanmadığı parçalar
    for x in ("test", "idlelib", "tkinter", "ensurepip", "lib2to3", "turtledemo", "pydoc_data", "site-packages/pygame/examples", "site-packages/pygame/tests",
              "site-packages/pygame/docs", "site-packages/bin", "site-packages/numpy/tests", "site-packages/numpy/f2py/tests"):
        shutil.rmtree(os.path.join(lib, *x.split("/")), ignore_errors=True)
    for x in ("include", "share", "lib/tcl8.6", "lib/tk8.6", "lib/tcl9.0", "lib/tk9.0", "lib/pkgconfig"):
        shutil.rmtree(os.path.join(p, *x.split("/")), ignore_errors=True)


def common(to, kinds):
    v = game(os.path.join(to, "oyun"))
    os.makedirs(os.path.join(to, "yazi"))
    for n in ("BarlowSemiCondensed-Medium.ttf", "BarlowSemiCondensed-Bold.ttf", "OFL.txt"):
        with open(os.path.join(to, "yazi", n), "wb") as f:
            f.write(get(FONT + n))
    for a in kinds:
        python(to, a, kinds)
    shutil.copy(os.path.join(HERE, "ac.py"), to)
    return v


def script(to):
    p = os.path.join(to, "KUL-HATTI")
    with open(os.path.join(HERE, "KUL-HATTI"), "rb") as f, open(p, "wb") as g:
        g.write(f.read().replace(b"\r\n", b"\n"))
    os.chmod(p, 0o755)


def mac():
    app = os.path.join(OUT, "dmg", "KUL HATTI.app")
    res, exe = os.path.join(app, "Contents", "Resources"), os.path.join(app, "Contents", "MacOS")
    os.makedirs(res)
    os.makedirs(exe)
    v = common(res, PY)
    script(exe)
    with open(os.path.join(HERE, "Info.plist"), encoding="utf-8") as f, open(os.path.join(app, "Contents", "Info.plist"), "w", encoding="utf-8") as g:
        g.write(f.read().replace("SURUM", str(v)))
    subprocess.run(["sips", "-z", "512", "512", "-s", "format", "icns", os.path.join(HERE, "ikon.png"), "--out", os.path.join(res, "ikon.icns")], check=True)
    # Apple hesabı yok: yerel imza. M serisi Mac imzasız dosyayı hiç çalıştırmaz.
    for d, _, fs in os.walk(res):
        for f in fs:
            p = os.path.join(d, f)
            if not os.path.islink(p) and open(p, "rb").read(4) in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
                subprocess.run(["codesign", "--force", "-s", "-", p], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(["codesign", "--force", "-s", "-", app], check=True)
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
    os.symlink("/Applications", os.path.join(OUT, "dmg", "Applications"))
    subprocess.run(["hdiutil", "create", "-volname", "KUL HATTI", "-srcfolder", os.path.join(OUT, "dmg"), "-ov", "-format", "UDZO", os.path.join(OUT, "KUL-HATTI-Mac.dmg")], check=True)


def linux():
    to = os.path.join(OUT, "KUL-HATTI")
    os.makedirs(to)
    common(to, LINUX)
    script(to)
    shutil.copy(os.path.join(HERE, "ikon.png"), to)
    with tarfile.open(os.path.join(OUT, "KUL-HATTI-Linux.tar.gz"), "w:gz") as t:
        t.add(to, "KUL-HATTI")


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    {"mac": mac, "linux": linux}[sys.argv[1]]()
    print([(f, os.path.getsize(os.path.join(OUT, f)) // 1000000) for f in os.listdir(OUT) if "." in f])
