# *****************************************************************************
#
# Copyright (c) 2019, the nbcelltests authors.
#
# This file is part of the nbcelltests library, distributed under the terms of
# the Apache License 2.0.  The full license can be found in the LICENSE file.
#
import nbformat
import pytest
from pathlib import Path

from nbcelltests import test as celltests
from nbcelltests.define import TestType as ReportType


@pytest.mark.parametrize(
    ("collect_only", "fail", "expected_statuses", "expected_writes"),
    [
        pytest.param(False, False, [1, 1], "ran\n", id="runs-once"),
        pytest.param(False, True, [1, -1], "ran\n", id="reports-failure"),
        pytest.param(True, True, [0, 0], "", id="collects-without-executing"),
    ],
)
def test_run_with_report(tmp_path, monkeypatch, collect_only, fail, expected_statuses, expected_writes):
    marker = tmp_path / "runs.txt"
    notebook = str(tmp_path / "test_report.ipynb")

    def generate_test_module(source, filename):
        assert source == notebook
        Path(filename).write_text(
            "def test_code_cell_1():\n"
            f"    with open({str(marker)!r}, 'a', encoding='utf-8') as stream:\n"
            "        stream.write('ran\\n')\n"
            "def test_code_cell_2():\n"
            f"    assert {not fail!r}\n",
            encoding="utf-8",
        )
        return filename

    # Exercise the real pytest subprocess and reporter without starting a notebook kernel.
    monkeypatch.setattr(celltests, "generateTests", generate_test_module)
    results = celltests.runWithReport(notebook, collect_only=collect_only)

    assert [(result.cell, result.type, result.passed) for result in results] == [
        (cell, ReportType.CELL_TEST, status) for cell, status in enumerate(expected_statuses, start=1)
    ]
    assert (marker.read_text(encoding="utf-8") if marker.exists() else "") == expected_writes


def test_collect_notebook_cells(tmp_path):
    notebook = tmp_path / "notebook.ipynb"
    nbformat.write(
        nbformat.v4.new_notebook(
            cells=[
                nbformat.v4.new_markdown_cell("Example"),
                nbformat.v4.new_code_cell("x = 1"),
                nbformat.v4.new_code_cell("assert x == 2"),
            ],
        ),
        notebook,
    )

    results = celltests.runWithReport(str(notebook), collect_only=True)
    assert [(result.cell, result.type, result.passed) for result in results] == [
        (1, ReportType.CELL_TEST, 0),
        (2, ReportType.CELL_TEST, 0),
    ]
