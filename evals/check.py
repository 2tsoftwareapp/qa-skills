"""Static checks for the plugin: skill frontmatter, manifests, shared block, links."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
blocks = set()
skills = sorted(p.parent for p in ROOT.glob("skills/*/SKILL.md"))
for d in skills:
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    name = re.search(r"^name: (.+)$", text, re.M)
    desc = re.search(r"^description: (.+)$", text, re.M)
    if not name or name.group(1) != d.name:
        errors.append(f"{d.name}: name differs from folder")
    if not desc or len(desc.group(1)) > 1024 or ": " in desc.group(1):
        errors.append(f"{d.name}: description missing, too long or unsafe YAML")
    required = ["Overview", "When to use", "Inputs", "Workflow", "Output", "Example",
                "Edge cases", "Done when", "Workspace rules"]
    found = [h for h in re.findall(r"^## (.+)$", text, re.M) if h in required]
    if found != required:
        errors.append(f"{d.name}: sections missing or out of order")
    if text.count("\n") > 500:
        errors.append(f"{d.name}: SKILL.md over 500 lines")
    if not re.fullmatch(r"(?!-)(?!.*--)[a-z0-9-]{1,64}(?<!-)", d.name):
        errors.append(f"{d.name}: invalid skill name")
    blocks.add(text.partition("## Workspace rules")[2])
    for md in d.rglob("*.md"):
        for link in re.findall(r"\]\(([^)#:]+)\)", md.read_text(encoding="utf-8")):
            target = (md.parent / link).resolve()
            if not target.exists() or not target.is_relative_to(d):
                errors.append(f"{md.relative_to(ROOT)}: bad link {link}")
if len(blocks) != 1 or "" in blocks:
    errors.append("workspace rules block differs between skills")
manifests = ["plugin.json", ".claude-plugin/plugin.json"]
if len({json.loads((ROOT / m).read_text())["version"] for m in manifests}) != 1:
    errors.append("manifest versions differ")
for item in json.loads((ROOT / "evals/triggers.json").read_text(encoding="utf-8")):
    if item["skill"] and ROOT / "skills" / item["skill"] not in skills:
        errors.append(f"eval names unknown skill {item['skill']}")
print("\n".join(errors) or f"ok: {len(skills)} skills")
sys.exit(bool(errors))
