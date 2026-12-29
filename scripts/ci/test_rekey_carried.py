"""The CARRIED re-key tool keeps verifications made under main's identity found after a branch moves INPUTS."""
import importlib.util
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

CI = Path(__file__).resolve().parent
TOOL = CI / "rekey_carried.py"
HEAD = "a" * 40
CARRIED_BLOCK = re.compile(r"CARRIED = \{\n.*?\n\}\n", re.S)


def load(root: Path, name: str):
    """A fresh import of the checkout's own verification_identity.py (never a cached one)."""
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, root / "scripts/ci/verification_identity.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RekeyCarriedTests(unittest.TestCase):
    def git(self, root, *args):
        return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=root, check=True,
                              capture_output=True, text=True).stdout

    def rekey(self, root, *args):
        return subprocess.run([sys.executable, "-I", str(TOOL), str(root), *args], capture_output=True, text=True)

    def test_carried_rekey_keeps_inflight_verifications(self):
        with tempfile.TemporaryDirectory(prefix="rekey-carried-") as d:
            root = Path(d)
            self.git(root, "init", "-q", "-b", "main")
            self.git(root, "config", "user.name", "Local Test")
            self.git(root, "config", "user.email", "local-test@example.invalid")
            (root / "scripts/ci").mkdir(parents=True)
            shutil.copy(CI / "verification_identity.py", root / "scripts/ci/verification_identity.py")
            source = root / "evaluation/rust_v2/x.py"
            source.parent.mkdir(parents=True)
            source.write_text("x = 1\n")
            self.git(root, "add", "--", ".")
            self.git(root, "commit", "-qm", "main")
            f0 = load(root, "ident_main").identity(root, HEAD)["fingerprint"]
            # main's table: its own fingerprint keys the fingerprints whose published results it still accepts.
            path = root / "scripts/ci/verification_identity.py"
            table = f'CARRIED = {{\n    # main carries one earlier fingerprint.\n    "{f0}": (\n        "{"c" * 64}",\n    ),\n}}\n'
            path.write_text(CARRIED_BLOCK.sub(lambda _: table, path.read_text()))
            self.git(root, "commit", "-qam", "main carries")
            self.assertEqual(load(root, "ident_main2").identity(root, HEAD)["fingerprint"], f0, "the table is not an input")

            self.git(root, "checkout", "-q", "-b", "release")
            source.write_text("x = 2\n")
            test = root / "evaluation/rust_v2/pytests/test_y.py"
            test.parent.mkdir()
            test.write_text("y = 1\n")
            self.git(root, "add", "--", ".")
            self.git(root, "commit", "-qm", "release change")
            done = self.rekey(root, "--base", "main", "--commit")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(self.git(root, "status", "--porcelain"), "")
            self.assertEqual(self.git(root, "show", "--name-only", "--format=", "HEAD").split(),
                             ["scripts/ci/verification_identity.py"])

            module = load(root, "ident_release")
            f1 = module.identity(root, HEAD)["fingerprint"]
            self.assertNotEqual(f1, f0)
            self.assertEqual(module.CARRIED, {f1: ("c" * 64, f0)})
            # A result archived or published under main's old identity is still found.
            self.assertEqual([i["fingerprint"] for i in module.accepted(root, HEAD)], [f1, "c" * 64, f0])
            # A new or never-archived verification carries this tree's identity: the publisher re-verifies it cold.
            with tempfile.TemporaryDirectory(prefix="rekey-carried-out-") as out:
                self.assertEqual(module.write_identity(root, HEAD, Path(out))["fingerprint"], f1)
            self.assertEqual(self.rekey(root, "--check").returncode, 0)
            # A second run changes nothing.
            again = self.rekey(root, "--base", "main")
            self.assertEqual((again.returncode, self.git(root, "status", "--porcelain")), (0, ""), again.stderr)

            # An input commit after the re-key leaves the table stale: --check is the re-key-last guard.
            source.write_text("x = 3\n")
            self.git(root, "commit", "-qam", "later input change")
            self.assertEqual(self.rekey(root, "--check").returncode, 1)

            path.write_text(path.read_text() + "# local edit\n")
            dirty = self.rekey(root, "--base", "main")
            self.assertNotEqual(dirty.returncode, 0)
            self.assertIn("uncommitted", dirty.stderr)
            self.git(root, "checkout", "-q", "--", "scripts/ci/verification_identity.py")

            # If main advances with a newer carry and the branch merges main keeping its stale CARRIED block,
            # rekey reads the carried values from the merge base (main) rather than dropping main's newer carry.
            self.git(root, "checkout", "-q", "main")
            (root / "evaluation/rust_v2/m.py").write_text("m = 1\n")
            self.git(root, "add", "--", ".")
            self.git(root, "commit", "-qm", "main input move")
            fm = load(root, "ident_main_next").identity(root, HEAD)["fingerprint"]
            table_m = (f'CARRIED = {{\n    # main carries two earlier fingerprints.\n    "{fm}": (\n'
                       f'        "{"c" * 64}",\n        "{f0}",\n    ),\n}}\n')
            path.write_text(CARRIED_BLOCK.sub(lambda _: table_m, path.read_text()))
            self.git(root, "commit", "-qam", "main rekeyed")

            self.git(root, "checkout", "-q", "release")
            self.git(root, "merge", "-q", "-s", "ours", "main", "-m", "merge main keeping stale branch table")
            after_merge = self.rekey(root, "--base", "main", "--commit")
            self.assertEqual(after_merge.returncode, 0, after_merge.stderr)
            mod_merged = load(root, "ident_release_merged")
            f_rel2 = mod_merged.identity(root, HEAD)["fingerprint"]
            self.assertEqual(mod_merged.CARRIED, {f_rel2: ("c" * 64, f0, fm)})


if __name__ == "__main__":
    unittest.main()
