"""Can this change be merged now? If not, say why."""
from dataclasses import dataclass, field

SENSITIVE = {"money", "sign-in", "private data", "database"}
MAX_FIX_ROUNDS = 2


@dataclass
class Change:
    version: str                  # the latest version of the code
    checks_passed_on: str = ""    # the version the automatic checks passed on
    reviewed_version: str = ""    # the version the reviewer read
    verdict: str = ""             # "PASS" or "FIX"
    fix_rounds: int = 0
    touches: set = field(default_factory=set)
    approved_by_person: str = ""  # the version a person said yes to
    stopped: bool = False


def decide(change):
    """Return (can_merge, reason). The first rule that says no wins."""
    if change.stopped:
        return False, "stopped: a stop always beats a ready"
    if change.checks_passed_on != change.version:
        return False, "the automatic checks have not passed on this version"
    if change.reviewed_version != change.version:
        return False, "the review is for another version"
    if change.verdict != "PASS":
        if change.fix_rounds >= MAX_FIX_ROUNDS:
            return False, "two fix rounds: ask a stronger model or a person"
        return False, "the reviewer asked for a fix"
    if change.touches & SENSITIVE and change.approved_by_person != change.version:
        return False, "sensitive change: a person has to approve this version"
    return True, "ready to merge"
