import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run_day


def msg(to):
    return {"toAddress": f"<{to}>"}


class PriorRoleInboxTests(unittest.TestCase):
    def test_default_domain_block_unchanged(self):
        x = {"company": "Sendbird", "to": "john@sendbird.com"}
        self.assertEqual(run_day.prior_sent_conflict(x, [msg("partnerships@sendbird.com")], [msg("partnerships@sendbird.com")]), "already in Sent")

    def test_no_prior_send(self):
        x = {"company": "Lovable", "to": "anton.osika@gmail.com"}
        self.assertEqual(run_day.prior_sent_conflict(x, [], []), "")

    def test_founder_note_after_role_inbox_allowed(self):
        x = {"company": "Sendbird", "to": "john@sendbird.com", "prior_role_inbox": "partnerships@sendbird.com"}
        s = [msg("partnerships@sendbird.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s, s), "")

    def test_prior_send_to_same_address_blocks(self):
        x = {"company": "Sendbird", "to": "john@sendbird.com", "prior_role_inbox": "partnerships@sendbird.com"}
        s = [msg("partnerships@sendbird.com"), msg("john@sendbird.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s, s), "already in Sent (this address)")

    def test_other_address_at_domain_blocks(self):
        x = {"company": "Sendbird", "to": "john@sendbird.com", "prior_role_inbox": "partnerships@sendbird.com"}
        s = [msg("partnerships@sendbird.com"), msg("ceo@sendbird.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s, s), "already in Sent (another address at this domain)")

    def test_role_recipient_blocks(self):
        x = {"company": "Dify", "to": "hello@dify.ai", "prior_role_inbox": "business@dify.ai"}
        self.assertEqual(run_day.prior_sent_conflict(x, [msg("business@dify.ai")], [msg("business@dify.ai")]), "founder first note needs a person inbox")

    def test_freemail_founder_only_checks_exact_address(self):
        x = {"company": "X", "to": "founder@gmail.com", "prior_role_inbox": "partners@x.com"}
        s = [msg("someone-else@gmail.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s, s), "")
        s2 = [msg("founder@gmail.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s2, s2), "already in Sent (this address)")

    def test_freemail_new_lead_not_blocked_by_other_gmail_sends(self):
        x = {"company": "CrewAI", "to": "joaomdmoura@gmail.com"}
        s = [msg("jason.zhou.design@gmail.com")]
        self.assertEqual(run_day.prior_sent_conflict(x, s, s), "")
        s2 = s + [msg("Joao <joaomdmoura@gmail.com>")]
        self.assertEqual(run_day.prior_sent_conflict(x, s2, s2), "already in Sent (this address)")

    def test_prior_role_flag_with_no_prior_send_allows(self):
        x = {"company": "Sendbird", "to": "john@sendbird.com", "prior_role_inbox": "partnerships@sendbird.com"}
        self.assertEqual(run_day.prior_sent_conflict(x, [], []), "")


if __name__ == "__main__":
    unittest.main()
