#!/usr/bin/env python3
"""Read-only preservation and first-party notice checks."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = b"<!-- Original upstream README begins (preserved verbatim). -->\n\n"

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def expect(condition, message):
    if not condition:
        raise SystemExit(message)

def tree_at(commit):
    entries = {}
    for record in git("ls-tree", "-rz", commit).split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, typ, oid = meta.decode().split()
            expect(typ == "blob", "Non-blob in frozen tree")
            entries[path.decode()] = {"mode": mode, "oid": oid}
    return entries

def claude_identity(identity):
    return bool(re.search(r"\bclaude\b|@anthropic\.com\b|\banthropic\b.*\bbot\b", identity, re.I))

def check():
    manifest = json.loads((ROOT / "preservation/manifest.json").read_text("utf-8"))
    main = manifest["snapshots"]["main"]
    expect(manifest["sources"]["fork"] == "https://github.com/geri4/robotic", "Changed upstream attribution")
    for name, snapshot in manifest["snapshots"].items():
        expect(tree_at(snapshot["commit"]) == snapshot["tree"], f"Historical {name} source tree mismatch")
    expect(subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", main["commit"], "HEAD"]).returncode == 0, "Main no longer descends from frozen upstream")
    for path, attrs in main["tree"].items():
        if path in (".github/workflows/update.yml", "README.md"):
            continue
        expect(blob((ROOT / path).read_bytes()) == attrs["oid"], f"Frozen file changed: {path}")
    readme = (ROOT / "README.md").read_bytes()
    expect(readme.count(MARKER) == 1, "Original README boundary missing")
    expect(blob(readme.split(MARKER, 1)[1]) == main["tree"]["README.md"]["oid"], "Original README changed")
    license_data = (ROOT / "preservation/LICENSE").read_bytes()
    expect(sha256(license_data) == manifest["license_sha256"], "First-party license changed")
    notice = json.loads(license_data.decode().split("MACHINE-READABLE NOTICE  |  Summary only. The legal terms control.\n", 1)[1])
    expect(notice["license_ref"] == "LicenseRef-SheungYuPau-MITNC-1.0-R1", "Incorrect license identifier")
    expect(notice["authoritative_text"] == "preservation/LICENSE", "Incorrect notice path")
    expect("FIRST_PARTY_SCOPE.md" in notice["scope"] and "upstream" in notice["scope"], "Incorrect scope")
    expect(notice["technical_block"] is False and notice["automatic_upgrade"] is False, "Invalid notice claims")
    expect(not (ROOT / "LICENSE").exists(), "Root LICENSE would misrepresent scope")
    for file in manifest["first_party_paths"]:
        expect((ROOT / file).is_file(), f"Missing first-party path: {file}")
    workflow = (ROOT / ".github/workflows/update.yml").read_text("utf-8")
    expect("contents: read" in workflow and "persist-credentials: false" in workflow
           and "contents: write" not in workflow and "schedule:" not in workflow,
           "Workflow permissions/schedule regression")
    expect("python3 data/update.py --check" in workflow and "git push" not in workflow, "Workflow writes or refreshes")
    # Negative and positive examples for the metadata-only authorship matcher.
    expect(claude_identity("Claude <noreply@anthropic.com>"), "Claude metadata detector failed")
    expect(not claude_identity("Human Reviewer <reviewer@example.org>"), "Metadata detector overmatched ordinary author")
    for sha in git("rev-list", f"{main['commit']}..HEAD").decode().splitlines():
        meta = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", sha).decode().split("\0", 4)
        identities = meta[:4] + re.findall(r"(?im)^Co-authored-by:\s*(.+)$", meta[4])
        expect(not any(claude_identity(i) for i in identities), f"Claude/Anthropic automated or co-author attribution: {sha}")
    print("Preserved both source trees; original files, README, scoped R1 and read-only workflow verified.")

if __name__ == "__main__":
    check()
