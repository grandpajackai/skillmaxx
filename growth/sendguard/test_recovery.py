"""Tests for bounce-pause recovery (skill outreach-list-hygiene-and-bounce-recovery, section B)."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .ledger import Ledger
from .pause import PauseSwitch
from .recovery import RECOVERY_NOTE, Recovery, classify_bounce, extract_recipient
from .rules import sha

ET = ZoneInfo("America/New_York")
NOW = datetime(2026, 12, 7, 18, 0, tzinfo=ET)

GMAIL_HARD = """Address not found Your message wasn't delivered to founders@hyperbrowser.ai because the address couldn't
be found. The response from the remote server was: 550 5.1.1 The email account that you tried to reach does not exist.
Final-Recipient: rfc822; founders@hyperbrowser.ai Action: failed Status: 5.1.1"""
ZOHO_HARD = """Undelivered Mail Returned to Sender. Final-Recipient: rfc822; editorial@aicodetoolkit.com Status: 550
Action: failed Diagnostic-Code: No Such User Here"""
GROUP = """Hello skillmaxx@gilventures.ai, We're writing to let you know that the group you tried to contact (partners)
may not exist, or you may not have permission to post messages to the group. Thanks, couchbase.com admins
----- Original message ----- To: partners@couchbase.com Subject: a data layer"""
BLOCK = """Message blocked. Your message to x@example.org has been blocked. 550 5.7.1 Our system has detected that this
message is likely unsolicited mail. Final-Recipient: rfc822; x@example.org"""
SOFT = """Delivery delayed. Final-Recipient: rfc822; a@example.net Status: 421 Action: failed Diagnostic-Code: 4.2.2
The recipient's mailbox is full."""
DELAY = """Mail Delivery Status Notification (Delay) THIS IS A WARNING MESSAGE ONLY. YOU DO NOT NEED TO RESEND.
Final-Recipient: rfc822; hello@devstools.co Status: 421 Action: delayed"""


def ev(body, subject, minutes_ago=60):
    return {"type": "bounce", "time_et": (NOW - timedelta(minutes=minutes_ago)).isoformat(),
            "subject": subject, "body": body}


class ClassifyTests(unittest.TestCase):
    def test_hard(self):
        self.assertEqual(classify_bounce(GMAIL_HARD, "delivery status notification (failure)"), "hard")
        self.assertEqual(classify_bounce(ZOHO_HARD, "undelivered mail returned to sender"), "hard")
        self.assertEqual(classify_bounce(GROUP, "delivery status notification (failure)"), "hard")

    def test_block(self):
        self.assertEqual(classify_bounce(BLOCK, "delivery status notification (failure)"), "block")

    def test_soft_and_delay(self):
        self.assertEqual(classify_bounce(SOFT, "undelivered mail returned to sender"), "soft")
        self.assertEqual(classify_bounce(DELAY, "mail delivery status notification (delay)"), "delay")

    def test_recipient_extraction(self):
        self.assertEqual(extract_recipient(GMAIL_HARD), "founders@hyperbrowser.ai")
        self.assertEqual(extract_recipient(ZOHO_HARD), "editorial@aicodetoolkit.com")
        self.assertEqual(extract_recipient(GROUP), "partners@couchbase.com")


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sd = Path(self.tmp.name)
        self.r = Recovery(self.sd)
        self.pause = PauseSwitch(self.sd)

    def tearDown(self):
        self.tmp.cleanup()

    def sent(self, n, hours_ago=2):
        return [NOW - timedelta(hours=hours_ago, minutes=i) for i in range(n)]

    def test_not_paused_does_nothing(self):
        out = self.r.after_audit({}, [ev(GMAIL_HARD, "failure")], self.sent(10), now=NOW)
        self.assertFalse(out["paused"])
        self.assertEqual(Ledger(self.sd).suppressed(), set())

    def test_bounce_pause_suppresses_hard_and_flags_ceo_recovery(self):
        self.pause.trip("3 bounces in the last 24h")
        events = [ev(GMAIL_HARD, "failure", 300), ev(ZOHO_HARD, "undelivered", 200), ev(GROUP, "failure", 100)]
        out = self.r.after_audit({}, events, self.sent(80), now=NOW)
        sup = Ledger(self.sd).suppressed()
        for a in ("founders@hyperbrowser.ai", "editorial@aicodetoolkit.com", "partners@couchbase.com"):
            self.assertIn(sha(a), sup, a)
        self.assertTrue(out["needs_reverify"])
        self.assertTrue(out["needs_coo_signoff"])
        self.assertFalse(out["escalate_to_brandon"])
        info = self.pause.info()
        self.assertEqual(info["resume_note"], RECOVERY_NOTE)
        self.assertTrue(self.pause.is_paused())  # never auto-resumes
        alerts = (self.sd / "alerts.log").read_text()
        self.assertIn("CEO agent recovers under section B", alerts)
        self.assertNotIn("needs Brandon", alerts)

    def test_block_escalates_to_brandon(self):
        self.pause.trip("3 bounces in the last 24h")
        out = self.r.after_audit({}, [ev(BLOCK, "failure")], self.sent(100), now=NOW)
        self.assertTrue(out["escalate_to_brandon"])
        self.assertIn("block or spam complaint in a bounce", out["escalation_reasons"])
        self.assertIn("needs Brandon", out["alert"])
        self.assertNotIn(sha("x@example.org"), Ledger(self.sd).suppressed())

    def test_bounce_rate_5pct_escalates(self):
        self.pause.trip("3 bounces in the last 24h")
        events = [ev(GMAIL_HARD, "failure", 10), ev(ZOHO_HARD, "undelivered", 20), ev(GROUP, "failure", 30)]
        out = self.r.after_audit({}, events, self.sent(40), now=NOW)  # 3/40 = 7.5%
        self.assertTrue(out["escalate_to_brandon"])
        self.assertTrue(any("bounce rate" in r for r in out["escalation_reasons"]))
        out2 = Recovery(self.sd).after_audit({}, events, self.sent(100), now=NOW)  # 3%
        self.assertFalse(any("bounce rate" in r for r in out2["escalation_reasons"]))

    def test_second_pause_within_7_days_escalates(self):
        self.pause.trip("3 bounces in the last 24h")
        out = self.r.after_audit({}, [], self.sent(100), now=NOW)
        self.assertFalse(out["escalate_to_brandon"])
        self.pause.resume("Brandon: resume test, approval text")
        self.r.after_audit({}, [], self.sent(100), now=NOW + timedelta(hours=1))  # records episode end
        self.pause.trip("3 bounces in the last 24h")
        out = self.r.after_audit({}, [], self.sent(100), now=NOW + timedelta(days=2))
        self.assertTrue(out["escalate_to_brandon"])
        self.assertTrue(any("pauses in the last 7 days" in r for r in out["escalation_reasons"]))

    def test_money_or_new_account_escalates(self):
        self.pause.trip("manual")
        out = self.r.after_audit({}, [], self.sent(100), now=NOW, needs_money_or_account=True)
        self.assertIn("fix needs money or a new account", out["escalation_reasons"])

    def test_soft_bounce_not_suppressed(self):
        self.pause.trip("3 bounces in the last 24h")
        self.r.after_audit({}, [ev(SOFT, "undelivered")], self.sent(100), now=NOW)
        self.assertNotIn(sha("a@example.net"), Ledger(self.sd).suppressed())

    def test_alerts_not_repeated_when_nothing_changes(self):
        self.pause.trip("3 bounces in the last 24h")
        self.r.after_audit({}, [ev(GMAIL_HARD, "failure")], self.sent(100), now=NOW)
        n1 = (self.sd / "alerts.log").read_text().count("recovery")
        self.r.after_audit({}, [ev(GMAIL_HARD, "failure")], self.sent(100), now=NOW + timedelta(minutes=15))
        n2 = (self.sd / "alerts.log").read_text().count("recovery")
        self.assertEqual(n1, n2)


class ResumeAckTests(unittest.TestCase):
    """Dec 8 2026: a manual resume left the 3 already-handled Dec 7 bounces in the 24h window and re-tripped."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sd = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def cfg(self):
        from .config import GuardConfig
        return GuardConfig(project_dir=self.sd, slug="t", name="t", owner="o", kind="email", business_key="t",
                           rules={}, purposes={}, state_dir=self.sd, status_path=self.sd / "s.json",
                           auditor={"bounce_spike": 3, "error_spike": 3, "spike_window_hours": 24})

    def bounces(self, mins_ago):
        return [{"type": "bounce", "time_et": (NOW - timedelta(minutes=m)).isoformat()} for m in mins_ago]

    def test_no_resume_three_bounces_still_trip(self):
        from .auditor import spike_reason
        from .pause import unacked
        ev3 = self.bounces([300, 200, 100])
        self.assertIn("3 bounces", spike_reason(self.cfg(), unacked(ev3, self.sd), NOW)[2])

    def test_resume_acknowledges_existing_bounces(self):
        from .auditor import spike_reason
        from .pause import bounce_ack_cutoff, unacked
        ev3 = self.bounces([300, 200, 100])
        p = PauseSwitch(self.sd)
        p.trip("3 bounces in the last 24h")
        p.resume("Brandon: resume after section B", now=NOW)
        self.assertIsNotNone(bounce_ack_cutoff(self.sd))
        later = NOW + timedelta(hours=14)  # next morning: all three still inside the 24h window
        self.assertEqual(spike_reason(self.cfg(), unacked(ev3, self.sd), later)[2], "")

    def test_new_bounces_after_resume_still_count(self):
        from .auditor import spike_reason
        from .pause import unacked
        p = PauseSwitch(self.sd)
        p.resume("Brandon: resume after section B", now=NOW)
        later = NOW + timedelta(hours=14)
        old = self.bounces([300, 200, 100])
        new = [{"type": "bounce", "time_et": (NOW + timedelta(hours=14, minutes=-m)).isoformat()} for m in (30, 20, 10)]
        self.assertIn("3 bounces", spike_reason(self.cfg(), unacked(old + new, self.sd), later)[2])
        self.assertEqual(spike_reason(self.cfg(), unacked(old + new[:2], self.sd), later)[2], "")

    def test_recovery_ignores_acked_but_still_suppresses_hard(self):
        p = PauseSwitch(self.sd)
        events = [ev(GMAIL_HARD, "failure", 300), ev(ZOHO_HARD, "undelivered", 200), ev(GROUP, "failure", 100)]
        p.resume("Brandon: resume after section B", now=NOW)
        later = NOW + timedelta(hours=14)
        p.trip("3 bounces in the last 24h")
        out = Recovery(self.sd).after_audit({}, events, [later - timedelta(hours=h) for h in range(1, 7)], now=later)
        self.assertEqual(out["bounces_24h"], 0)
        self.assertFalse(out["escalate_to_brandon"])
        self.assertIn(sha("founders@hyperbrowser.ai"), Ledger(self.sd).suppressed())

    def test_unreadable_time_fails_safe(self):
        from .pause import unacked
        PauseSwitch(self.sd).resume("Brandon: resume after section B", now=NOW)
        self.assertEqual(len(unacked([{"type": "bounce", "time_et": "garbage"}], self.sd)), 1)


if __name__ == "__main__":
    unittest.main()
