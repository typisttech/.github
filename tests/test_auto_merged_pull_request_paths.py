import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml


ACTION = (
    Path(__file__).resolve().parents[1]
    / ".github/actions/create-auto-merged-pull-request/action.yml"
)


class AddPathsTest(unittest.TestCase):
    def test_only_selected_file_is_staged(self):
        action = yaml.safe_load(ACTION.read_text())
        step = next(
            step for step in action["runs"]["steps"]
            if step.get("id") == "create-pull-request"
        )
        selected = "selected.txt"
        inputs = {"add-paths": selected}
        expression = step["with"].get("add-paths", "")
        reference = re.fullmatch(r"\s*\$\{\{\s*inputs\.([\w-]+)\s*\}\}\s*", expression)
        pathspec = inputs.get(reference[1], "") if reference else expression

        with tempfile.TemporaryDirectory() as directory:
            def git(*args):
                return subprocess.check_output(
                    ["git", *args], cwd=directory, text=True
                )

            git("init", "--quiet")
            for filename in (selected, "other.txt"):
                (Path(directory) / filename).write_text("generated change\n")

            # Match the pinned child's git add for a single path or no paths.
            if pathspec:
                git("add", "--", pathspec)
            else:
                git("add", "-A")
            self.assertEqual(
                git("diff", "--cached", "--name-only").splitlines(), [selected]
            )
