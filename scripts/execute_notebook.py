"""Execute a notebook in place and store its outputs.

Used to keep the released notebooks showing their results without requiring a
Jupyter server on the release machine. Cell code is executed in one namespace,
in order; stdout becomes a stream output, and ``display()`` becomes a text
output, so a reader sees the same numbers a Jupyter run would show.

Usage:  python scripts/execute_notebook.py notebooks/15_diagnostic_decomposition.ipynb
"""

import contextlib
import io
import json
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore", message=".*non-interactive.*")

ROOT = Path(__file__).resolve().parents[1]


def main(relative_path):
    path = ROOT / relative_path
    notebook = json.loads(path.read_text(encoding="utf-8"))
    namespace = {"__name__": "__main__"}
    executed = 0

    def fake_display(*objects):
        for obj in objects:
            print(repr(obj) if not hasattr(obj, "to_string") else obj.to_string())

    namespace["display"] = fake_display

    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        if not source.strip():
            continue
        executed += 1
        buffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(buffer):
                exec(compile(source, f"{relative_path}:cell{executed}", "exec"), namespace)
        except Exception as error:  # noqa: BLE001 - surface any failure clearly
            buffer.write(f"\n{type(error).__name__}: {error}\n")
            cell["execution_count"] = executed
            cell["outputs"] = [{"output_type": "stream", "name": "stdout", "text": buffer.getvalue().splitlines(True)}]
            path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(buffer.getvalue())
            raise SystemExit(f"Cell {executed} failed in {relative_path}") from error

        text = buffer.getvalue()
        cell["execution_count"] = executed
        cell["outputs"] = (
            [{"output_type": "stream", "name": "stdout", "text": text.splitlines(True)}] if text else []
        )

    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Executed {executed} code cells in {relative_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "notebooks/15_diagnostic_decomposition.ipynb")
