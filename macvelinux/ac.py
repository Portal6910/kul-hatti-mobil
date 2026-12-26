"""KÜL HATTI'nın Mac ve Linux açılışı. Oyunun dosyaları değişmeden durur; burası yalnız bilgisayara uydurur.
Paketin içi salt okunur olabildiği için oyun oyuncunun kendi klasörüne kopyalanır, oradan açılır ve orada güncellenir."""
import os
import re
import shutil
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "oyun")                   # pakette gelen oyun
FONTS = os.path.join(HERE, "yazi")
if sys.platform == "darwin":
    DATA = os.path.expanduser("~/Library/Application Support/KUL HATTI")
else:
    DATA = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "kul-hatti")
DATA = os.environ.get("KH_VERI") or DATA
GAME = os.path.join(DATA, "oyun")


def version(folder):
    try:
        with open(os.path.join(folder, "net.py"), encoding="utf-8") as f:
            return int(re.search(r"^VERSION = (\d+)", f.read(), re.M)[1])
    except (OSError, TypeError, ValueError):
        return 0


def install():
    """İlk açılışta ya da paket daha yeniyse oyunu kopyalar. ayarlar.json'a dokunmaz; sürümü taşıyan net.py en son gider."""
    names = sorted(os.listdir(PACK), key=lambda n: n == "net.py")
    if version(GAME) >= version(PACK) and all(os.path.exists(os.path.join(GAME, n)) for n in names):
        return
    os.makedirs(GAME, exist_ok=True)
    for n in names:
        shutil.copyfile(os.path.join(PACK, n), os.path.join(GAME, n + ".yeni"))
        os.replace(os.path.join(GAME, n + ".yeni"), os.path.join(GAME, n))


def shortcut():
    """Linux'ta uygulama menüsüne oyunun kısayolunu koyar; klasör taşınırsa sonraki açılışta düzelir."""
    exe = os.environ.get("KH_ACICI")
    if sys.platform != "linux" or not exe:
        return
    p = os.path.join(os.path.dirname(DATA), "applications", "kul-hatti.desktop")
    text = f'[Desktop Entry]\nType=Application\nName=KÜL HATTI\nExec="{exe}"\nIcon={os.path.join(HERE, "ikon.png")}\nCategories=Game;\nTerminal=false\n'
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        pass


def certificates():
    """Paketteki Python'un sertifika listesi yok; sunucuya güvenli bağlanmak için gerekir."""
    try:
        import certifi
        os.environ.setdefault("SSL_CERT_FILE", certifi.where())
    except ImportError:
        pass


def fonts():
    """Oyunun Windows'taki yazı tipi burada yok: yerine paketteki benzeri kullanılır."""
    import pygame
    files = [os.path.join(FONTS, f"BarlowSemiCondensed-{k}.ttf") for k in ("Medium", "Bold")]
    if not all(os.path.exists(f) for f in files):
        return
    pygame.font.init()
    old = pygame.font.SysFont

    def sysfont(name, size, bold=False, italic=False, *a, **k):
        if "bahnschrift" not in str(name):
            return old(name, size, bold, italic, *a, **k)
        f = pygame.font.Font(files[bool(bold)], max(6, int(size)))
        f.set_italic(bool(italic))
        return f
    pygame.font.SysFont = sysfont


def show_error(text):
    """Oyun sessizce kapanmaz: hata ekranda kalır, resmi çekilip gönderilebilir."""
    try:
        with open(os.path.join(DATA, "hata.txt"), "w", encoding="utf8") as f:
            f.write(text)
    except OSError:
        pass
    import pygame
    pygame.init()
    s = pygame.display.set_mode((1100, 640))
    font, clock = pygame.font.Font(None, 24), pygame.time.Clock()
    lines = ["KUL HATTI acilamadi. Bu ekranin resmini gonder:", ""] + text.splitlines()[-20:]
    while not any(e.type in (pygame.QUIT, pygame.KEYDOWN) for e in pygame.event.get()):
        s.fill((40, 14, 20))
        for i, t in enumerate(lines):
            s.blit(font.render(t[:120], True, (255, 230, 220)), (20, 16 + i * 26))
        pygame.display.flip()
        clock.tick(10)


def main():
    try:
        os.environ.setdefault("KH_OTURUM", os.path.join(DATA, "oturum.json"))
        # güncelleme bitince oyun kendini sys.executable ile yeniden açar: o da bu dosyadan geçsin
        sys.executable = os.environ.get("KH_ACICI") or sys.executable
        install()
        shortcut()
        certificates()
        fonts()
        os.chdir(GAME)
        sys.path[0] = GAME
        import baslat
        baslat.main()
    except Exception:
        text = traceback.format_exc()
        print(text, file=sys.stderr)
        show_error(text)


if __name__ == "__main__":
    main()
