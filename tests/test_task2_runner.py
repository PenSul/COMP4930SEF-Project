"""Check Task 2 execution and preservation of the other notebook sections."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import nbformat

from scripts.run_task2 import run_task2


class Task2RunnerTests(unittest.TestCase):
    """Use a miniature report so these checks never fit a model."""

    def setUp(self) -> None:
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.report = self.root / "project_report.ipynb"
        other = nbformat.v4.new_code_cell(
            "raise AssertionError('Another task was executed')",
            id="other-task",
            execution_count=19,
            outputs=[nbformat.v4.new_output("stream", name="stdout", text="saved\n")],
        )
        self.code = (
            "import os, sys\n"
            "from matplotlib import pyplot as plt\n"
            "print(os.environ['TASK2_MODE'], sys.executable)\n"
            "plt.plot([0, 1], [1, 0]);\n"
        )
        task2 = nbformat.v4.new_code_cell(
            self.code, id="task2-fit", metadata={"retain": True}
        )
        report = nbformat.v4.new_notebook(cells=[other, task2])
        nbformat.write(report, self.report)
        self.original = self.report.read_bytes()

    def test_smoke_and_report_keep_other_results(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            preview = run_task2(self.root, "smoke")
        self.assertIn(f"smoke {sys.executable}", output.getvalue())
        self.assertEqual(self.report.read_bytes(), self.original)
        section = nbformat.read(preview, as_version=4)
        self.assertEqual([cell.id for cell in section.cells], ["task2-fit"])
        self.assertIn(f"smoke {sys.executable}", section.cells[0].outputs[0].text)
        self.assertTrue(
            any("image/png" in out.get("data", {}) for out in section.cells[0].outputs)
        )

        self.assertEqual(run_task2(self.root, "report"), self.report)
        after = json.loads(self.report.read_bytes())
        changed = after["cells"][1]
        self.assertIn(
            f"report {sys.executable}", "".join(changed["outputs"][0]["text"])
        )
        self.assertEqual(changed["execution_count"], 1)
        before = json.loads(self.original)
        for field in ("outputs", "execution_count"):
            changed[field] = before["cells"][1][field]
        self.assertEqual(before, after)

    def test_failed_execution_and_editor_changes_are_preserved(self) -> None:
        with patch(
            "scripts.run_task2.NotebookClient.execute", side_effect=ValueError("failed")
        ):
            with self.assertRaisesRegex(ValueError, "failed"):
                run_task2(self.root, "train")
        self.assertEqual(self.report.read_bytes(), self.original)

        updated = self.original + b"\n"

        def edit_during_run(**kwargs) -> None:
            self.report.write_bytes(updated)

        with patch(
            "scripts.run_task2.NotebookClient.execute", side_effect=edit_during_run
        ):
            with self.assertRaisesRegex(RuntimeError, "edited during this run"):
                run_task2(self.root, "report")
        self.assertEqual(self.report.read_bytes(), updated)
