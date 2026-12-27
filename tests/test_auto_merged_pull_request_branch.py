import unittest
from pathlib import Path

import yaml


ACTION = (
    Path(__file__).resolve().parents[1]
    / ".github/actions/create-auto-merged-pull-request/action.yml"
)


class BranchTest(unittest.TestCase):
    def test_child_receives_default_or_explicit_branch(self):
        action = yaml.safe_load(ACTION.read_text())
        step = next(
            step for step in action["runs"]["steps"]
            if step.get("id") == "create-pull-request"
        )
        self.assertEqual(step["with"]["branch"], "${{ inputs.branch }}")
        branch_input = action["inputs"]["branch"]
        self.assertFalse(branch_input.get("required", False))

        for inputs, expected in (
            ({}, "create-pull-request/patch"),
            ({"branch": "automation/custom"}, "automation/custom"),
        ):
            with self.subTest(inputs=inputs):
                self.assertEqual(
                    inputs.get("branch", branch_input.get("default", "")), expected
                )
