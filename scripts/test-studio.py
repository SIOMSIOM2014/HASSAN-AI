from pathlib import Path
import re

parking = Path("web/parking.html").read_text(encoding="utf-8")
sky = Path("web/skywatch.html").read_text(encoding="utf-8")
hub = Path("web/index.html").read_text(encoding="utf-8")
cars = re.search(r"const names=\[(.*?)\];", parking, re.S)
assert cars, "Parking garage car list missing"
assert len(re.findall(r"'[^']+'", cars.group(1))) == 23, "Expected exactly 23 cars"
assert "localStorage.setItem('aig-parking-save'" in parking, "Progress saving missing"
assert "data.coins+=100" in parking and "costs[i]" in parking, "Virtual rewards or unlock purchases missing"
assert "function step()" in parking and "keys.forward" in parking and "keys.brake" in parking
assert "Parking Academy" in hub and "Sky Explorer" in hub
assert sky.count('<section class="slide') == 10, "Sky presentation must contain 10 slides"
assert all(name in sky for name in ("ترومسو", "لا بالما", "تكساس", "أتاكاما", "ماونا كيا", "ناميبيا"))
assert "ArrowRight" in sky and "ArrowLeft" in sky and "touchend" in sky
inline = re.findall(r'<script>(.*?)</script>', parking, re.S)
assert inline, "Parking simulation script missing"
Path("/tmp/aiglobal-parking.js").write_text("\\n".join(inline), encoding="utf-8")
inline_sky = re.findall(r'<script>(.*?)</script>', sky, re.S)
assert inline_sky, "Presentation navigation script missing"
Path("/tmp/aiglobal-sky.js").write_text("\\n".join(inline_sky), encoding="utf-8")
print("Studio checks passed: 23-car garage, virtual wallet, unlocks, parking controls, and 10-slide sky presentation.")
