import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml


ACTION = Path(__file__).resolve().parents[1] / ".github/actions/composer-install/action.yml"


class ComposerOptionsTest(unittest.TestCase):
    def assert_composer_options(self, options, expected):
        action = yaml.safe_load(ACTION.read_text())
        step = next(
            step for step in action["runs"]["steps"]
            if step.get("name") == "Install Composer dependencies"
        )

        with tempfile.TemporaryDirectory() as directory:
            composer = Path(directory) / "composer"
            composer.write_text("#!/usr/bin/env bash\nprintf '%s\\0' \"$@\"\n")
            composer.chmod(0o755)
            (Path(directory) / "example.txt").touch()
            output = subprocess.check_output(
                ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step["run"]],
                cwd=directory,
                env=os.environ | {
                    "PATH": f"{directory}{os.pathsep}{os.environ['PATH']}",
                    "PREFER": "locked",
                    "OPTIONS": options,
                },
                stderr=subprocess.PIPE,
                text=True,
            )

        self.assertEqual(output.removesuffix("\0").split("\0"), [
            "install", *expected, "--no-interaction", "--no-progress", "--ansi",
        ])

    def test_single_line_options(self):
        self.assert_composer_options(
            "--no-scripts\t--optimize-autoloader",
            ["--no-scripts", "--optimize-autoloader"],
        )

    def test_multiline_options_stay_literal(self):
        options = ["--no-scripts", r'--path="a\b"', "*.txt", "$PATH", "$(pwd)"]
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=newline):
                self.assert_composer_options(newline.join(["", *options, ""]), options)
