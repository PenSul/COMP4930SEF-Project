"""Run the Task 2 report cells in a fresh kernel while preserving other tasks' results."""

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient
from nbformat import NotebookNode


def show_progress(cell: NotebookNode, cell_index: int) -> None:
    """Print the section step before a potentially long fit or prediction."""
    if cell.cell_type == "code":
        print(f"[{cell_index + 1}] {cell.id}", flush=True)


def show_fit_output(cell: NotebookNode, **_: object) -> None:
    """Echo the fit's device, checkpoint and epoch log to the terminal."""
    if cell.id in {"task2-fit", "task2-display"}:
        for output in cell.outputs:
            if output.output_type == "stream" and output.name == "stdout":
                print(output.text, end="", flush=True)


def run_task2(root: Path, mode: str) -> Path:
    """Execute a fresh Task 2 section and atomically publish successful outputs."""
    if mode not in {"smoke", "train", "report"}:
        raise ValueError(f"Unknown Task 2 mode: {mode}")
    report_path = root / "project_report.ipynb"
    original = report_path.read_bytes()
    report = nbformat.reads(original.decode("utf-8"), as_version=4)
    section = nbformat.v4.new_notebook(
        cells=[cell for cell in report.cells if cell.id.startswith("task2-")]
    )
    if not any(cell.cell_type == "code" for cell in section.cells):
        raise ValueError("The report contains no executable Task 2 cells.")

    client = NotebookClient(
        section,
        kernel_name="python3",
        timeout=None,
        force_raise_errors=True,
        record_timing=False,
        extra_arguments=["--matplotlib=inline"],
        on_cell_start=show_progress,
        on_cell_executed=show_fit_output,
    )
    # A globally registered python3 kernel may point outside the mise environment.
    client.km = client.create_kernel_manager()
    spec = client.km.kernel_spec
    if spec is None:
        raise RuntimeError("The Jupyter python3 kernel specification is missing.")
    spec.argv[0] = sys.executable
    print(f"Task 2 {mode} | {sys.executable}", flush=True)
    client.execute(
        cwd=str(root),
        env={
            **os.environ,
            "TASK2_MODE": mode,
            "TASK2_NOTEBOOK_SHA256": hashlib.sha256(original).hexdigest(),
        },
    )

    executed = nbformat.writes(section)
    if mode == "smoke":
        destination = root / "artifacts/task2/smoke-preview.ipynb"
        contents = executed
    else:
        destination = report_path
        # Keep sources and metadata exactly as submitted, even inside Task 2.
        document = json.loads(original)
        results = {cell["id"]: cell for cell in json.loads(executed)["cells"]}
        for cell in document["cells"]:
            if cell["cell_type"] == "code" and cell["id"] in results:
                result = results[cell["id"]]
                cell["outputs"] = result["outputs"]
                cell["execution_count"] = result["execution_count"]
        contents = json.dumps(document, ensure_ascii=False, indent=1)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as work:
        staged = Path(work) / destination.name
        staged.write_text(contents.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
        if destination.exists():
            shutil.copymode(destination, staged)
        if report_path.read_bytes() != original:
            raise RuntimeError(
                "The report was edited during this run. Its edits were kept."
            )
        staged.replace(destination)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("smoke", "train", "report"))
    args = parser.parse_args()
    print(f"Saved {run_task2(Path(__file__).resolve().parents[1], args.mode)}")
