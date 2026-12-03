# Copyright (c) 2026, MariaDB plc.
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2.0,
# as published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See
# the GNU General Public License, version 2.0, for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin St, Fifth Floor, Boston, MA 02110-1301 USA

"""Static checks of the repo-root run_tests.py summary.

pytest exits 0 when every test in a suite was skipped (pi without a reachable
provider, OpenCode without auth), so the runner must read the suite's JUnit XML
before calling it PASSED — see `.claude/context/gotchas.md`.
"""

from __future__ import annotations

import importlib.util

import pytest

from lib import skills

pytestmark = pytest.mark.static

_spec = importlib.util.spec_from_file_location("run_tests", skills.REPO_ROOT / "run_tests.py")
run_tests = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_tests)


def _junit(tmp_path, tests: int, skipped: int):
    xml = tmp_path / "suite-tests.xml"
    xml.write_text(
        f'<testsuites><testsuite tests="{tests}" skipped="{skipped}" '
        f'failures="0" errors="0"/></testsuites>',
        encoding="utf-8",
    )
    return xml


def test_all_skipped_suite_is_not_passed(tmp_path):
    assert run_tests._all_skipped(_junit(tmp_path, tests=12, skipped=12))


def test_partly_skipped_suite_is_passed(tmp_path):
    assert not run_tests._all_skipped(_junit(tmp_path, tests=12, skipped=3))


def test_missing_report_is_not_skipped(tmp_path):
    assert not run_tests._all_skipped(tmp_path / "absent-tests.xml")


def test_unparseable_report_is_not_skipped(tmp_path):
    xml = tmp_path / "broken-tests.xml"
    xml.write_text("<testsuites><testsuite tests=", encoding="utf-8")
    assert not run_tests._all_skipped(xml)


def test_non_numeric_counts_are_not_skipped(tmp_path):
    xml = tmp_path / "odd-tests.xml"
    xml.write_text('<testsuites><testsuite tests="x" skipped="x"/></testsuites>', encoding="utf-8")
    assert not run_tests._all_skipped(xml)


def test_all_xfailed_suite_is_passed(tmp_path):
    xml = tmp_path / "xfail-tests.xml"
    xml.write_text(
        '<testsuites><testsuite tests="1" skipped="1" failures="0" errors="0">'
        '<testcase name="t"><skipped type="pytest.xfail" message=""/></testcase>'
        "</testsuite></testsuites>",
        encoding="utf-8",
    )
    assert not run_tests._all_skipped(xml)
