"""Offline checks for the disposable server harness."""
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tools.bds.run import companion, report_errors


class DiagnosticsTests(unittest.TestCase):
    def test_log_sources_and_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            console = root / "probe.log"
            console.write_text("[time ERROR] [Scripting] sample\n[time WARN] No errors\n")
            content = root / "logs"
            content.mkdir()
            (content / "content.txt").write_text("[Scripting][error]-sample\n[Script][warning]-other")
            with redirect_stdout(StringIO()):
                report_errors(console, content)
            report = (root / "errors.txt").read_text()
            self.assertIn("probe.log: 1 error lines", report)
            self.assertIn("content.txt: 1 error lines", report)
            self.assertNotIn("warning", report)

    def test_only_public_builds_can_be_invoked(self):
        for name in ("help", "missing", "house extra"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                functions = root / "behavior_packs/squiggle/functions"
                functions.mkdir(parents=True)
                (functions / "help.mcfunction").touch()
                (functions / "house.mcfunction").touch()
                with patch.dict("os.environ", BDS_STRUCTURE=name), self.assertRaises(ValueError):
                    companion(root, "diagnostics")
