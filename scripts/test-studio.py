from pathlib import Path
import re
from html.parser import HTMLParser

game = Path("web/game.html").read_text(encoding="utf-8")
sky = Path("web/skywatch.html").read_text(encoding="utf-8")
hub = Path("web/index.html").read_text(encoding="utf-8")
assert len(re.findall(r"^\['", game, re.M)) >= 24, "Expected at least 24 cars"
assert "function physics(dt)" in game and "state.yaw" in game and "state.slip" in game
assert "if(wall&&state.collide<=0)" in game, "Collision response missing"
assert "function reset()" in game and "reward();" in game, "Restart reward banking missing"
assert "data-key=\"left\"" in game and "data-key=\"gas\"" in game
assert "serviceWorker.register" in game and "manifest.webmanifest" in game
assert game.count("id=\"mute\"") == 1
assert sky.count('<section class="slide') == 10, "Sky presentation must contain 10 slides"
assert all(name in sky for name in ("ترومسو", "لا بالما", "تكساس", "أتاكاما", "ماونا كيا", "ناميبيا"))
assert "ArrowRight" in sky and "ArrowLeft" in sky and "touchend" in sky
assert "Tokyo Drift Garage" in hub and "Sky Explorer" in hub
# Extract embedded scripts so Node can syntax-check browser JavaScript in CI.
module = re.search(r'<script type="module">(.*?)</script>', game, re.S)
assert module, "Three.js game module missing"
Path("/tmp/aiglobal-game.mjs").write_text(module.group(1), encoding="utf-8")
inline = re.findall(r'<script>(.*?)</script>', sky, re.S)
assert inline, "Presentation navigation script missing"
Path("/tmp/aiglobal-sky.js").write_text("\n".join(inline), encoding="utf-8")
print("Studio smoke checks passed: 24 cars, collision, restart, touch controls, mute, and 10 slides.")
