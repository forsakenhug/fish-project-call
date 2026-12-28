from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("fish_project_call.py")
FISH = os.environ.get("FISH_TEST_BIN", "fish")


class FishProjectCallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.a = self.base / "project a"
        self.b = self.base / "project b"
        self.a.mkdir()
        self.b.mkdir()
        self.env = {**os.environ, "HOME": str(self.base),
                    "XDG_CONFIG_HOME": str(self.base / "config"),
                    "XDG_DATA_HOME": str(self.base / "data")}
        for path, marker in ((self.a, "A"), (self.b, "B")):
            (path / "dot_scope_probe.fish").write_text(
                f"function dot_scope_probe; echo {marker}; printf '<%s>\\n' $argv; end\n"
            )

    def cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), "--fish", FISH, *args],
                              capture_output=True, text=True, env=self.env, timeout=10)

    def test_reports_local_path_differing_from_execution(self):
        script = 'set -g fish_function_path "$argv[1]"; begin; set -l fish_function_path "$argv[2]"; echo "$fish_function_path"; dot_scope_probe; end'
        observed = subprocess.run([FISH, "--no-config", "-c", script, "--", str(self.a), str(self.b)],
                                  capture_output=True, text=True, env=self.env, timeout=10, check=True)
        self.assertEqual(observed.stdout.splitlines()[:2], [str(self.b), "A"])

    def test_uses_explicit_path_and_preserves_arguments(self):
        result = self.cli("--path", str(self.b), "dot_scope_probe", "--option", "two words")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["B", "<--option>", "<two words>"])

    def test_keeps_directory_priority(self):
        result = self.cli("--path", str(self.a), "--path", str(self.b), "dot_scope_probe")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "A")

    def test_does_not_fall_back_to_external_commands(self):
        result = self.cli("--path", str(self.b), "printf", "not-run")
        self.assertEqual(result.returncode, 127, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_propagates_function_failure(self):
        (self.b / "dot_scope_fail.fish").write_text("function dot_scope_fail; return 17; end\n")
        self.assertEqual(self.cli("--path", str(self.b), "dot_scope_fail").returncode, 17)


if __name__ == "__main__":
    unittest.main()

