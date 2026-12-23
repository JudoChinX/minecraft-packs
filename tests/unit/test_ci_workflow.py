"""Tests for .github/workflows/ci.yml, read as text: what a tag build waits for and what it leaves out."""

import re

from tests.helpers import REPO_ROOT


def _job(name: str) -> str:
    """Return one job's text, from its key to the next job's.

    Args:
        name: The job's key.
    """
    workflow = (REPO_ROOT / '.github/workflows/ci.yml').read_text(encoding='utf-8')
    jobs = re.split(r'(?m)^  (?=[a-z_]+:$)', workflow.split('\njobs:\n', 1)[1])
    (found,) = [job for job in jobs if job.startswith(f'{name}:\n')]
    return found


def _steps(name: str) -> list[str]:
    """Return the text of each step of one job.

    Args:
        name: The job's key.
    """
    return re.split(r'(?m)^      - ', _job(name).split('\n    steps:\n', 1)[1])[1:]


def test_pip_audit_is_the_only_step_a_tag_leaves_out() -> None:
    """Test the audit runs on main and pull requests, not on a tag, and no other step has a condition."""
    jobs = ('tests_and_quality', 'reproducible_build', 'release')
    conditional = [step for job in jobs for step in _steps(job) if re.search(r'(?m)^(?:        )?if:', step)]

    assert len(conditional) == 1
    assert conditional[0].startswith('name: pip-audit\n')
    assert "\n        if: ${{ !startsWith(github.ref, 'refs/tags/') }}\n" in conditional[0]


def test_release_needs_the_tests_and_the_build() -> None:
    """Test no release leaves before both the tests and the reproducible build are green."""
    assert '\n    needs: [tests_and_quality, reproducible_build]\n' in _job('release')


def test_reproducible_build_runs_beside_the_tests() -> None:
    """Test the reproducible build waits for no other job, nor do the tests."""
    assert 'needs:' not in _job('reproducible_build')
    assert 'needs:' not in _job('tests_and_quality')
