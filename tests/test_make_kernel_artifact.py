import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "make_kernel_artifact", ROOT / "scripts/make-kernel-artifact.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class GitCleanTests(unittest.TestCase):
    def git(self, path, *args):
        return subprocess.check_output(
            ["git", "-C", str(path), *args], stderr=subprocess.STDOUT)

    def commit(self, path):
        self.git(path, "add", "-A")
        self.git(path, "-c", "user.name=Test",
                 "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "inputs", "--allow-empty")

    def repo(self, path, files):
        path.mkdir(parents=True)
        self.git(path, "init", "-q")
        for name, value in files.items():
            target = path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(value)
        self.commit(path)
        return path

    def test_substituted_nativemetal_gitlink_is_excluded(self):
        # CI replaces the unreachable NativeMetal pin with a shallow clone
        # of upstream HEAD: parent status shows " M drivers/NativeMetal",
        # yet dash does not build it, so the artifact clean check passes.
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            unixnu = self.repo(base / "UniXNU", {"feeds.toml": "# pinned"})
            driver = self.repo(base / "NativeMetal", {"source.c": "driver"})
            target = unixnu / "drivers" / "NativeMetal"
            target.parent.mkdir(exist_ok=True)
            driver.rename(target)
            oid = self.git(target, "rev-parse", "HEAD").decode().strip()
            self.git(unixnu, "update-index", "--add", "--cacheinfo",
                     f"160000,{oid},drivers/NativeMetal")
            self.commit(unixnu)
            (target / "source.c").write_text("changed")
            self.commit(target)  # HEAD now differs from gitlink
            status = self.git(unixnu, "status", "--porcelain").decode()
            self.assertIn("drivers/NativeMetal", status)
            module.git_clean(unixnu, module.UNIXNU_CLEAN_EXCLUDED)
            # Without the exclusion, and for any other dirty input, reject.
            with self.assertRaises(SystemExit):
                module.git_clean(unixnu)
            (unixnu / "local.toml").write_text("local overrides")
            with self.assertRaises(SystemExit):
                module.git_clean(unixnu, module.UNIXNU_CLEAN_EXCLUDED)


if __name__ == "__main__":
    unittest.main()
