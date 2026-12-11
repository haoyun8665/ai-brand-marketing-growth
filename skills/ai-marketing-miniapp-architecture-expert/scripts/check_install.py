"""Read-only installation check; does not build a demo or start any service."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]
EXPECTED="ai-marketing-miniapp-architecture-expert"
DISPLAY="08Brand Miniapp"
def main():
    raw=(ROOT/"SKILL.md").read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), "SKILL.md must be UTF-8 without BOM"
    text=raw.decode("utf-8")
    front=re.match(r"^---\n([\s\S]*?)\n---\n",text)
    assert front, "Invalid frontmatter"
    assert re.search(r"^name: "+EXPECTED+r"\s*$",front[1],re.M), "Unexpected skill id"
    version=(ROOT/"VERSION").read_text().strip()
    assert 'version: "'+version+'"' in front[1], "Version mismatch"
    required=["README.md","agents/openai.yaml","agents/workbuddy.json","references/visual-direction.md","references/asset-sourcing.md","references/interaction-content.md","references/delivery-wechat.md","assets/guide-workflow-series.png","scripts/build_offline.py","scripts/audit_demo.py","scripts/test_helpers.py"]
    assert not [p for p in required if not (ROOT/p).is_file()], "Incomplete package"
    for p in ROOT.rglob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)",p.read_text()):
            if "://" not in target and not target.startswith("#"):
                assert (p.parent/target.split("#")[0]).exists(), "Missing reference: "+target
    for p in (ROOT/"scripts").glob("*.py"):
        compile(p.read_text(),str(p),"exec")
    profile=json.loads((ROOT/"agents/workbuddy.json").read_text())
    assert profile["step"]=="08" and profile["display_name"]==DISPLAY
    assert 'display_name: "'+DISPLAY+'"' in (ROOT/"agents/openai.yaml").read_text()
    if re.search(r"^display_name:",front[1],re.M):
        assert 'display_name: "'+DISPLAY+'"' in front[1], "WorkBuddy display mismatch"
    print("PASS "+EXPECTED+" "+version+" · files, UTF-8, references, metadata and script syntax checked; host registration and product QA are separate")
if __name__=="__main__":main()
