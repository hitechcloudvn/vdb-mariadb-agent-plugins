"""Copies the skills from hitechcloudvn/vdb-mariadb-agent-kit (pinned in skills-source.json)
into every plugin, and verifies that the copies are byte-identical.

  python scripts/sync_skills.py            # fetch the pinned commit and copy
  python scripts/sync_skills.py --check    # fetch and fail if any copy differs
  python scripts/sync_skills.py --source DIR [--check]   # use a local checkout instead

The skills are maintained in the agent kit; edit them there, bump the pin, then sync.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ".skills-manifest.json"


def load_source() -> dict[str, object]:
    return json.loads((ROOT / "skills-source.json").read_text(encoding="utf-8"))


def fetch(repository: str, commit: str, dest: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "fetch", "-q", "--depth", "1", repository, commit], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "-q", "FETCH_HEAD"], check=True)
    head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
    if head.stdout.strip() != commit:
        raise SystemExit(f"fetched {head.stdout.strip()}, expected {commit}")
    return dest


def files_of(skill_dir: Path) -> dict[str, str]:
    """relative path -> sha256 of every file of one skill."""
    return {
        p.relative_to(skill_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(skill_dir.rglob("*"))
        if p.is_file()
    }


def manifest(source: dict[str, object], upstream: Path) -> dict[str, object]:
    return {
        "repository": source["repository"],
        "commit": source["commit"],
        "skills": {name: files_of(upstream / name) for name in source["skills"]},  # type: ignore[attr-defined]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify instead of copying")
    parser.add_argument("--source", type=Path, help="local checkout of the agent kit at the pinned commit")
    args = parser.parse_args()
    source = load_source()
    with tempfile.TemporaryDirectory() as tmp:
        checkout = args.source or fetch(str(source["repository"]), str(source["commit"]), Path(tmp) / "kit")
        upstream = checkout / str(source["path"])
        names = list(source["skills"])  # type: ignore[call-overload]
        available = sorted(p.name for p in upstream.iterdir() if (p / "SKILL.md").is_file())
        if sorted(names) != available:
            print(f"skills-source.json lists {sorted(names)}, upstream has {available}", file=sys.stderr)
            return 1
        expected = manifest(source, upstream)
        problems: list[str] = []
        for target in source["targets"]:  # type: ignore[attr-defined]
            target_dir = ROOT / target
            if args.check:
                present = sorted(p.name for p in target_dir.iterdir() if p.is_dir()) if target_dir.is_dir() else []
                if present != sorted(names):
                    problems.append(f"{target}: skills {present}, expected {sorted(names)}")
                for name in names:
                    got = files_of(target_dir / name) if (target_dir / name).is_dir() else {}
                    if got != expected["skills"][name]:  # type: ignore[index]
                        problems.append(f"{target}/{name}: differs from {source['repository']}@{source['commit']}")
                recorded = target_dir / MANIFEST
                if not recorded.is_file() or json.loads(recorded.read_text(encoding="utf-8")) != expected:
                    problems.append(f"{target}/{MANIFEST}: missing or stale")
                continue
            if target_dir.exists():
                shutil.rmtree(target_dir)
            target_dir.mkdir(parents=True)
            for name in names:
                shutil.copytree(upstream / name, target_dir / name)
            (target_dir / MANIFEST).write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
            print(f"synced {len(names)} skills into {target}")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print("run: python scripts/sync_skills.py", file=sys.stderr)
        return 1
    if args.check:
        print(f"skills identical to {source['repository']}@{source['commit']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
