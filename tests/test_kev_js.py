"""kev.js: the home page's "update these" list. Runs the browser code under Node."""
import json, shutil, subprocess, pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
node = shutil.which("node")


@pytest.mark.skipif(not node, reason="needs Node")
def test_updates_list_each_product_once_and_keep_home_apart_from_work():
    def flaw(name, day, home):
        return {"id": "CVE-1", "name": name, "date_added": day, "due_date": day, "home": home}
    items = [flaw("Apple iOS and iPadOS", "2026-12-22", True), flaw("Apple Multiple Products", "2026-12-16", True),
             flaw("Google Chromium", "2026-12-16", True), flaw("NETGEAR Router", "2026-12-01", True),
             flaw("PaperCut NG/MF", "2026-12-30", False), flaw("PaperCut NG/MF", "2026-12-29", False)]
    js = (ROOT / "kev.js").read_text(encoding="utf-8") + "\nconsole.log(JSON.stringify(kevUpdates(%s)))" % json.dumps(items)
    out = json.loads(subprocess.run([node, "-e", js], capture_output=True, text=True, check=True, encoding="utf-8").stdout)
    assert [x["name"] for x in out["home"]] == ["iPhone, iPad and Mac", "Chrome and Edge on a computer", "NETGEAR Router"]
    assert out["home"][0]["how"] == "Settings > General > Software Update"
    assert out["work"] == ["PaperCut NG/MF"]
