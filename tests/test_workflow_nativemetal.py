"""Regression: Build step must not re-init the unreachable NativeMetal pin.

Upstream ./unixnu build calls feeds.update_submodules()
(git submodule update --init --recursive, no pathspec) for both the
kernel and package steps. The workflow substitutes a shallow clone of
NativeMetal HEAD for the unreachable pinned commit, so it must also mark
that submodule update=none / active=false, or the Build step fails
trying to fetch the bad pin again (run 53076357413).
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "dash-xnu.yml"


class WorkflowNativeMetalTest(unittest.TestCase):
    def test_substitute_clone_is_skipped_by_recursive_updates(self):
        text = WORKFLOW.read_text()
        clone = "git clone --depth 1 https://github.com/UniXNU/NativeMetal.git drivers/NativeMetal"
        update_none = "git config submodule.drivers/NativeMetal.update none"
        inactive = "git config submodule.drivers/NativeMetal.active false"
        prove = "git submodule update --init --recursive"
        for needle in (clone, update_none, inactive, prove):
            self.assertIn(needle, text)
        # Config must be set after the substitute clone and before any
        # build step that internally recurses into submodules.
        self.assertLess(text.index(clone), text.index(update_none))
        self.assertLess(text.index(inactive), text.index(prove))
        self.assertLess(text.index(prove), text.index("Build and validate source-only XNU"))
        self.assertLess(text.index(prove), text.index("Build UniXNU package"))
        # Checkout itself must stay non-recursive.
        self.assertIn("submodules: false", text)


if __name__ == "__main__":
    unittest.main()
