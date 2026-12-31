"""Static checks for the plugin: skill frontmatter, manifests, shared block, links."""
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from set_version import header, programs, stamped

ROOT = Path(__file__).resolve().parent.parent
errors = []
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
    version = re.search(r'^  version: "(.+)"$', text, re.M)
    if not version or version.group(1) != json.loads((ROOT / "plugin.json").read_text())["version"]:
        errors.append(f"{d.name}: metadata.version differs from plugin.json")
    for extra in sorted(d.glob("*/*")):
        if "__pycache__" not in extra.parts and extra.relative_to(d).as_posix() not in text:
            errors.append(f"{d.name}: {extra.relative_to(d)} is not mentioned in SKILL.md")
    for md in d.rglob("*.md"):
        for link in re.findall(r"\]\(([^)#:]+)\)", md.read_text(encoding="utf-8")):
            target = (md.parent / link).resolve()
            if not target.exists() or not target.is_relative_to(d):
                errors.append(f"{md.relative_to(ROOT)}: bad link {link}")
blocks = {p.read_text(encoding="utf-8").partition("## Workspace rules")[2] for p in ROOT.glob("skills/*/SKILL.md")}
if len(blocks) != 1 or "" in blocks:
    errors.append("workspace rules differ between skills")
release = json.loads((ROOT / "plugin.json").read_text())["version"]
for script in programs():
    if f'\nVERSION = "{release}"\n' not in script.read_text(encoding="utf-8"):
        errors.append(f"{script.relative_to(ROOT)}: VERSION differs from plugin.json")
for path in stamped():
    if path.read_text(encoding="utf-8").split("\n")[0] != header(path, release):
        errors.append(f"{path.relative_to(ROOT)}: version header differs from plugin.json")
if f"## [{release}] - " not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
    errors.append(f"CHANGELOG.md has no entry for {release}")
used = "".join(p.read_text(encoding="utf-8") for p in [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("skills/*/scripts/*.py")])
for name in re.findall(r"<skill-dir>/\.\./\.\./(tools/qa/\w+\.py)", used):
    if not (ROOT / name).is_file():
        errors.append(f"skill points to missing {name}")
for tool in ROOT.glob("tools/qa/*.py"):
    if tool.name not in used and f"import {tool.stem}" not in used and f"from {tool.stem} " not in used:
        errors.append(f"tools/qa/{tool.name} is used by no skill")
manifests = ["plugin.json", ".claude-plugin/plugin.json"]
if len({json.loads((ROOT / m).read_text())["version"] for m in manifests}) != 1:
    errors.append("manifest versions differ")
for item in json.loads((ROOT / "evals/triggers.json").read_text(encoding="utf-8")):
    if item["skill"] and ROOT / "skills" / item["skill"] not in skills:
        errors.append(f"eval names unknown skill {item['skill']}")
print("\n".join(errors) or f"ok: {len(skills)} skills")
sys.exit(bool(errors))
