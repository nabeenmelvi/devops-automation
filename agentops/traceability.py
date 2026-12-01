"""Requirement-traceable mode ("agents_rt").

Motivation (from the failure analysis): the agents' own tests rarely check explicit requirements such as
"does not modify the input list" or "booleans are not valid". The Coder misses them, the Tester never tests
them, so the self-healing loop has nothing to react to. In this mode every explicit rule in the task becomes a
numbered requirement R1..Rn that flows through the whole pipeline:
  Planner -> numbered requirement list
  Tester  -> >= 1 separate test per requirement (test_r<N>_...)
  Reviewer-> explicit PASS/FAIL line per requirement
"""
from __future__ import annotations

import re

TRACE_PLANNER = (
    "\n\nTRACEABILITY MODE: after your plan, add a section titled exactly `## REQUIREMENTS` containing a "
    "numbered list `R1:`, `R2:`, ... Each line is ONE atomic, testable requirement copied or derived directly "
    "from the task text. Include EVERY explicit rule: each error that must be raised and when, each edge case, "
    "each statement about not modifying inputs, and each statement about return types or ordering. "
    "Do not invent requirements."
)

TRACE_TESTER = (
    "\n\nTRACEABILITY MODE: the plan ends with a numbered requirement list (R1, R2, ...). Write at least one "
    "SEPARATE test function for EVERY requirement, named `test_r<N>_<short_description>`, testing exactly that "
    "one behaviour. Do not test anything that is not listed."
)

TRACE_REVIEWER = (
    "\n\nTRACEABILITY MODE: the plan ends with a numbered requirement list. Before your verdict, go through "
    "EVERY requirement and write one line `R<N>: PASS` or `R<N>: FAIL - <reason>` after reading the code. "
    "If any requirement FAILs, the verdict must be REQUEST_CHANGES and your comments must say exactly what to change."
)


def requirement_ids(plan: str) -> list[int]:
    """Numbers of the requirements R<N> listed in the plan. Tolerates the formats small models use:
    'R1: x', '- R1: x', '1. R1: x', '**R1**: x', '**R1:** x', 'R1 - x', '#### R1.'"""
    ids: set[int] = set()
    for line in plan.splitlines():
        line = re.sub(r"^[\s>*#\-\u2022\d.)]+", "", line)      # bullets, numbering, markdown marks
        m = re.match(r"\**R(\d+)\**\s*[:.)\-\u2013\u2014]", line)
        if m:
            ids.add(int(m.group(1)))
    return sorted(ids)


def covered_ids(test_sources: dict[str, str]) -> list[int]:
    found: set[int] = set()
    for src in test_sources.values():
        found |= {int(x) for x in re.findall(r"def test_r(\d+)_", src)}
    return sorted(found)
