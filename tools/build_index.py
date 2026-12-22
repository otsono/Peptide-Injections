#!/usr/bin/env python3
"""Check every injection in injections/ and write index.json, the list Peptide reads.

    tools/build_index.py           write index.json
    tools/build_index.py --check   only check; exit 1 if anything is wrong or the index is stale

An injection is a folder named after its id, holding an injection.jsonc and the scripts it
names. The index repeats what each manifest says and gives a checksum for every file, so
Peptide can refuse a download that is not the file reviewed here. It also lists the injections
in built-in/, the ones that come with Peptide, for the page to show.

Each row also lists the injection's older versions, read from main's history, each with the files
of the last commit that held it. Peptide installs the newest version it can run, so a Peptide too
old for the latest still gets the last one made for it. The history has to be all there: a
shallow clone writes an index with no older versions.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# where an older version's files are read from: this repository at the commit that held them
RAW = "https://raw.githubusercontent.com/otsono/Peptide-Injections"
FOLDER = os.path.join(ROOT, "injections")
INDEX = os.path.join(ROOT, "index.json")
ENGINES = {"fraymakers", "ssf2"}
# the kinds of file an injection is made of: its manifest, its scripts, its pictures, its
# sounds, notes
SOUNDS = {".wav", ".ogg", ".mp3"}
KINDS = {".jsonc", ".hsx", ".png", ".md"} | SOUNDS
ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
# what a pull request is told when it reaches into a game's own classes
NOT_HERE = ("not accepted in this repository. open an issue on Peptide "
            "(https://github.com/otsono/Peptide/issues) saying what you need, and it can be "
            "given a name of Peptide's own (an event or a helper) that your script uses instead")
VERSION = re.compile(r"^\d+(\.\d+){1,2}$")
# the injections Peptide ships with. this folder is where they are kept: Peptide takes a copy of
# it for each release (tools/sync-built-in.sh there). they are Peptide's own, so they may name
# native parts, they are shown on the page but never installed from here, and their ids are
# kept for them
BUILT_IN = os.path.join(ROOT, "built-in")
RESERVED = {name for name in os.listdir(BUILT_IN) if os.path.isdir(os.path.join(BUILT_IN, name))}


def read_jsonc(path):
    """A json file whose comment lines start with //."""
    with open(path, encoding="utf8") as f:
        lines = [line for line in f if not line.lstrip().startswith("//")]
    return json.loads("".join(lines))


def problems_with(folder_name, manifest, files):
    found = []
    if manifest.get("id") != folder_name:
        found.append(f"id is {manifest.get('id')!r} but the folder is {folder_name!r}")
    if not ID.match(folder_name):
        found.append("the id may only hold letters, digits, - and _")
    if folder_name in RESERVED:
        found.append("that id belongs to an injection built into Peptide")
    for field in ("name", "version", "author", "category", "description"):
        if not str(manifest.get(field, "")).strip():
            found.append(f"{field} is missing")
    engines = manifest.get("engines") or []
    if not engines or not set(engines) <= ENGINES:
        found.append(f"engines must name some of {sorted(ENGINES)}")
    online = manifest.get("online_safe")
    if online not in (True, False, "fallback"):
        found.append('online_safe must be true, false or "fallback"')
    if online is False and manifest.get("changes_match") is not True:
        # Peptide before online_safe only reads changes_match: without it, an older Peptide
        # would leave matchmaking on
        found.append('online_safe false also needs "changes_match": true, for older Peptide')
    needs = manifest.get("needs_peptide", "")
    if needs and not VERSION.match(str(needs)):
        found.append(f"needs_peptide is {needs!r}: it is a Peptide version, like 0.10.0")
    for script in manifest.get("scripts") or []:
        if script not in files:
            found.append(f"script {script} is not in the folder")
    for image in manifest.get("images") or []:
        if image not in files:
            found.append(f"image {image} is not in the folder")
        if not image.lower().endswith(".png"):
            found.append(f"image {image} is not a PNG")
    for sound in manifest.get("sounds") or []:
        if sound not in files:
            found.append(f"sound {sound} is not in the folder")
        if os.path.splitext(sound)[1].lower() not in SOUNDS:
            found.append(f"sound {sound} is not one of {', '.join(sorted(SOUNDS))}")
    side_script = (manifest.get("peptide") or {}).get("script")
    if side_script and side_script not in files:
        found.append(f"peptide script {side_script} is not in the folder")
    if manifest.get("hooks"):
        found.append("hook rows name a game's own functions: " + NOT_HERE)
    if manifest.get("native"):
        found.append("native parts are for the injections that come with Peptide")
    for name in files:
        if "/" in name or name.startswith("."):
            found.append(f"{name}: files sit directly in the injection's folder")
        if os.path.splitext(name)[1].lower() not in KINDS:
            found.append(f"{name}: an injection holds {', '.join(sorted(KINDS))} files only, never a game's own files")
    return found


def built_in():
    """The injections that come with Peptide, as their manifests say, and what is wrong with them."""
    rows, problems = [], []
    for folder_name in sorted(RESERVED):
        folder = os.path.join(BUILT_IN, folder_name)
        try:
            manifest = read_jsonc(os.path.join(folder, "injection.jsonc"))
        except (OSError, ValueError) as error:
            problems.append(f"built-in/{folder_name}: injection.jsonc does not read ({error})")
            continue
        if manifest.get("id") != folder_name:
            problems.append(f"built-in/{folder_name}: the folder is named after the id")
        for field in ("name", "version", "author", "category", "description"):
            if not str(manifest.get(field, "")).strip():
                problems.append(f"built-in/{folder_name}: {field} is missing")
        if not VERSION.match(str(manifest.get("version", ""))):
            problems.append(f"built-in/{folder_name}: version is three numbers, like 1.0.0")
        if not manifest.get("native") and not manifest.get("scripts"):
            problems.append(f"built-in/{folder_name}: it names no native part and no script")
        rows.append({
            "id": folder_name,
            "name": manifest.get("name", ""),
            "version": manifest.get("version", ""),
            "author": manifest.get("author", ""),
            "category": manifest.get("category", ""),
            "description": manifest.get("description", ""),
            "engines": manifest.get("engines", []),
            "online_safe": manifest.get("online_safe", False),
            "changes_match": manifest.get("online_safe", False) is False,
        })
    return rows, problems


def problems_in_script(folder, name):
    """A script here uses Peptide's names only: it does not override or import a game's classes."""
    with open(os.path.join(folder, name), encoding="utf8") as f:
        code = strip_comments(f.read())
    found = []
    if re.search(r"^\s*import\s+[\w.]+\s*;", code, re.M):
        found.append(f"{name}: import names a game's own class: " + NOT_HERE)
    if re.search(r"\bclass\s+\w+\s+extends\b", code) or re.search(r"\boverride\s+function\b", code):
        found.append(f"{name}: an override replaces a game's own function: " + NOT_HERE)
    return found


def strip_comments(code):
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    return re.sub(r"//[^\n]*", "", code)


def what_it_adds(manifest):
    """What an injection brings, in a few words each, for a list of injections to show."""
    peptide = manifest.get("peptide") or {}
    adds = []
    for command in peptide.get("commands") or []:
        adds.append(f"command: {command.get('name', '')}")
    if peptide.get("panels"):
        adds.append("panel in Peptide")
    if peptide.get("script"):
        adds.append("code in Peptide")
    if manifest.get("images"):
        adds.append("pictures")
    if manifest.get("sounds"):
        adds.append("sounds")
    return adds


def sha256_of(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def listing(manifest):
    """What the index says of one version of an injection, from its manifest."""
    return {
        "version": manifest.get("version", ""),
        "description": manifest.get("description", ""),
        "engines": manifest.get("engines", []),
        "online_safe": manifest.get("online_safe", False),
        "changes_match": manifest.get("online_safe", False) is False,
        "needs_peptide": manifest.get("needs_peptide", ""),
        "adds": what_it_adds(manifest),
    }


def numbers(version):
    return [int(part) if part.isdigit() else 0 for part in str(version).split(".")]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def older_versions(folder_name, version):
    """The versions of an injection before this one, newest first, each as the last commit on
    main that held it left it."""
    path = f"injections/{folder_name}"
    try:
        commits = git("log", "--first-parent", "--format=%H", "HEAD", "--", path).decode().split()
    except (OSError, subprocess.CalledProcessError):
        return []
    rows, seen = [], {version}
    for commit in commits:
        try:
            text = git("show", f"{commit}:{path}/injection.jsonc").decode("utf8")
            manifest = json.loads("".join(line for line in text.splitlines(True) if not line.lstrip().startswith("//")))
        except (subprocess.CalledProcessError, UnicodeDecodeError, ValueError):
            continue
        old = manifest.get("version", "")
        if old in seen or not VERSION.match(str(old)) or numbers(old) >= numbers(version):
            continue
        seen.add(old)
        names = git("ls-tree", "--name-only", f"{commit}:{path}").decode().split("\n")
        files = [{"path": n, "sha256": hashlib.sha256(git("show", f"{commit}:{path}/{n}")).hexdigest()} for n in sorted(names) if n]
        rows.append({**listing(manifest), "files": files, "base": f"{RAW}/{commit}/injections"})
    return rows


def build():
    rows, problems = [], []
    for folder_name in sorted(os.listdir(FOLDER)):
        folder = os.path.join(FOLDER, folder_name)
        if not os.path.isdir(folder):
            continue
        files = sorted(n for n in os.listdir(folder) if os.path.isfile(os.path.join(folder, n)))
        try:
            manifest = read_jsonc(os.path.join(folder, "injection.jsonc"))
        except (OSError, ValueError) as error:
            problems.append(f"{folder_name}: injection.jsonc does not read ({error})")
            continue
        for problem in problems_with(folder_name, manifest, files):
            problems.append(f"{folder_name}: {problem}")
        for name in files:
            if name.endswith(".hsx"):
                for problem in problems_in_script(folder, name):
                    problems.append(f"{folder_name}: {problem}")
        rows.append({
            "id": folder_name,
            "name": manifest.get("name", ""),
            "author": manifest.get("author", ""),
            "category": manifest.get("category", ""),
            **listing(manifest),
            "files": [{"path": n, "sha256": sha256_of(os.path.join(folder, n))} for n in files],
            "older": older_versions(folder_name, manifest.get("version", "")),
        })
    own, own_problems = built_in()
    return {"base": "injections", "injections": rows, "built_in": own}, problems + own_problems


def main():
    index, problems = build()
    for problem in problems:
        print(problem)
    text = json.dumps(index, indent=1) + "\n"
    if "--check" in sys.argv:
        current = open(INDEX, encoding="utf8").read() if os.path.exists(INDEX) else ""
        if current != text:
            print("index.json is out of date: run tools/build_index.py")
            return 1
        return 1 if problems else 0
    if problems:
        return 1
    with open(INDEX, "w", encoding="utf8") as f:
        f.write(text)
    print(f"index.json: {len(index['injections'])} injection(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
