import unittest
from merge_gate import Change, decide


def good(**changed):
    """A change that is ready to merge, with one thing changed at a time."""
    facts = dict(version="v2", checks_passed_on="v2", reviewed_version="v2", verdict="PASS")
    return Change(**{**facts, **changed})


class MergeGate(unittest.TestCase):
    def says_no(self, change, word):
        can_merge, reason = decide(change)
        self.assertFalse(can_merge)
        self.assertIn(word, reason)

    def test_a_reviewed_and_checked_change_can_merge(self):
        self.assertTrue(decide(good())[0])

    def test_an_old_review_does_not_count(self):
        self.says_no(good(reviewed_version="v1"), "another version")

    def test_old_checks_do_not_count(self):
        self.says_no(good(checks_passed_on="v1"), "checks")

    def test_a_missing_answer_is_not_a_pass(self):
        self.says_no(good(verdict=""), "fix")

    def test_stop_beats_ready(self):
        self.says_no(good(stopped=True), "stop")

    def test_two_fix_rounds_go_to_someone_else(self):
        self.says_no(good(verdict="FIX", fix_rounds=2), "person")

    def test_money_needs_a_person(self):
        self.says_no(good(touches={"money"}), "approve")
        self.assertTrue(decide(good(touches={"money"}, approved_by_person="v2"))[0])

    def test_a_yes_to_an_old_version_does_not_count(self):
        self.says_no(good(touches={"money"}, approved_by_person="v1"), "approve")


if __name__ == "__main__":
    unittest.main()
