"""Test the build-along tutorial page -- its code must really work.

The tutorial in ``docs/tutorial.md`` has readers write a small message
queue themselves. These tests pull the code out of the page and run it,
so the page can never show an output its own program doesn't print.
"""

import re
import runpy
from pathlib import Path

import pytest

TUTORIAL = Path(__file__).parent.parent / "docs" / "tutorial.md"
PROGRAM_MARKERS = ("<!-- tutorial:program:start -->", "<!-- tutorial:program:end -->")
OUTPUT_MARKERS = ("<!-- tutorial:output:start -->", "<!-- tutorial:output:end -->")
DEFINITION_STARTS = ("import ", "from ", "def ", "class ", "    def ")
PROGRAM_FILE = "tiny_mq.py"
EXAMPLE_FILE = "tiny_mq_example.py"
EXAMPLE_WITH_OUTPUT = re.compile(r"```python\n([^`]*)```\n\n```text\n([^`]*)```")
STEP_EXAMPLES = 4


def _page() -> str:
    """Return the tutorial page's markdown."""
    return TUTORIAL.read_text(encoding="utf-8")


def _between(text: str, markers: tuple[str, str]) -> str:
    """Return the body of the single fenced block between two HTML-comment markers."""
    start, end = markers
    section = text.split(start, 1)[1].split(end, 1)[0]
    return section.split("\n", 2)[2].rsplit("```", 1)[0]


def _python_blocks(text: str) -> list[str]:
    """Return every fenced Python block on the page, in order."""
    return re.findall(r"```python\n(.*?)```", text, re.DOTALL)


def _step_examples() -> list[tuple[str, str]]:
    """Return each step's try-it code with the output block shown straight after it."""
    return [
        (code, output)
        for code, output in EXAMPLE_WITH_OUTPUT.findall(_page())
        if not code.startswith(DEFINITION_STARTS)
    ]


def _write_program(tmp_path: Path) -> Path:
    """Save the page's finished program to a file, as a reader would."""
    path = tmp_path / PROGRAM_FILE
    path.write_text(_between(_page(), PROGRAM_MARKERS), encoding="utf-8")
    return path


class TestFinishedProgram:
    """The whole program at the end of the page."""

    def test_prints_exactly_what_the_page_shows(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify running the program prints the output block shown under it."""
        runpy.run_path(str(_write_program(tmp_path)), run_name="__main__")
        assert capsys.readouterr().out == _between(_page(), OUTPUT_MARKERS)

    def test_every_step_appears_in_the_finished_program(self) -> None:
        """Verify each step's code is copied word for word into the whole program."""
        page = _page()
        program = _between(page, PROGRAM_MARKERS)
        steps = [block for block in _python_blocks(page) if block.startswith(DEFINITION_STARTS)]
        assert steps
        for step in steps:
            if step != program:
                assert step in program


class TestStepOutputs:
    """The small outputs shown after the try-it examples in each step."""

    def test_every_step_example_has_its_output_checked(self) -> None:
        """Verify the page has the expected number of try-it examples with outputs."""
        assert len(_step_examples()) == STEP_EXAMPLES

    @pytest.mark.parametrize("index", range(STEP_EXAMPLES))
    def test_example_prints_what_the_page_shows(
        self, index: int, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify a try-it example, run after the finished classes, prints its output block."""
        code, output = _step_examples()[index]
        program = _between(_page(), PROGRAM_MARKERS)
        path = tmp_path / EXAMPLE_FILE
        path.write_text(f"{program}\n{code}", encoding="utf-8")
        runpy.run_path(str(path))
        assert capsys.readouterr().out == output
