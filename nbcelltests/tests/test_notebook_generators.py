# *****************************************************************************
#
# Copyright (c) 2019, the nbcelltests authors.
#
# This file is part of the nbcelltests library, distributed under the terms of
# the Apache License 2.0.  The full license can be found in the LICENSE file.
#
"""
Generators for test notebooks used in nbcelltests.

This module provides functions to generate test notebooks programmatically
instead of storing them as static .ipynb files. This addresses issue #150.
"""

import json
from typing import List, Dict, Any, Optional


def _base_notebook(cells: List[Dict[str, Any]], kernelspec: Optional[Dict] = None) -> Dict[str, Any]:
    """Create a base notebook structure with the given cells."""
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": kernelspec or {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.7.6"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }


def _code_cell(source: List[str], celltests: Optional[List[str]] = None, execution_count: int = None) -> Dict[str, Any]:
    """Create a code cell with optional celltests metadata."""
    metadata = {}
    if celltests:
        metadata["celltests"] = celltests
    return {
        "cell_type": "code",
        "execution_count": execution_count,
        "metadata": metadata,
        "outputs": [],
        "source": source
    }


def _markdown_cell(source: List[str], celltests: Optional[List[str]] = None) -> Dict[str, Any]:
    """Create a markdown cell with optional celltests metadata."""
    metadata = {}
    if celltests:
        metadata["celltests"] = celltests
    return {
        "cell_type": "markdown",
        "metadata": metadata,
        "source": source
    }


def _raw_cell(source: List[str]) -> Dict[str, Any]:
    """Create a raw cell."""
    return {
        "cell_type": "raw",
        "metadata": {},
        "source": source
    }


# =============================================================================
# Notebook Generators for Specific Tests
# =============================================================================

def generate_cumulative_run() -> Dict[str, Any]:
    """Generate _cumulative_run.ipynb - Tests that state builds up correctly."""
    cells = [
        _code_cell(["x = 0"], ["# no %cell"]),
        _code_cell([
            "try:\n",
            "    x\n",
            "except NameError:\n",
            "    x = 0"
        ], ["%cell"]),
        _code_cell(["x += 1"], ["%cell"]),
        _code_cell(["x += 1"], ["%cell"]),
        _code_cell(["pass"], ["%cell", "x += 1"]),
        _code_cell(["y = 10"], ["\n"]),  # default %cell
        _code_cell(["a = 1"], ["# no %cell"]),
        _code_cell(["z = 1"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_cell_error() -> Dict[str, Any]:
    """Generate _cell_error.ipynb - Tests exception in cell detection."""
    cells = [
        _code_cell(["raise Exception('My code does not even run')"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_test_error() -> Dict[str, Any]:
    """Generate _test_error.ipynb - Tests exception in test detection."""
    cells = [
        _code_cell(["x = 1"], ["%cell"]),
        _code_cell(["pass"], ["%cell", "raise Exception('My test is bad too')"]),
    ]
    return _base_notebook(cells)


def generate_test_fail() -> Dict[str, Any]:
    """Generate _test_fail.ipynb - Tests test failure detection."""
    cells = [
        _code_cell(["x = 1"], ["%cell", 'assert x == -1, "x should have been -1 but was %s" % x']),
        _code_cell(["x = 2"], ["%cell", 'assert x == -2, "x should have been -2 but was %s" % x']),
    ]
    return _base_notebook(cells)


def generate_counting() -> Dict[str, Any]:
    """Generate _cell_counting.ipynb - Tests cell/test correspondence."""
    cells = [
        _markdown_cell(["# Empty cell at start"]),
        _code_cell(["pass"], ["# no %cell"]),  # skipped
        _markdown_cell(["## Markdown cell"]),
        _code_cell(["x = 1"], ["%cell"]),
        _raw_cell(["Raw cell content"]),
        _code_cell(["y = 2"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_no_code_cells() -> Dict[str, Any]:
    """Generate _no_code_cells.ipynb - Notebook with no code cells."""
    cells = [
        _markdown_cell(["# Only markdown cells"]),
        _markdown_cell(["## Another markdown cell"]),
        _raw_cell(["Raw cell"]),
    ]
    return _base_notebook(cells)


def generate_skips() -> Dict[str, Any]:
    """Generate _skips.ipynb - Tests various skip conditions."""
    cells = [
        _code_cell(["", ""], [""]),  # completely empty cell and test
        _code_cell(["# just a comment"], [""]),  # no code, no test
        _code_cell(["x = 3"], []),  # no test metadata
        _code_cell(["x = 4"], ["%cell"]),  # empty test
        _code_cell(["x = 5"], ["%cell", "assert x == 6"]),  # no cell injection
    ]
    return _base_notebook(cells)


def generate_cell_coverage() -> Dict[str, Any]:
    """Generate _cell_coverage.ipynb - Tests cell coverage checking."""
    cells = [
        _code_cell(["# nothing"], [], 1),
        _markdown_cell([
            "def f(x): return x\n",
            "class X: pass"
        ]),
        _code_cell([
            "def f(x): return x\n",
            "f(1)\n",
            "f(2)"
        ], ["%cell", "def f(x): return x"], 2),
        _raw_cell([
            "class X: pass\n",
            "%magics3"
        ]),
        _code_cell(["x = 3"], [
            "x = 4\n",
            "assert x == 4\n",
            "%dirs\n",
            "# no %cell"
        ], 3),
        _code_cell(["x = 4"], [], 4),
        _code_cell(["%dirs\n", "class X: pass"], [], 5),
    ]
    nb = _base_notebook(cells)
    nb["metadata"]["celltests"] = {"cell_coverage": 50}
    return nb


def generate_cell_not_injected_or_mocked() -> Dict[str, Any]:
    """Generate _cell_not_injected_or_mocked.ipynb - Tests cell injection."""
    cells = [
        _code_cell(["x = 1"], ["%cell"]),
        _code_cell(["y = 2"], ["%cell"]),
        _code_cell(["z = 3"], ["%cell"]),
        _code_cell(["w = 4"], ["%cell"]),
        _code_cell(["v = 5"], ["%cell", "assert False", "some test code that doesn't inject cell"]),
    ]
    return _base_notebook(cells)


def generate_empty_cell_with_test() -> Dict[str, Any]:
    """Generate _empty_cell_with_test.ipynb - Empty cell with test."""
    cells = [
        _code_cell(["x = 1"], ["%cell"]),
        _code_cell([""], ["%cell", "assert x == 1"]),  # empty code cell with test
    ]
    return _base_notebook(cells)


def generate_emptyast_cell_with_test() -> Dict[str, Any]:
    """Generate _emptyast_cell_with_test.ipynb - Empty AST cell with test."""
    cells = [
        _code_cell(["x = 1"], ["%cell"]),
        _code_cell(["  \t  "], ["%cell", "assert x == 1"]),  # whitespace only
    ]
    return _base_notebook(cells)


def generate_non_code_cell() -> Dict[str, Any]:
    """Generate _non_code_cell.ipynb - Non-code cell with test metadata."""
    cells = [
        _markdown_cell(["some markdown"], [
            "# Use %cell to execute the cell\n",
            "pass\n",
            "\n"
        ]),
    ]
    return _base_notebook(cells, {
        "kernelspec": {
            "display_name": "Python 3.7.6 64-bit ('celltestsui': conda)",
            "language": "python",
            "name": "python37664bitcelltestsuiconda549e14be7f784a2fbde278c18c8be829"
        }
    })


def generate_broken_magics() -> Dict[str, Any]:
    """Generate _broken_magics.ipynb - Tests bad magic handling."""
    cells = [
        _code_cell(["%magics2"], ["%cell"]),  # bad magic
    ]
    return _base_notebook(cells)


def generate_kernel_cwd() -> Dict[str, Any]:
    """Generate _kernel_cwd.ipynb - Tests kernel working directory."""
    cells = [
        _code_cell([
            "with open('hello.txt', 'w') as f:\n",
            "    f.write('hello')"
        ], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_input_cell_multiline_string() -> Dict[str, Any]:
    """Generate _input_cell_multiline_string.ipynb."""
    cells = [
        _code_cell([
            "problemc = '''\n",
            "anything\n",
            "'''"
        ], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_input_test_multiline_string() -> Dict[str, Any]:
    """Generate _input_test_multiline_string.ipynb."""
    cells = [
        _code_cell(["x = 1"], ["%cell", "assert x == 1", "problemt = '''\nanything\n'''"]),
    ]
    return _base_notebook(cells)


def generate_input_cell_newline_string() -> Dict[str, Any]:
    """Generate _input_cell_newline_string.ipynb."""
    cells = [
        _code_cell(['problem = "\\n"'], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_input_test_newline_string() -> Dict[str, Any]:
    """Generate _input_test_newline_string.ipynb."""
    cells = [
        _code_cell(['problemc = "x"'], ["%cell", 'assert problemc == "x"', 'problemt = "\\n"']),
    ]
    return _base_notebook(cells)


def generate_input_test_injection_comment() -> Dict[str, Any]:
    """Generate _input_test_injection_comment.ipynb."""
    cells = [
        _code_cell(["x = 1"], ["%cell", "assert x == 1", "# comment in test"]),
    ]
    return _base_notebook(cells)


def generate_basic() -> Dict[str, Any]:
    """Generate basic.ipynb - Simple notebook for basic tests."""
    cells = [
        _code_cell(["x = 1"], ["%cell", "assert x == 1"]),
        _code_cell(["y = 2"], ["%cell", "assert y == 2"]),
    ]
    return _base_notebook(cells)


def generate_more() -> Dict[str, Any]:
    """Generate more.ipynb - Notebook with 4 cells for lint tests."""
    cells = [
        _code_cell(["x = 1"]),  # no test
        _code_cell(["y = 2"], ["%cell"]),
        _code_cell(["z = 3"], ["%cell"]),
        _code_cell(["w = 4"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_magics() -> Dict[str, Any]:
    """Generate magics.ipynb - Notebook with magic commands."""
    cells = [
        _code_cell(["%matplotlib inline"], ["%cell"]),
        _code_cell(["x = 1"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_kernel_check() -> Dict[str, Any]:
    """Generate _kernel_check.ipynb - Tests kernel selection."""
    cells = [
        _code_cell([
            "import os\n",
            "kernel_name = os.environ.get('KERNEL_NAME', 'unknown')\n",
            "print(f'Kernel: {kernel_name}')"
        ], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_kernel_check1() -> Dict[str, Any]:
    """Generate _kernel_check1.ipynb - Tests default kernel."""
    cells = [
        _code_cell([
            "import os\n",
            "kernel_name = os.environ.get('KERNEL_NAME', 'python3')\n",
            "print(f'Kernel: {kernel_name}')"
        ], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_lint_disable() -> Dict[str, Any]:
    """Generate _lint_disable.ipynb - Tests lint disable comments."""
    cells = [
        _code_cell(["# LINT_DISABLE: notebook_lines_per_cell\n", "x = 1\n", "y = 2\n", "z = 3"], ["%cell"]),
    ]
    return _base_notebook(cells)


def generate_lint_disable_empty_cell() -> Dict[str, Any]:
    """Generate _lint_disable_empty_cell.ipynb - Tests lint disable on empty cell."""
    cells = [
        _code_cell(["# LINT_DISABLE: notebook_lines_per_cell\n", "x = 1"], ["%cell"]),
        _code_cell(["# LINT_DISABLE: notebook_lines_per_cell\n", "y = 2\n", "z = 3\n", "w = 4"], ["%cell"]),
    ]
    return _base_notebook(cells)


# =============================================================================
# Registry of all generators
# =============================================================================

NOTEBOOK_GENERATORS = {
    "_cumulative_run.ipynb": generate_cumulative_run,
    "_cell_error.ipynb": generate_cell_error,
    "_test_error.ipynb": generate_test_error,
    "_test_fail.ipynb": generate_test_fail,
    "_cell_counting.ipynb": generate_counting,
    "_no_code_cells.ipynb": generate_no_code_cells,
    "_skips.ipynb": generate_skips,
    "_cell_coverage.ipynb": generate_cell_coverage,
    "_cell_not_injected_or_mocked.ipynb": generate_cell_not_injected_or_mocked,
    "_empty_cell_with_test.ipynb": generate_empty_cell_with_test,
    "_emptyast_cell_with_test.ipynb": generate_emptyast_cell_with_test,
    "_non_code_cell.ipynb": generate_non_code_cell,
    "_broken_magics.ipynb": generate_broken_magics,
    "_kernel_cwd.ipynb": generate_kernel_cwd,
    "_input_cell_multiline_string.ipynb": generate_input_cell_multiline_string,
    "_input_test_multiline_string.ipynb": generate_input_test_multiline_string,
    "_input_cell_newline_string.ipynb": generate_input_cell_newline_string,
    "_input_test_newline_string.ipynb": generate_input_test_newline_string,
    "_input_test_injection_comment.ipynb": generate_input_test_injection_comment,
    "basic.ipynb": generate_basic,
    "more.ipynb": generate_more,
    "magics.ipynb": generate_magics,
    "_kernel_check.ipynb": generate_kernel_check,
    "_kernel_check1.ipynb": generate_kernel_check1,
    "_lint_disable.ipynb": generate_lint_disable,
    "_lint_disable_empty_cell.ipynb": generate_lint_disable_empty_cell,
}


def generate_notebook(name: str) -> Dict[str, Any]:
    """Generate a notebook by name.

    Args:
        name: Name of the notebook to generate (e.g., "_cumulative_run.ipynb")

    Returns:
        Dictionary representing the notebook structure

    Raises:
        KeyError: If notebook name is not registered
    """
    if name not in NOTEBOOK_GENERATORS:
        raise KeyError(f"Unknown notebook: {name}. Available: {list(NOTEBOOK_GENERATORS.keys())}")
    return NOTEBOOK_GENERATORS[name]()


def write_notebook(name: str, path: str) -> None:
    """Generate and write a notebook to disk.

    Args:
        name: Name of the notebook to generate
        path: Path to write the notebook file
    """
    nb = generate_notebook(name)
    with open(path, 'w') as f:
        json.dump(nb, f, indent=2)


def get_all_notebook_names() -> List[str]:
    """Get list of all available notebook names."""
    return list(NOTEBOOK_GENERATORS.keys())