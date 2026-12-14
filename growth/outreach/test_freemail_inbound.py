"""Free-mail inbound-from-domain check in run_day.py (PR #246). No network, no sends."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run_day


def frm(addr):
    return {"fromAddress": addr}


class FreemailInboundTests(unittest.TestCase):
    strangers = [frm("Toolsmith Weekly <toolsmithweekly@gmail.com>"), frm("Brandon <grandpajackai@gmail.com>")]

    def test_other_gmail_senders_do_not_count_as_inbound(self):
        self.assertEqual(run_day.inbound_from_recipient(self.strangers, "joaomdmoura@gmail.com"), [])

    def test_same_gmail_address_still_counts_as_inbound(self):
        inbox = self.strangers + [frm("Joao Moura <JoaoMDMoura@gmail.com>")]
        self.assertEqual(len(run_day.inbound_from_recipient(inbox, "joaomdmoura@gmail.com")), 1)

    def test_icloud_matches_exact_address_only(self):
        inbox = [frm("someone@icloud.com"), frm("Mauricio <siumauricio@icloud.com>")]
        hits = run_day.inbound_from_recipient(inbox, "siumauricio@icloud.com")
        self.assertEqual([m["fromAddress"] for m in hits], ["Mauricio <siumauricio@icloud.com>"])

    def test_company_domain_still_matches_any_sender_at_domain(self):
        inbox = [frm("Sales <sales@restate.dev>"), frm("other@example.com")]
        self.assertEqual(len(run_day.inbound_from_recipient(inbox, "till@restate.dev")), 1)

    def test_bounces_are_ignored(self):
        inbox = [frm("mailer-daemon@googlemail.com"), frm("postmaster@restate.dev")]
        self.assertEqual(run_day.inbound_from_recipient(inbox, "till@restate.dev"), [])
        self.assertEqual(run_day.inbound_from_recipient(inbox, "x@gmail.com"), [])

    def test_existing_freemail_set_is_not_overridden(self):
        for d in ("aol.com", "pm.me", "gmail.com", "icloud.com"):
            self.assertIn(d, run_day.FREEMAIL_DOMAINS)
        self.assertEqual(run_day.inbound_match_key("owner@aol.com"), "owner@aol.com")
        self.assertEqual(run_day.inbound_match_key("Till@Restate.dev"), "restate.dev")


if __name__ == "__main__":
    unittest.main()
