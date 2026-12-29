"""Re-key CARRIED (scripts/ci/verification_identity.py) in a checkout to the fingerprint of its own INPUTS tree.

    python3 -I rekey_carried.py ROOT [--base REF] [--note TEXT] [--commit] [--check]

The key becomes `git ls-tree -r HEAD -- INPUTS` of ROOT's branch itself. The values are the table's existing carried
values plus the fingerprint of REF's tree at the merge base (default origin/main), appended last unless already there. A
key the branch carried before (its own earlier fingerprint) is dropped, not carried. With --note, the comment above the
entry gains "..., and main's fingerprint at <base7> (<fp8>, this change's merge base): <note>." when that fingerprint is
newly carried. Re-key last: after every INPUTS commit, tests included, and after every rebase onto main.

--check writes nothing and exits 1 when the checkout's own fingerprint is not a key of CARRIED. --commit commits
verification_identity.py alone. The tool refuses when that file has uncommitted changes. This file is not an INPUTS or
VERIFY_PATH path, so writing the table does not move the fingerprint it names.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
from pathlib import Path
import re
import shutil
import subprocess
import sys
import textwrap

FILE = "scripts/ci/verification_identity.py"
ENTRY = re.compile(r'\n    "([0-9a-f]{64})": \(\n((?:        "[0-9a-f]{64}",\n)+)    \),')


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root, text=True)


def load(root: Path):
    """A fresh import of the checkout's own module, leaving no bytecode behind."""
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("verification_identity_under_rekey", root / FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fingerprint(root: Path, inputs: list[str], ref: str) -> str:
    tree = git(root, "ls-tree", "-r", ref, "--", *inputs).encode()
    if not tree:
        sys.exit(f"rekey_carried: no INPUTS at {ref}")
    return hashlib.sha256(tree).hexdigest()


def clear_pycache(root: Path) -> None:
    for cache in (root / "scripts/ci").rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def check(root: Path) -> int:
    module = load(root)
    own = fingerprint(root, module.INPUTS, "HEAD")
    if own in module.CARRIED:
        print(f"rekey_carried: CARRIED is keyed by this tree's fingerprint {own[:8]}")
        return 0
    print(f"rekey_carried: CARRIED is not keyed by this tree's fingerprint {own[:8]}; re-key last", file=sys.stderr)
    return 1


def rekey(root: Path, base_ref: str, note: str) -> bool:
    """Rewrite the table from the merge base's CARRIED; returns whether the file changed."""
    module = load(root)
    merge_base = git(root, "merge-base", "HEAD", base_ref).strip()
    own = fingerprint(root, module.INPUTS, "HEAD")
    base = fingerprint(root, module.INPUTS, merge_base)
    if len(module.CARRIED) != 1:
        sys.exit(f"rekey_carried: CARRIED has {len(module.CARRIED)} keys; this tool re-keys a one-entry table")
    (old_key, cur_values), = module.CARRIED.items()
    base_text = git(root, "show", f"{merge_base}:{FILE}")
    b_start = base_text.index("CARRIED = {\n")
    b_end = base_text.index("\n}\n", b_start) + 3
    base_block = base_text[b_start:b_end]
    base_found = ENTRY.search(base_block)
    if not base_found:
        sys.exit(f"rekey_carried: CARRIED at merge base {merge_base[:7]} is not in the expected one-entry form")
    values = re.findall(r'"([0-9a-f]{64})"', base_found.group(2))
    added = base != own and base not in values
    if added:
        values.append(base)
    if old_key == own and list(cur_values) == values:
        print(f"rekey_carried: CARRIED already keyed by {own[:8]} and carries {base[:8]}; nothing to do")
        return False
    path = root / FILE
    text = path.read_text(encoding="utf-8")
    start = text.index("CARRIED = {\n")
    end = text.index("\n}\n", start) + 3
    block = text[start:end]
    found = ENTRY.search(block)
    if not found or found[1] != old_key:
        sys.exit("rekey_carried: CARRIED is not in the expected one-entry form")
    entry = f'\n    "{own}": (\n' + "".join(f'        "{x}",\n' for x in values) + "    ),"
    comment = base_block[len("CARRIED = {\n"):base_found.start() + 1]
    if added and note:
        lines = comment.rstrip("\n").split("\n")
        if not lines[-1].rstrip().endswith("."):
            sys.exit("rekey_carried: the CARRIED comment does not end with a sentence")
        tail = (lines[-1].strip()[2:].rstrip()[:-1]
                + f", and main's fingerprint at {merge_base[:7]} ({base[:8]}, this change's merge base): "
                + f"{note.strip().rstrip('.')}.")
        lines[-1:] = ["    # " + line for line in textwrap.wrap(tail, width=114, break_on_hyphens=False,
                                                                break_long_words=False)]
        comment = "\n".join(lines) + "\n"
    path.write_text(text[:start] + "CARRIED = {\n" + comment.rstrip("\n") + entry + "\n}\n" + text[end:],
                    encoding="utf-8")
    clear_pycache(root)
    if fingerprint(root, module.INPUTS, "HEAD") != own:
        sys.exit("rekey_carried: the fingerprint moved")
    if own not in load(root).CARRIED:
        sys.exit("rekey_carried: the re-keyed table does not carry this tree's fingerprint")
    print(f"rekey_carried: CARRIED re-keyed {old_key[:8]} -> {own[:8]}"
          + (f", carrying main's {base[:8]} ({merge_base[:7]})" if added else ""))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--base", default="origin/main", help="the ref whose merge base supplies main's fingerprint")
    parser.add_argument("--note", default="", help="what the change does, for the CARRIED comment")
    parser.add_argument("--commit", action="store_true", help="commit verification_identity.py alone")
    parser.add_argument("--check", action="store_true", help="exit 1 unless CARRIED is keyed by this tree's fingerprint")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.check:
        return check(root)
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", FILE], cwd=root).returncode != 0:
        print(f"rekey_carried: {FILE} has uncommitted changes", file=sys.stderr)
        return 1
    changed = rekey(root, args.base, args.note)
    if args.commit and changed:
        key = next(iter(load(root).CARRIED))[:8]
        git(root, "commit", "-q", "-m", f"Re-key CARRIED to the branch's final INPUTS fingerprint ({key})",
            "-m", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", "--", FILE)
        print(git(root, "log", "--oneline", "-1").strip())
    clear_pycache(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
