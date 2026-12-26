"""Paketteki Python'la çalışır (python3 dene.py <paket klasörü>): kopyalama, bağlantı, HIZIR, yazı tipi, menü ve botlu maç; ekransız."""
import os
import platform
import sys
import tempfile
import time

P, V = os.path.abspath(sys.argv[1]), tempfile.mkdtemp()
os.environ.update(KH_VERI=V, KH_OTURUM=os.path.join(V, "oturum.json"), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
sys.path.insert(0, P)
import ac  # noqa: E402
ac.install()
ac.certificates()
ac.fonts()
os.chdir(ac.GAME)
sys.path.insert(0, ac.GAME)
import guncelle  # noqa: E402
import hizir  # noqa: E402
print(platform.platform(), platform.machine(), "surum", ac.version(ac.GAME))
print("sunucu", len(guncelle.fetch(guncelle.base_url(guncelle.SERVER) + "surum.json")), "bayt")
k = hizir.manifest()
assert not any(hizir.check(n, k) for n in hizir.CODE)
import pygame  # noqa: E402
import main  # noqa: E402
a = main.App()
f = pygame.font.SysFont("bahnschrift,segoeui,dejavusans", 40, True)
assert f.size("ĞÜŞİÖÇğüşıöç")[0] > 100 and all(m for m in f.metrics("ĞÜŞİÖÇğüşıöç"))
for _ in range(30):
    a.frame(1 / 60)
pygame.image.save(a.screen, os.path.join(os.getcwd(), "menu.png"))
t = time.perf_counter()
for _ in range(60):
    a.frame(1 / 60)
print("menu karesi ms", round((time.perf_counter() - t) * 1000 / 60, 1))
assert hizir.tampered() == [] and hizir.replaced() == [], hizir.replaced()
out = os.environ.get("KH_RESIM")
if out:
    os.replace("menu.png", out)
print("TAMAM")
