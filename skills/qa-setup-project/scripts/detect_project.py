#!/usr/bin/env python3
"""Detect language, test tools, API definitions, database and env variable names. Prints JSON."""
import argparse
import json
import re
import sys
from pathlib import Path

VERSION = "2.1.0"
SKIP = {".git", "node_modules", "venv", ".venv", "dist", "build", "target", "__pycache__", "qa"}
MANIFESTS = {"package.json": "javascript", "requirements.txt": "python", "pyproject.toml": "python",
             "pom.xml": "java", "build.gradle": "java", "build.gradle.kts": "kotlin", "go.mod": "go",
             "composer.json": "php", "Gemfile": "ruby", "Cargo.toml": "rust", "pubspec.yaml": "dart"}
TOOLS = {"@playwright/test": "playwright", "playwright": "playwright", "cypress": "cypress",
         "selenium": "selenium", "webdriverio": "webdriverio", "appium": "appium", "jest": "jest",
         "vitest": "vitest", "pytest": "pytest", "junit": "junit", "testng": "testng",
         "rest-assured": "rest-assured", "karate": "karate"}
DATABASES = {"postgres": "postgres", "psycopg": "postgres", '"pg"': "postgres", "mysql": "mysql",
             "mariadb": "mysql", "sqlite": "sqlite", "mongo": "mongodb", "sqlserver": "sqlserver",
             "mssql": "sqlserver", "ojdbc": "oracle", "oracledb": "oracle"}


def files(root):
    for path in sorted(root.iterdir()):
        if path.is_symlink() or path.name in SKIP:
            continue
        if path.is_dir():
            yield from files(path)
        else:
            yield path


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")[:200_000]


def detect(root):
    found = {"languages": set(), "test_tools": set(), "databases": set(), "env_names": set(),
             "api_definitions": [], "test_files": [], "manifests": [], "npm_scripts": {}}
    for path in files(root):
        rel = path.relative_to(root).as_posix()
        name = path.name
        if name in MANIFESTS:
            text = read(path)
            found["manifests"].append(rel)
            found["languages"].add(MANIFESTS[name])
            found["test_tools"] |= {tool for key, tool in TOOLS.items()
                                    if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(key), text)}
            found["databases"] |= {db for key, db in DATABASES.items() if key in text.lower()}
            if name == "package.json":
                try:
                    scripts = json.loads(text).get("scripts", {})
                    found["npm_scripts"].update({k: v for k, v in scripts.items() if "test" in k})
                except ValueError:
                    pass
        if re.match(r"(openapi|swagger)[\w.-]*\.(json|ya?ml)$", name, re.I):
            found["api_definitions"].append(rel)
        if re.search(r"(^test_.*\.py$|_test\.(py|go)$|\.(spec|test|cy)\.[jt]sx?$|Tests?\.(java|kt|cs)$)", name):
            found["test_files"].append(rel)
        # Names only: values are never printed.
        if name in (".env.example", ".env.sample", ".env.template"):
            found["env_names"] |= set(re.findall(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]*)=", read(path), re.M))
        if name.startswith(("docker-compose", "compose.")):
            found["databases"] |= {db for key, db in DATABASES.items() if key in read(path).lower()}
    found["test_file_count"] = len(found["test_files"])
    found["test_files"] = found["test_files"][:20]
    return {k: sorted(v) if isinstance(v, set) else v for k, v in found.items()}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("root", nargs="?", default=".")
    print(json.dumps(detect(Path(ap.parse_args().root).resolve()), indent=2))


if __name__ == "__main__":
    main()
