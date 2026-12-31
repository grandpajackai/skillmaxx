#!/usr/bin/env python3
"""SkillMaxx send guard + outreach pacing tests. Dry: no Zoho, Bluesky, Buffer, Beehiiv or Telegram.

Run: python3 growth/guard/test_guard.py
Every network call is patched to fail the test; the raw Zoho POST is replaced by a fake.
"""
from __future__ import annotations

import datetime as dt
import fcntl
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

TMP = tempfile.mkdtemp(prefix="smx-guard-test-")
os.environ["SKILLMAXX_GUARD_STATE"] = os.path.join(TMP, "state")
os.environ["SKILLMAXX_OUTREACH_PACING"] = os.path.join(TMP, "pacing.json")
os.environ["SKILLMAXX_OUTREACH_LOCK"] = os.path.join(TMP, "outreach.lock")
os.environ["SKILLMAXX_POSTAL_ADDRESS"] = "Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130"
os.environ.pop("SENDGUARD_READONLY", None)

GROWTH = Path(__file__).resolve().parent.parent
for p in (GROWTH, GROWTH / "outreach", GROWTH / "scripts", GROWTH / "social", GROWTH / "bluesky"):
    sys.path.insert(0, str(p))


def _no_network(*a, **k):
    raise AssertionError("a test tried to reach the network")


urllib.request.urlopen = _no_network  # belt and braces: nothing below may leave the box

import guardlib  # noqa: E402
import lib  # noqa: E402
import run_day  # noqa: E402
import zoho_mail as z  # noqa: E402
from sendguard import Blocked  # noqa: E402
from sendguard.auditor import run_audit  # noqa: E402
from sendguard.corpus import replay  # noqa: E402

ET = ZoneInfo("America/New_York")
MON_10 = dt.datetime(2026, 11, 30, 10, 0, tzinfo=ET)
ADDR = os.environ["SKILLMAXX_POSTAL_ADDRESS"]


def fresh_state():
    import shutil
    for p in ("state", "pacing.json", "outreach.lock"):
        q = Path(TMP) / p
        if q.is_dir():
            shutil.rmtree(q)
        elif q.exists():
            q.unlink()


def pitch(name="Adam"):
    return lib.append_footer(run_day.new_body(name, "Agent observability, in front of people picking agent tools.",
                                              "Last night 908 of 1094 installs passed."), ADDR)


class FakeZoho:
    """Stands in for zoho_mail.call (the HTTP layer). Records POSTs; never touches the network."""
    def __init__(self, status=200):
        self.posts = []
        self.status = status

    def __call__(self, method, path, body=None, params=None, _gate_pass=None):
        if method.upper() != "GET" and path.startswith("/messages") and _gate_pass is not z._GATE_PASS:
            raise PermissionError("refused")
        self.posts.append((method, path, body))
        return self.status, {"data": {"messageId": f"m{len(self.posts)}"}}


class GateInZohoTests(unittest.TestCase):
    def setUp(self):
        fresh_state()

    def test_send_without_purpose_is_refused(self):
        with self.assertRaises(TypeError):
            z.send("adam@example.com", "subj", pitch())  # purpose is a required keyword
        with mock.patch.object(z, "call", FakeZoho()) as fake:
            with self.assertRaises(Blocked) as ctx:
                z.send("adam@example.com", "subj", pitch(), purpose="")
            self.assertEqual(ctx.exception.problems, ["missing_purpose"])
            self.assertEqual(fake.posts, [])

    def test_raw_zoho_post_refused_outside_gate(self):
        with self.assertRaises(PermissionError):
            z.call("POST", "/messages", {"toAddress": "a@example.com"})
        with self.assertRaises(PermissionError):
            z._raw_send({"toAddress": "a@example.com"}, None, None)

    def test_good_send_goes_through_and_is_recorded_hashes_only(self):
        fake = FakeZoho()
        with mock.patch.object(z, "call", fake):
            st, j = z.send("adam@example.com", "A founding sponsor slot on SkillMaxx", pitch(),
                           purpose="outreach_first", now=MON_10)
        self.assertEqual(st, 200)
        self.assertEqual(len(fake.posts), 1)
        led = (Path(TMP) / "state" / "email" / "sent_ledger.jsonl").read_text()
        self.assertNotIn("@", led)
        self.assertNotIn("Adam", led)
        pur = (Path(TMP) / "state" / "email" / "purposes.jsonl").read_text()
        self.assertIn('"mid": "m1"', pur)
        self.assertNotIn("@", pur)

    def test_second_send_within_minimum_gap_is_held(self):
        fake = FakeZoho()
        with mock.patch.object(z, "call", fake):
            z.send("adam@example.com", "A founding sponsor slot on SkillMaxx", pitch(), purpose="outreach_first", now=MON_10)
            with self.assertRaises(Blocked) as ctx:
                z.send("adi@example.com", "A founding sponsor slot on SkillMaxx", pitch("Adi"), purpose="outreach_first",
                       now=MON_10 + dt.timedelta(minutes=7))
        self.assertIn("too_soon_after_last_send", ctx.exception.problems)
        self.assertEqual(len(fake.posts), 1)

    def test_generic_inbox_and_wrong_postal_address_held(self):
        with mock.patch.object(z, "call", FakeZoho()) as fake:
            with self.assertRaises(Blocked) as ctx:
                z.send("info@example.com", "A founding sponsor slot on SkillMaxx", pitch(), purpose="outreach_first", now=MON_10)
            self.assertIn("generic_inbox", ctx.exception.problems)
            body = pitch().replace("66 W Flagler St #900", "500 Sample Ave")
            with self.assertRaises(Blocked) as ctx:
                z.send("adam@example.com", "A founding sponsor slot on SkillMaxx", body, purpose="outreach_first", now=MON_10)
            self.assertIn("missing_postal_address", ctx.exception.problems)
            self.assertEqual(fake.posts, [])

    def test_non_200_is_not_recorded_as_sent(self):
        with mock.patch.object(z, "call", FakeZoho(status=500)):
            st, _ = z.send("adam@example.com", "A founding sponsor slot on SkillMaxx", pitch(), purpose="outreach_first", now=MON_10)
        self.assertEqual(st, 500)
        self.assertFalse((Path(TMP) / "state" / "email" / "sent_ledger.jsonl").exists())


class PauseBlocksEveryPathTests(unittest.TestCase):
    def setUp(self):
        fresh_state()
        guardlib.email_gate().pause.trip("test pause", source="auto")
        guardlib.social_gate().pause.trip("test pause", source="auto")

    def test_pause_blocks_all_email_purposes_and_posts(self):
        fake = FakeZoho()
        cases = [
            ("outreach_first", {}), ("outreach_followup", {}), ("outreach_final", {}),
            ("auto_reply", {"intent": "interested", "inbound_text": "How much is a slot?"}),
            ("approved_oneoff", {"approval": "Brandon: send this one, 11/30 10 AM"}),
        ]
        with mock.patch.object(z, "call", fake):
            for purpose, kw in cases:
                with self.assertRaises(Blocked) as ctx:
                    z.send("adam@example.com", "Re: A founding sponsor slot", pitch(), purpose=purpose, now=MON_10, **kw)
                self.assertIn("paused", ctx.exception.problems, purpose)
        self.assertEqual(fake.posts, [])
        self.assertIn("paused", guardlib.check_post("bluesky", "Install results are up."))
        self.assertIn("paused", guardlib.check_post("buffer:x", "Install results are up.", queued=1))

    def test_pause_blocks_bluesky_posters(self):
        import bluesky_post
        import bsky_api
        hit = []
        with mock.patch.object(bluesky_post, "_raw_post_item", lambda *a, **k: hit.append(1)):
            with self.assertRaises(Blocked):
                bluesky_post.post_item({}, {"accessJwt": "x", "did": "d"}, {"text": "Install results are up."})
        c = bsky_api.Client.__new__(bsky_api.Client)
        with mock.patch.object(bsky_api.Client, "_raw_create_post", lambda *a, **k: hit.append(1)):
            with self.assertRaises(Blocked):
                c.create_post("Thanks, Sam! Glad the report helped.")
        self.assertEqual(hit, [])

    def test_raw_bluesky_posts_refused_outside_gate(self):
        import bluesky_post
        import bsky_api
        with self.assertRaises(PermissionError):
            bluesky_post._raw_post_item({}, {"accessJwt": "x", "did": "d"}, {"text": "hi there"})
        c = bsky_api.Client.__new__(bsky_api.Client)
        with self.assertRaises(PermissionError):
            c._raw_create_post("hi there")


class CorpusTests(unittest.TestCase):
    def test_email_mistakes_blocked_and_good_pass(self):
        rep = replay(guardlib.email_config(inject_postal=False))
        self.assertGreaterEqual(rep["bad"], 30)
        self.assertEqual(rep["got_through"], [])
        self.assertEqual(rep["weakened"], [])
        self.assertEqual(rep["good_rejected"], [])
        ids = {c["id"] for c in json.loads((GROWTH / "guard" / "corpus.json").read_text())["bad"]}
        for must in ("smx-nov23-info-inbox", "smx-nov27-mid-sleep-restart-5min", "smx-two-minutes-apart",
                     "smx-no-unsubscribe-line", "smx-no-postal-address", "smx-batch-over-cap",
                     "smx-auto-reply-already-replied", "smx-auto-reply-to-no-thanks"):
            self.assertIn(must, ids)

    def test_social_mistakes_blocked_and_good_pass(self):
        rep = replay(guardlib.social_config())
        self.assertEqual(rep["got_through"], [])
        self.assertEqual(rep["good_rejected"], [])
        self.assertGreaterEqual(rep["bad"], 10)

    def test_committed_corpus_has_only_example_addresses(self):
        import re
        for f in ("corpus.json", "corpus.social.json"):
            for a in re.findall(r"[\w.+-]+@([\w.-]+)", (GROWTH / "guard" / f).read_text()):
                self.assertEqual(a, "example.com", f)

    def test_real_queue_posts_pass_social_rules(self):
        q = json.loads((GROWTH / "social" / "bluesky-queue.json").read_text())
        items = q["items"] if isinstance(q, dict) else q
        g = guardlib.social_gate()
        for it in items[-20:]:
            probs = set(g.check(guardlib.post_msg("bluesky", it.get("text") or ""), MON_10, ctx={}))
            self.assertEqual(probs, set(), it.get("id"))

    def test_role_inbox_rules(self):
        self.assertEqual(guardlib.inbox_class("partnerships@example.com"), "role")
        self.assertEqual(guardlib.inbox_class("collaborations@example.com"), "role")
        self.assertEqual(guardlib.inbox_class("sponsorships@example.com"), "role")
        self.assertEqual(guardlib.inbox_class("partners+noreply@example.com"), "automated")
        for blocked in ("info", "hello", "sales", "support", "team"):
            self.assertEqual(guardlib.inbox_class(f"{blocked}@example.com"), "generic", blocked)
        self.assertEqual(guardlib.inbox_class("noreply@example.com"), "automated")
        self.assertEqual([j[0] for j in run_day.rank_jobs([["A", "info@example.com"], ["B", "partnerships@example.com"],
                                                             ["C", "jane.doe@example.com"]])], ["C", "B", "A"])

    def test_buffer_rules(self):
        fresh_state()
        self.assertIn("channel_not_allowed", guardlib.check_post("buffer:bluesky", "Install results are up."))
        self.assertIn("channel_not_allowed", guardlib.check_post("buffer:instagram", "Install results are up."))
        self.assertIn("buffer_queue_full", guardlib.check_post("buffer:x", "Install results are up.", queued=10))
        self.assertEqual(guardlib.check_post("buffer:linkedin", "Install results are up.", queued=3), [])


class AuditorTests(unittest.TestCase):
    def setUp(self):
        fresh_state()
        self.cfg = guardlib.email_config(inject_postal=False)

    def _sent(self, to, body, minutes=0, subject="A founding sponsor slot"):
        t = MON_10 + dt.timedelta(minutes=minutes)
        return {"messageId": f"s{minutes}", "folderId": "f", "toAddress": to, "subject": subject,
                "sentDateInGMT": str(int(t.timestamp() * 1000)), "_body": body}

    def _audit(self, sent, inbox=()):
        bodies = {m["messageId"]: m["_body"] for m in sent}

        def lf(name, limit=200):
            return list(sent) if name == "Sent" else list(inbox)
        with mock.patch.object(z, "list_folder", lf), \
                mock.patch.object(z, "content", lambda fid, mid: bodies.get(mid, "")):
            rep = run_audit(self.cfg, run_day.make_fetch_sent(self.cfg), run_day.make_fetch_events(self.cfg),
                            MON_10 + dt.timedelta(hours=1))
        os.environ.pop("SENDGUARD_READONLY", None)
        return rep

    def test_one_sent_email_to_info_trips_pause(self):
        rep = self._audit([self._sent("info@example.com", pitch("Example team").replace("\n", "<br>"))])
        self.assertTrue(rep["tripped"])
        self.assertTrue(guardlib.email_gate().pause.is_paused())

    def test_clean_sent_email_does_not_trip(self):
        rep = self._audit([self._sent("adam@example.com", pitch().replace("\n", "<br>"))])
        self.assertFalse(rep["tripped"], rep)

    def test_zoho_sent_date_in_gmt_shift_does_not_trip(self):
        """Nov 30 9:08 AM ET false pause: Zoho's sentDateInGMT was +8h (17:08 ET); receivedTime is the truth."""
        m = self._sent("adam@example.com", pitch().replace("\n", "<br>"), minutes=8)  # 10:08 ET
        real = dt.datetime(2026, 11, 30, 9, 8, 35, tzinfo=ET)
        m["receivedTime"] = str(int(real.timestamp() * 1000) + 552)
        m["sentDateInGMT"] = str(int((real + dt.timedelta(hours=8)).timestamp() * 1000))
        with mock.patch.object(lib, "now_et", lambda: real + dt.timedelta(seconds=2)):
            self.assertEqual(run_day._msg_time(m).strftime("%H:%M"), "09:08")
            rep = self._audit([m])
        self.assertEqual(rep["checked"], 1)
        self.assertFalse(rep["tripped"], rep)
        self.assertFalse(guardlib.email_gate().pause.is_paused())

    def test_future_sent_date_without_received_time_is_not_trusted(self):
        m = {"sentDateInGMT": str(int((MON_10 + dt.timedelta(hours=8)).timestamp() * 1000))}
        self.assertIsNone(run_day._msg_time(m, MON_10))

    def test_mails_before_cutoff_are_ignored(self):
        old = self._sent("info@example.com", "no footer")
        old["sentDateInGMT"] = str(int(dt.datetime(2026, 11, 27, 11, 27, tzinfo=ET).timestamp() * 1000))
        rep = self._audit([old])
        self.assertFalse(rep["tripped"])
        self.assertEqual(rep["checked"], 0)

    def test_three_bounces_trip_one_does_not(self):
        def bounce(k):
            t = MON_10 + dt.timedelta(minutes=k)
            return {"fromAddress": "mailer-daemon@zoho.com", "subject": "Undelivered Mail Returned to Sender",
                    "receivedTime": str(int(t.timestamp() * 1000))}
        rep = self._audit([], [bounce(1)])
        self.assertFalse(rep["tripped"])
        fresh_state()
        rep = self._audit([], [bounce(1), bounce(2), bounce(3)])
        self.assertTrue(rep["tripped"])

    def test_status_file_has_no_addresses(self):
        self._audit([self._sent("info@example.com", "Hi, no footer here")])
        out = Path(TMP) / "status.json"
        doc = guardlib.write_combined_status(out)
        self.assertNotIn("@", out.read_text())
        self.assertIn(doc["state"], {"tripped", "paused", "warn", "not_run", "ok"})
        self.assertIn("social", doc)


    def test_purpose_for_sent_infers_followup_from_reply_markers(self):
        self.assertEqual(run_day.purpose_for_sent({"purpose": "outreach_final"}, "Re: hi", ""), "outreach_final")
        self.assertEqual(run_day.purpose_for_sent(None, "A founding sponsor slot", pitch()), "outreach_first")
        self.assertEqual(run_day.purpose_for_sent(None, "Re: A founding sponsor slot", pitch()), "outreach_followup")
        self.assertEqual(run_day.purpose_for_sent(None, "FWD: A founding sponsor slot", pitch()), "outreach_followup")
        quoted = pitch() + "\nOn Fri, Nov 20, 2026 at 4:06 AM Brandon at SkillMaxx <skillmaxx@gilventures.ai> wrote:\n"
        self.assertEqual(run_day.purpose_for_sent(None, "A founding sponsor slot", quoted), "outreach_followup")

    def test_sent_reply_with_quoted_thread_does_not_trip_without_purpose_row(self):
        """Dec 1 Mac false pause: box sent an in-thread follow-up; Mac purposes.jsonl was empty,
        so the auditor defaulted to outreach_first and tripped on Zoho's quoted thread."""
        body = pitch() + "\nOn Fri, Nov 20, 2026 at 4:06 AM Brandon at SkillMaxx <skillmaxx@gilventures.ai> wrote:\nHi Kinde team,"
        m = self._sent("andre@example.com", body.replace("\n", "<br>"), subject="Re: auth setup is where our agent installs stall")
        rep = self._audit([m])
        self.assertEqual(rep["checked"], 1)
        self.assertFalse(rep["tripped"], rep)
        self.assertFalse(guardlib.email_gate().pause.is_paused())


class ManualReplyAuditTests(unittest.TestCase):
    """Dec 10 2026: Brandon's manual Re: to Joel Griffith (no sent_ledger/purposes row) tripped the pause as a
    cold outreach_first (duplicate_send, outside_window, quoted_text). Unlogged threaded replies are human."""
    JOEL = "joel@example.com"
    SUBJ = "browser automation for agents, in front of people installing agent tools"
    COLD = MON_10                                        # Mon Nov 30 10:00 ET, the logged cold email
    EARLY = dt.datetime(2026, 12, 1, 8, 18, tzinfo=ET)    # Tue 8:18 AM ET, outside 9-5
    LATE = dt.datetime(2026, 12, 1, 20, 5, tzinfo=ET)     # Tue 8:05 PM ET, outside 9-5
    QUOTE = "\nOn Mon, Nov 30, 2026 at 10:00 AM Brandon at SkillMaxx <skillmaxx@gilventures.ai> wrote:\n> Hi Joel,"

    def setUp(self):
        fresh_state()
        self.cfg = guardlib.email_config(inject_postal=False)
        self.sd = self.cfg.state_dir

    def _msg(self, mid, when, subject, body, to=None, **extra):
        m = {"messageId": mid, "folderId": "f", "toAddress": to or self.JOEL, "subject": subject,
             "sentDateInGMT": str(int(when.timestamp() * 1000)), "receivedTime": str(int(when.timestamp() * 1000)),
             "_body": body}
        m.update(extra)
        return m

    def _log(self, mid, when, purpose, subject=None, to=None, ledger=True, purposes_row=True):
        """What zoho_mail.send + the gate write for an automated send: a purposes.jsonl row and a ledger row."""
        from sendguard.ledger import Ledger
        from sendguard.rules import addr_of, norm_subject, sha
        to = to or self.JOEL
        subject = subject or self.SUBJ
        self.sd.mkdir(parents=True, exist_ok=True)
        if purposes_row:
            with open(self.sd / "purposes.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({"mid": mid, "to": sha(addr_of(to)), "subj": sha(norm_subject(subject)),
                                    "purpose": purpose, "approved": False}) + "\n")
        if ledger:
            Ledger(self.sd).record({"to": to, "subject": subject, "purpose": purpose}, now=when)

    def _audit(self, sent, now=None):
        bodies = {m["messageId"]: m["_body"] for m in sent}
        with mock.patch.object(z, "list_folder", lambda name, limit=200: list(sent) if name == "Sent" else []), \
                mock.patch.object(z, "content", lambda fid, mid: bodies.get(mid, "")):
            rep = run_audit(self.cfg, run_day.make_fetch_sent(self.cfg), run_day.make_fetch_events(self.cfg),
                            now or self.LATE + dt.timedelta(hours=1))
        os.environ.pop("SENDGUARD_READONLY", None)
        return rep

    def _cold(self):
        self._log("cold1", self.COLD, "outreach_first")
        return self._msg("cold1", self.COLD, self.SUBJ, pitch("Joel").replace("\n", "<br>"))

    def test_unlogged_manual_reply_outside_window_with_quote_is_not_a_violation(self):
        reply = self._msg("manual1", self.EARLY, "Re: " + self.SUBJ, ("Love it, thanks!" + self.QUOTE).replace("\n", "<br>"))
        rep = self._audit([self._cold(), reply])
        self.assertEqual(rep["checked"], 2)
        self.assertEqual(rep["manual_replies_skipped"], 1)
        self.assertEqual(rep["violations"], [], rep)
        self.assertFalse(rep["tripped"], rep)
        self.assertFalse(guardlib.email_gate().pause.is_paused())

    def test_manual_reply_markers_are_case_insensitive_and_include_fwd_and_headers(self):
        for i, subj in enumerate(["RE: " + self.SUBJ, "re: " + self.SUBJ, "Fwd: " + self.SUBJ, "FW: " + self.SUBJ]):
            fresh_state()
            reply = self._msg(f"m{i}", self.EARLY, subj, ("ok" + self.QUOTE).replace("\n", "<br>"))
            rep = self._audit([self._cold(), reply])
            self.assertFalse(rep["tripped"], (subj, rep))
        fresh_state()
        hdr = self._msg("mh", self.EARLY, self.SUBJ, ("ok" + self.QUOTE).replace("\n", "<br>"), inReplyTo="<abc@zoho>")
        rep = self._audit([self._cold(), hdr])
        self.assertFalse(rep["tripped"], rep)
        self.assertEqual(rep["manual_replies_skipped"], 1)

    def test_manual_reply_does_not_count_toward_cap_or_never_twice_keys(self):
        reply = self._msg("manual1", self.EARLY, "Re: " + self.SUBJ, "ok".replace("\n", "<br>"))
        self._audit([self._cold(), reply])
        st = json.loads((self.sd / "auditor_state.json").read_text())
        self.assertNotIn("2026-12-01", st["day_counts"])
        self.assertIn("manual1", st["audited_ids"])

    def test_unlogged_non_reply_cold_email_still_violates(self):
        rogue = self._msg("rogue1", self.EARLY, self.SUBJ, pitch("Joel").replace("\n", "<br>"))
        rep = self._audit([self._cold(), rogue])
        self.assertEqual(rep["manual_replies_skipped"], 0)
        self.assertTrue(rep["tripped"], rep)
        codes = {c for v in rep["violations"] for c in v["problems"]}
        self.assertTrue({"outside_window", "duplicate_send"} <= codes, codes)
        self.assertTrue(guardlib.email_gate().pause.is_paused())

    def test_unlogged_non_reply_with_quoted_text_still_violates(self):
        rogue = self._msg("rogue2", self.EARLY, "A founding sponsor slot", (pitch("Joel") + self.QUOTE).replace("\n", "<br>"),
                          to="other@example.com")
        rep = self._audit([rogue])
        self.assertTrue(rep["tripped"], rep)
        # run_day infers a follow-up from the quote, so quoted_text is allowed; the window rule is not
        self.assertIn("outside_window", {c for v in rep["violations"] for c in v["problems"]})

    def test_logged_automated_cold_email_is_still_audited(self):
        self._log("auto1", self.LATE, "outreach_first", to="adam@example.com", subject="A founding sponsor slot")
        m = self._msg("auto1", self.LATE, "A founding sponsor slot", pitch("Adam").replace("\n", "<br>"), to="adam@example.com")
        rep = self._audit([m])
        self.assertEqual(rep["manual_replies_skipped"], 0)
        self.assertTrue(rep["tripped"], rep)
        self.assertIn("outside_window", rep["violations"][0]["problems"])

    def test_logged_automated_reply_is_still_audited_not_skipped(self):
        """An automated in-thread follow-up (has a Re: subject) with a purposes row is audited, never skipped."""
        self._log("fu1", self.LATE, "outreach_followup", subject="Re: " + self.SUBJ)
        m = self._msg("fu1", self.LATE, "Re: " + self.SUBJ, (pitch("Joel") + self.QUOTE).replace("\n", "<br>"))
        rep = self._audit([self._cold(), m])
        self.assertEqual(rep["manual_replies_skipped"], 0)
        self.assertTrue(rep["tripped"], rep)
        codes = {c for v in rep["violations"] for c in v["problems"]}
        self.assertIn("outside_window", codes)
        self.assertNotIn("quoted_text", codes)  # outreach_followup may carry thread quotes

    def test_reply_recorded_only_in_the_ledger_is_still_audited(self):
        """mid mismatch (no purposes row) but the gate's sent_ledger row is there: it is ours, so audit it."""
        self._log("zz", self.LATE, "outreach_followup", subject="Re: " + self.SUBJ, purposes_row=False)
        m = self._msg("different-mid", self.LATE, "Re: " + self.SUBJ, pitch("Joel").replace("\n", "<br>"))
        rep = self._audit([self._cold(), m])
        self.assertEqual(rep["manual_replies_skipped"], 0)
        self.assertIn("outside_window", {c for v in rep["violations"] for c in v["problems"]})

    def test_bounces_still_trip_when_a_manual_reply_is_present(self):
        reply = self._msg("manual1", self.EARLY, "Re: " + self.SUBJ, "ok")

        def bounce(k):
            t = self.LATE + dt.timedelta(minutes=k)
            return {"fromAddress": "mailer-daemon@zoho.com", "subject": "Undelivered Mail Returned to Sender",
                    "receivedTime": str(int(t.timestamp() * 1000))}

        def lf(name, limit=200):
            return [reply] if name == "Sent" else [bounce(1), bounce(2), bounce(3)]
        with mock.patch.object(z, "list_folder", lf), mock.patch.object(z, "content", lambda fid, mid: ""):
            rep = run_audit(self.cfg, run_day.make_fetch_sent(self.cfg), run_day.make_fetch_events(self.cfg),
                            self.LATE + dt.timedelta(hours=1))
        os.environ.pop("SENDGUARD_READONLY", None)
        self.assertTrue(rep["tripped"], rep)

    def test_callers_without_logged_flag_are_unchanged(self):
        """Direct run_audit callers (no logged key) keep the old behaviour: nothing is skipped."""
        def fs(since):
            return [{"id": "x1", "sent_at": self.EARLY.isoformat(), "purpose": "outreach_first", "to": "adam@example.com",
                     "subject": "Re: hi", "body": pitch("Adam") + self.QUOTE}]
        rep = run_audit(self.cfg, fs, None, self.LATE)
        os.environ.pop("SENDGUARD_READONLY", None)
        self.assertEqual(rep["manual_replies_skipped"], 0)
        self.assertTrue(rep["tripped"], rep)


class PacingAndLockTests(unittest.TestCase):
    def setUp(self):
        fresh_state()

    def test_refuses_under_minimum_gap(self):
        ok, why = run_day.pacing_check(MON_10, {"last_sent_at": (MON_10 - dt.timedelta(minutes=5)).isoformat()}, None)
        self.assertFalse(ok)
        self.assertIn("too soon", why)
        ok, _ = run_day.pacing_check(MON_10, {}, MON_10 - dt.timedelta(minutes=9))  # from results files
        self.assertFalse(ok)
        ok, _ = run_day.pacing_check(MON_10, {"last_attempt_at": (MON_10 - dt.timedelta(minutes=3)).isoformat()}, None)
        self.assertFalse(ok)
        # 90s slack: a 15-minute LaunchAgent wake a few seconds after send completion is allowed
        # when the picked gap was 15 minutes.
        last = MON_10 - dt.timedelta(minutes=15, seconds=12)
        nnb = last + dt.timedelta(minutes=15)
        ok, why = run_day.pacing_check(MON_10, {"last_sent_at": last.isoformat(), "next_not_before": nnb.isoformat()}, None)
        self.assertTrue(ok, why)
        # A 20-minute picked gap still holds the +15 wake.
        nnb20 = last + dt.timedelta(minutes=20)
        ok, why = run_day.pacing_check(MON_10, {"last_sent_at": last.isoformat(), "next_not_before": nnb20.isoformat()}, None)
        self.assertFalse(ok)
        self.assertIn("15-25", why)

    def test_random_gap_respected_then_ok(self):
        p = {"last_sent_at": (MON_10 - dt.timedelta(minutes=25)).isoformat(),
             "next_not_before": (MON_10 + dt.timedelta(minutes=10)).isoformat()}
        self.assertFalse(run_day.pacing_check(MON_10, p, None)[0])
        self.assertTrue(run_day.pacing_check(MON_10 + dt.timedelta(minutes=11), p, None)[0])

    def test_nov27_results_shape_is_read(self):
        d = Path(TMP) / "sent"
        d.mkdir(exist_ok=True)
        (d / "2026-11-30-email-results.json").write_text(json.dumps(
            {"sent": [{"sent_at": "2026-11-30 09:41:07 ET", "http": 200}, {"sent_at": "2026-11-30 09:52:47 ET", "http": 200}]}))
        last = run_day.last_send_from_results(d, dt.date(2026, 11, 30))
        self.assertEqual(last.strftime("%H:%M"), "09:52")

    def test_lock_writes_pid_and_refuses_second(self):
        fh, note = run_day.acquire_lock(None, MON_10)
        self.assertIsNotNone(fh)
        info = json.loads(Path(os.environ["SKILLMAXX_OUTREACH_LOCK"]).read_text())
        self.assertEqual(info["pid"], os.getpid())
        fh2, why = run_day.acquire_lock(None, MON_10 + dt.timedelta(minutes=2))
        self.assertIsNone(fh2)
        self.assertIn("locked by pid", why)
        fh3, why = run_day.acquire_lock(None, MON_10 + dt.timedelta(minutes=45))
        self.assertIsNone(fh3)
        self.assertIn("STALE LOCK", why)
        run_day.release_lock(fh)
        self.assertEqual(Path(os.environ["SKILLMAXX_OUTREACH_LOCK"]).read_text(), "")

    def test_dead_holder_lock_file_is_reported_and_taken(self):
        Path(os.environ["SKILLMAXX_OUTREACH_LOCK"]).write_text(json.dumps({"pid": 999999, "started_et": "2026-11-27T11:30:00-05:00"}))
        fh, note = run_day.acquire_lock(None, MON_10)
        self.assertIsNotNone(fh)
        self.assertIn("999999", note)
        run_day.release_lock(fh)


class OneSendPerRunTests(unittest.TestCase):
    """End to end through run_day.main with a fake Zoho HTTP layer and a fake clock."""

    def setUp(self):
        fresh_state()
        self.sent_dir = Path(tempfile.mkdtemp(dir=TMP))
        self.jobs = [
            ["Decagon", "sales@example.com", "A founding sponsor slot for Decagon on SkillMaxx", "Decagon team", "AI support agents."],
            ["Restate", "info@example.com", "A founding sponsor slot for Restate on SkillMaxx", "Restate team", "Durable execution."],
            ["AgentOps", "adam@example.com", "A founding sponsor slot for AgentOps on SkillMaxx", "Adam", "Agent observability."],
            ["PartnerCo", "partnerships@example.org", "A founding sponsor slot for PartnerCo on SkillMaxx", "PartnerCo team", "Agent tooling."],
            ["Morphik", "adi@example.net", "A founding sponsor slot for Morphik on SkillMaxx", "Adi", "Multimodal RAG."],
        ]
        self.clock = [MON_10]
        self.fake = FakeZoho()
        self.sender = Path(tempfile.mkdtemp(dir=TMP)) / "SENDER"
        self.sender.write_text("box\n")
        self.repo_status = self.sender.parent / "status.json"
        self.patches = [
            mock.patch.object(run_day, "SENT_DIR", self.sent_dir),
            mock.patch.object(run_day, "REPO_SENT_DIR", self.sent_dir),
            mock.patch.object(run_day, "SENDER_FILE", self.sender),
            mock.patch.object(run_day, "REPO_STATUS", self.repo_status),
            mock.patch.dict(os.environ, {"SKILLMAXX_OUTREACH_HOST": "box"}),
            mock.patch.object(run_day, "PIPELINE", Path(TMP) / "no-pipeline.csv"),
            mock.patch.object(run_day, "load_queue", lambda day: (Path(TMP), self.jobs, [])),
            mock.patch.object(lib, "now_et", lambda: self.clock[0]),
            mock.patch.object(lib, "sleep_seconds", lambda: 20 * 60),
            mock.patch.object(z, "call", self.fake),
            mock.patch.object(z, "list_folder", lambda name, limit=200: []),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def run_once(self):
        return run_day.main(["--date", "2026-11-30", "--no-tick"])

    def test_one_send_per_run_and_minimum_gap_floor(self):
        self.run_once()
        self.assertEqual(len(self.fake.posts), 1, "first run sends exactly one")
        res = json.loads((self.sent_dir / "2026-11-30-email-results.json").read_text())
        self.assertEqual([r["company"] for r in res["sent"]], ["AgentOps"])
        # The executor restarts 6 minutes later (the Nov 27 failure): nothing goes out.
        self.clock[0] = MON_10 + dt.timedelta(minutes=6)
        self.run_once()
        self.assertEqual(len(self.fake.posts), 1, "restart inside the minimum gap must not send")
        # Later wakes: the other named contact first, then the partnerships@ inbox (Brandon, Nov 30).
        for k, n in ((30, 2), (60, 3), (90, 3)):
            self.clock[0] = MON_10 + dt.timedelta(minutes=k)
            self.run_once()
            self.assertEqual(len(self.fake.posts), n)
        res = json.loads((self.sent_dir / "2026-11-30-email-results.json").read_text())
        self.assertEqual([r["company"] for r in res["sent"]], ["AgentOps", "Morphik", "PartnerCo"])
        self.assertEqual({r["company"] for r in res["needs_named_contact"]}, {"Decagon", "Restate"})
        self.assertEqual(res["stopped"], "queue empty")

    # ---- box and Mac can't both send (2026-11-30) ----
    def test_mac_holds_when_box_is_sender_of_record(self):
        os.environ["SKILLMAXX_OUTREACH_HOST"] = "mac"
        self.run_once()
        self.assertEqual(self.fake.posts, [])
        res = json.loads((self.sent_dir / "2026-11-30-email-results.json").read_text())
        self.assertIn("not the sender of record", res["runs"][-1]["result"])

    def test_missing_sender_file_holds_everyone(self):
        self.sender.unlink()
        self.run_once()
        self.assertEqual(self.fake.posts, [])

    def test_mac_counts_box_sends_and_box_pause(self):
        # The box sent AgentOps at 10:00 (committed results); the Mac takes over at 10:10.
        self.run_once()
        self.assertEqual(len(self.fake.posts), 1)
        repo_dir = self.sent_dir
        mac_dir = Path(tempfile.mkdtemp(dir=TMP))
        self.sender.write_text("mac\n")
        os.environ["SKILLMAXX_OUTREACH_HOST"] = "mac"
        with mock.patch.object(run_day, "SENT_DIR", mac_dir), \
                mock.patch.object(run_day, "PACING_PATH", Path(tempfile.mkdtemp(dir=TMP)) / "mac_pacing.json"):
            self.clock[0] = MON_10 + dt.timedelta(minutes=10)
            self.run_once()
            self.assertEqual(len(self.fake.posts), 1, "Mac must honor the box's send 10 minutes ago")
            # The box's committed status says paused: the Mac holds too.
            self.repo_status.write_text(json.dumps({"paused": True, "sender_host": "box"}))
            self.clock[0] = MON_10 + dt.timedelta(minutes=70)
            self.run_once()
            self.assertEqual(len(self.fake.posts), 1, "box pause holds the Mac")
            self.repo_status.write_text(json.dumps({"paused": False, "sender_host": "box"}))
            self.run_once()
            self.assertEqual(len(self.fake.posts), 2)
            mac = json.loads((mac_dir / "2026-11-30-email-results.json").read_text())
            self.assertEqual([r["company"] for r in mac["sent"]], ["AgentOps", "Morphik"], "never AgentOps twice")
            self.assertTrue(mac["sent"][0].get("from_repo"))
        self.assertTrue((repo_dir / "2026-11-30-email-results.json").is_file())

    def test_own_committed_pause_does_not_block_own_host(self):
        self.repo_status.write_text(json.dumps({"paused": True, "sender_host": "box"}))
        self.assertEqual(run_day.sender_hold("box"), "")
        self.sender.write_text("mac\n")
        self.assertIn("PAUSED", run_day.sender_hold("mac"))

    def test_outside_window_sends_nothing(self):
        self.clock[0] = dt.datetime(2026, 11, 30, 17, 5, tzinfo=ET)
        self.run_once()
        self.clock[0] = dt.datetime(2026, 11, 28, 11, 0, tzinfo=ET)  # Saturday
        self.run_once()
        self.assertEqual(self.fake.posts, [])

    def test_pause_stops_the_run(self):
        guardlib.email_gate().pause.trip("test", source="auto")
        self.run_once()
        self.assertEqual(self.fake.posts, [])

    def test_held_lock_sends_nothing(self):
        fh = open(os.environ["SKILLMAXX_OUTREACH_LOCK"], "a+")
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            self.run_once()
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            fh.close()
        self.assertEqual(self.fake.posts, [])

    def test_dry_run_never_posts(self):
        run_day.main(["--date", "2026-11-30", "--dry-run"])
        self.assertEqual(self.fake.posts, [])


class MacStatusTests(unittest.TestCase):
    def test_mac_outreach_status_wins_when_newer_and_pauses_stay_visible(self):
        import send_guard_mac as mac
        box = {"name": "SkillMaxx sponsor email", "state": "ok", "paused": False, "updated_et": "2026-11-30 09:00:00"}
        macst = {"name": "SkillMaxx sponsor email", "state": "ok", "paused": False, "updated_et": "2026-11-30 11:00:00"}
        self.assertEqual(mac.pick_status(box, {}), box)
        self.assertEqual(mac.pick_status(box, macst)["source"], "mac outreach")
        self.assertEqual(mac.pick_status(dict(box, updated_et="2026-11-30 12:00:00"), macst)["source"], "box")
        d = mac.pick_status(dict(box, paused=True, pause_reason="x"), macst)
        self.assertTrue(d["paused"]); self.assertEqual(d["state"], "paused")
        la = Path(tempfile.mkdtemp(dir=TMP))
        self.assertNotIn(mac.OUTREACH_LABEL, mac.mac_jobs(la))
        (la / f"{mac.OUTREACH_LABEL}.plist").write_text("x")
        self.assertIn(mac.OUTREACH_LABEL, mac.mac_jobs(la))

    def test_mac_selftest_and_merge_counts_only(self):
        import send_guard_mac as mac
        fresh_state()
        st = Path(TMP) / "mac-state"
        on = mac.mac_selftest(st, MON_10, launchctl_runner=lambda: "PID\tStatus\tLabel\n123\t0\tcom.gilventures.skillmaxx.nightly\n")
        self.assertEqual(on["email"]["problems"], [])
        box = guardlib.combined_status(MON_10)
        doc = mac.merge(box, on, MON_10)
        self.assertNotIn("@", json.dumps(doc))
        self.assertEqual(doc["state"], "ok")
        st2 = Path(TMP) / "mac-state2"
        off = mac.mac_selftest(st2, MON_10, launchctl_runner=lambda: "PID\tStatus\tLabel\n")
        doc = mac.merge(box, off, MON_10)
        self.assertEqual(doc["state"], "warn")
        self.assertIn("should be on but is off", doc["line"])
        self.assertFalse(guardlib.email_gate().pause.is_paused())  # the Mac never touches the box pause

    def test_hq_file_follows_the_live_guard_not_a_stale_status(self):
        """HQ must show ok once PAUSED is gone, and tripped again if it comes back, with no auditor/work changes."""
        import send_guard_mac as mac
        fresh_state()
        hq = Path(tempfile.mkdtemp(dir=TMP))
        stale = hq / "outreach-status.json"
        stale.write_text(json.dumps({"name": "SkillMaxx sponsor email", "state": "tripped", "paused": True,
                                     "paused_by": "auto", "pause_reason": "old", "updated_et": "2026-12-02 15:30:03"}))
        args = ["--box-status", str(hq / "box.json"), "--mac-outreach-status", str(stale),
                "--live-guard-state", os.environ["SKILLMAXX_GUARD_STATE"], "--skip-selftest",
                "--out", str(hq / "send-guard.json"), "--state", str(hq / "state")]
        auditor = Path(os.environ["SKILLMAXX_GUARD_STATE"]) / "email" / "auditor_state.json"
        before = auditor.read_bytes() if auditor.exists() else None
        self.assertEqual(mac.main(args), 0)
        doc = json.loads((hq / "send-guard.json").read_text())
        self.assertNotEqual(doc["state"], "tripped"); self.assertFalse(doc["paused"])
        self.assertEqual(doc["source"], "mac outreach")
        guardlib.email_gate().pause.trip("test trip")
        mac.main(args)
        again = json.loads((hq / "send-guard.json").read_text())
        self.assertTrue(again["paused"]); self.assertEqual(again["state"], "tripped")
        self.assertEqual(auditor.read_bytes() if auditor.exists() else None, before)

    def test_run_day_mirrors_hq_status_on_a_queue_empty_run(self):
        fresh_state()
        hq = Path(tempfile.mkdtemp(dir=TMP))
        sent = Path(tempfile.mkdtemp(dir=TMP))
        with mock.patch.dict(os.environ, {"SKILLMAXX_HQ_MIRROR": "1", "SKILLMAXX_HQ_DIR": str(hq)}), \
                mock.patch.object(run_day, "SENT_DIR", sent), mock.patch.object(run_day, "REPO_SENT_DIR", sent), \
                mock.patch.object(run_day, "load_queue", lambda day: (Path(TMP), [], [])), \
                mock.patch.object(run_day, "PIPELINE", Path(TMP) / "no-pipeline.csv"), \
                mock.patch.object(lib, "now_et", lambda: MON_10):
            run_day.main(["--date", "2026-11-30", "--no-tick"])
        self.assertTrue((hq / "send-guard.json").is_file())
        self.assertNotIn("@", (hq / "send-guard.json").read_text())


class IntakeDigestTests(unittest.TestCase):
    """The Mac daily intake digest: GET only, no deletes, no addresses, listing forms are digest-only."""

    def fake_opener(self, seen):
        recs = [
            {"id": "smx_" + "a" * 20, "kind": "skill", "receivedAt": "2026-12-02T10:09:00.000Z", "page": "/submit/",
             "fields": {"name": "govisit-search-places", "source_url": "https://github.com/govisit/skills/x", "email": "dev@example.com"}},
            {"id": "smx_" + "b" * 20, "kind": "sponsor-inquiry", "receivedAt": "2026-12-02T11:00:00.000Z", "page": "/advertise/",
             "fields": {"email": "ceo@example.com", "ad_type": "Featured slot ($29 for 1 month founding)", "company": "Acme"}},
        ]

        class R:
            def __init__(self, body): self.body = body
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return self.body

        def opener(req, timeout=0):
            seen.append((req.get_method(), req.full_url))
            return R(json.dumps({"ok": True, "received": False, "submissions": recs}).encode())
        return opener

    def test_summary_get_only_no_addresses_and_state(self):
        import intake_digest as dg
        d = Path(tempfile.mkdtemp(dir=TMP))
        envf = d / "intake.env"; envf.write_text("INTAKE_READ_TOKEN=tok-not-real\n")
        calls = []
        out = d / "out"
        args = ["--env", str(envf), "--out-dir", str(out)]
        self.assertEqual(dg.main(args + ["--dry-run"], opener=self.fake_opener(calls), now=MON_10), 0)
        self.assertFalse(out.exists())                      # dry run writes nothing
        self.assertEqual(dg.main(args, opener=self.fake_opener(calls), now=MON_10), 0)
        self.assertTrue(all(m == "GET" and u.endswith("/inbox") for m, u in calls))  # never DELETE
        latest = json.loads((out / "latest.json").read_text())
        self.assertEqual((latest["pending_total"], latest["pending_digest_only"], latest["new_since_last_digest"]), (2, 1, 2))
        self.assertEqual(latest["by_kind"], {"skill": 1, "sponsor-inquiry": 1})
        blob = (out / "latest.json").read_text() + (out / "2026-11-30.md").read_text()
        self.assertNotIn("@", blob); self.assertNotIn("tok-not-real", blob)
        self.assertEqual(dg.main(args, opener=self.fake_opener(calls), now=MON_10), 0)  # second run: nothing new
        self.assertEqual(json.loads((out / "latest.json").read_text())["new_since_last_digest"], 0)

    def test_unreadable_worker_is_reported_not_raised(self):
        import intake_digest as dg
        d = Path(tempfile.mkdtemp(dir=TMP))
        self.assertEqual(dg.main(["--env", str(d / "none.env"), "--out-dir", str(d / "o")], now=MON_10), 2)
        self.assertFalse(json.loads((d / "o" / "latest.json").read_text())["ok"])

    def test_launchagent_template_is_daily_8am_and_readonly(self):
        import plistlib
        t = (Path(__file__).resolve().parent.parent / "scripts" / "com.gilventures.skillmaxx.intake-digest.plist.template").read_text()
        pl = plistlib.loads(t.replace("__HOME__", "/Users/x").encode())
        self.assertEqual(pl["Label"], "com.gilventures.skillmaxx.intake-digest")
        self.assertEqual(pl["StartCalendarInterval"], {"Hour": 8, "Minute": 0})
        for bad in ("SKILLMAXX_PRODUCTION", "SKILLMAXX_ALLOW_PUSH", "WEBHOOK", "DELETE"):
            self.assertNotIn(bad, t)



class ThreadReplyQueueTests(unittest.TestCase):
    """Explicit replies.json may continue a blocklisted thread; generic fu1 may not."""

    def setUp(self):
        fresh_state()
        self.sent_dir = Path(tempfile.mkdtemp(dir=TMP))
        self.qdir = Path(tempfile.mkdtemp(dir=TMP))
        self.clock = [dt.datetime(2026, 12, 7, 10, 0, tzinfo=ET)]
        self.fake = FakeZoho()
        self.sender = Path(tempfile.mkdtemp(dir=TMP)) / "SENDER"
        self.sender.write_text("mac\n")
        self.repo_status = self.sender.parent / "status.json"
        self.sent_mid = "1796137025817155000"
        sent_ts = int(dt.datetime(2026, 12, 1, 9, 57, tzinfo=ET).timestamp() * 1000)
        inbox_ts = int(dt.datetime(2026, 11, 19, 18, 44, tzinfo=ET).timestamp() * 1000)
        self.sent_msgs = [{
            "messageId": self.sent_mid,
            "folderId": "sent",
            "toAddress": "<andre@kinde.com>",
            "subject": "Re: auth setup is where our agent installs stall",
            "receivedTime": str(sent_ts),
        }]
        self.inbox_msgs = [{
            "messageId": "1795131856285158500",
            "folderId": "inbox",
            "fromAddress": "andre@kinde.com",
            "toAddress": "skillmaxx@gilventures.ai",
            "subject": "Re: auth setup is where our agent installs stall",
            "receivedTime": str(inbox_ts),
        }]
        (self.qdir / "kinde-pricing-reply.txt").write_text(
            "Hi Andre,\n\nYou asked about CPM and CPC, and I want to give you a clearer answer.\n"
        )
        self.reply_job = {
            "company": "Kinde",
            "to": "andre@kinde.com",
            "subject": "Re: auth setup is where our agent installs stall",
            "purpose": "outreach_final",
            "body_file": "kinde-pricing-reply.txt",
        }
        self.patches = [
            mock.patch.object(run_day, "SENT_DIR", self.sent_dir),
            mock.patch.object(run_day, "REPO_SENT_DIR", self.sent_dir),
            mock.patch.object(run_day, "SENDER_FILE", self.sender),
            mock.patch.object(run_day, "REPO_STATUS", self.repo_status),
            mock.patch.dict(os.environ, {"SKILLMAXX_OUTREACH_HOST": "mac"}),
            mock.patch.object(run_day, "PIPELINE", Path(TMP) / "no-pipeline.csv"),
            mock.patch.object(run_day, "load_queue", lambda day: (self.qdir, [], [])),
            mock.patch.object(run_day, "load_replies", lambda qdir: [self.reply_job]),
            mock.patch.object(lib, "now_et", lambda: self.clock[0]),
            mock.patch.object(z, "call", self.fake),
            mock.patch.object(z, "list_folder", self._list_folder),
            mock.patch.object(z, "content", lambda fid, mid: "Thanks for reaching out. Could you share CPM and CPC?"),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def _list_folder(self, name, limit=200):
        if name == "Sent":
            return list(self.sent_msgs)
        if name == "Inbox":
            return list(self.inbox_msgs)
        return []

    def run_once(self, day="2026-12-07"):
        return run_day.main(["--date", day, "--no-tick"])

    def test_blocklisted_thread_reply_sends_in_thread(self):
        self.run_once()
        self.assertEqual(len(self.fake.posts), 1)
        method, path, body = self.fake.posts[0]
        self.assertEqual(method, "POST")
        self.assertEqual(path, "/messages")
        self.assertNotEqual(body.get("action"), "reply")
        self.assertNotIn("action", body)
        self.assertEqual(body["toAddress"], "andre@kinde.com")
        self.assertEqual(body["subject"], "Re: auth setup is where our agent installs stall")
        self.assertIn("CPM and CPC", body["content"])
        self.assertIn('Reply "no thanks"', body["content"])
        self.assertIn("Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130", body["content"])
        res = json.loads((self.sent_dir / "2026-12-07-email-results.json").read_text())
        self.assertEqual(res["sent"][0]["purpose"], "outreach_final")
        self.assertEqual(res["sent"][0]["kind"], "reply")
        self.assertEqual(res["sent"][0]["company"], "Kinde")

    def test_generic_fu1_to_blocklisted_domain_is_still_skipped(self):
        self.patches[7].stop()
        load_rep = mock.patch.object(run_day, "load_replies", lambda qdir: [])
        load_rep.start()
        self.patches[7] = load_rep
        load_q = mock.patch.object(run_day, "load_queue", lambda day: (self.qdir, [], [["Kinde", "andre@kinde.com"]]))
        # replace load_queue patch (index 6)
        self.patches[6].stop()
        load_q.start()
        self.patches[6] = load_q
        self.run_once()
        self.assertEqual(self.fake.posts, [])
        res = json.loads((self.sent_dir / "2026-12-07-email-results.json").read_text())
        self.assertEqual(res["skipped"][0]["reason"], "blocklisted inbound thread")
        self.assertEqual(res["skipped"][0]["kind"], "fu1")

    def test_thread_reply_without_sent_thread_is_skipped(self):
        self.sent_msgs = []
        self.run_once()
        self.assertEqual(self.fake.posts, [])
        res = json.loads((self.sent_dir / "2026-12-07-email-results.json").read_text())
        self.assertEqual(res["skipped"][0]["reason"], "no existing Sent thread to reply in")

    def test_opt_out_still_holds_a_thread_reply(self):
        with mock.patch.object(z, "content", lambda fid, mid: 'Please reply "no thanks" and take me off the list.'):
            self.run_once()
        self.assertEqual(self.fake.posts, [])
        res = json.loads((self.sent_dir / "2026-12-07-email-results.json").read_text())
        self.assertEqual(res["skipped"][0]["reason"], "opt-out / do-not-contact reply")

    def test_second_outreach_followup_same_subject_is_duplicate(self):
        """Why the Kinde pricing reply uses outreach_final, not a second outreach_followup."""
        body = lib.append_footer("Hi again, one nudge, then I'll leave you alone.\n")
        subj = "Re: auth setup is where our agent installs stall"
        gate = guardlib.email_gate()
        z.send("andre@kinde.com", subj, body, purpose="outreach_followup", gate=gate, now=self.clock[0])
        problems = z.check("andre@kinde.com", subj, body, purpose="outreach_followup",
                           gate=gate, now=self.clock[0] + dt.timedelta(minutes=30))
        self.assertIn("duplicate_send", problems)
        final_body = lib.append_footer(
            "Hi Andre,\n\nYou asked about CPM and CPC.\n\n"
            "On Thu, 19 Nov 2026 at 6:44 PM ET Andre Selton <andre@kinde.com> wrote:\n\n"
            "Could you please share CPM and CPC?\n"
        )
        self.assertEqual(
            z.check("andre@kinde.com", subj, final_body, purpose="outreach_final",
                    gate=gate, now=self.clock[0] + dt.timedelta(minutes=30)),
            [],
        )

    def test_committed_kinde_queue_passes_the_guard(self):
        qdir = Path(__file__).resolve().parent.parent / "outreach" / "queue-2026-12-07"
        jobs = run_day.load_replies(qdir)
        self.assertEqual(len(jobs), 1)
        item = jobs[0]
        self.assertEqual(item["to"], "andre@kinde.com")
        self.assertEqual(item["purpose"], "outreach_final")
        body = run_day.reply_letter(item, qdir)
        self.assertIn('Reply "no thanks"', body)
        self.assertIn("Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130", body)
        self.assertIn("https://buy.stripe.com/eVq5kDdDuaXO8oZ0YV8g001", body)
        self.assertIn("$29", body)
        self.assertIn("$49", body)
        self.assertIn("$19", body)
        self.assertIn("$15", body)
        self.assertIn("Andre Selton", body)
        self.assertIsNotNone(re.search(r"wrote:\s*$", body, re.M))
        # Published prices only — no ad-kit proposals.
        self.assertNotIn("$69", body)
        self.assertNotIn("$9 per", body)
        problems = z.check(item["to"], item["subject"], body, purpose=item["purpose"],
                           gate=guardlib.email_gate(), now=self.clock[0])
        self.assertEqual(problems, [])


# Exact Zoho separator from the Dec 31 2026 quoted_text pause, plus the inner wrote: line.
ZOHO_QUOTE_SEP = "---- On Tue, 08 Dec 2026 02:02:58 -0500 Alex hello@cookiesforai.app> wrote ----"
ZOHO_QUOTE_INNER = "On Wed, 2 Dec 2026 at 11:47, Alex <x> wrote:"
ZOHO_QUOTED_THREAD = "\n" + ZOHO_QUOTE_SEP + "\n" + ZOHO_QUOTE_INNER + "\nHi, earlier note from the recipient.\n"


class ZohoQuotedReplyTests(unittest.TestCase):
    """Dec 31 2026: Zoho action=reply appended the recipient's earlier emails after the pre-send check."""

    def setUp(self):
        fresh_state()
        self.approval = "Brandon: send this one-off reply, 12/31 8:45 AM"

    def test_quote_re_matches_zoho_separator_and_keeps_existing_patterns(self):
        from sendguard.rules import QUOTE_RE
        self.assertIsNotNone(QUOTE_RE.search(ZOHO_QUOTE_SEP))
        self.assertIsNotNone(QUOTE_RE.search("hello\n" + ZOHO_QUOTE_SEP + "\nmore"))
        self.assertIsNotNone(QUOTE_RE.search(ZOHO_QUOTE_INNER))
        self.assertIsNotNone(QUOTE_RE.search("On Fri, Nov 20, 2026 at 4:06 AM Brandon wrote:"))
        self.assertIsNotNone(QUOTE_RE.search("> quoted line"))
        self.assertIsNotNone(QUOTE_RE.search("----- Original Message -----"))
        self.assertIsNotNone(QUOTE_RE.search("From: Alex <alex@example.com>\nSent: Tuesday"))
        self.assertIsNone(QUOTE_RE.search(pitch()))
        self.assertIsNone(QUOTE_RE.search("Thanks, I wrote a short note about the directory."))

    def test_approved_oneoff_with_zoho_separator_is_quoted_text(self):
        body = pitch("Alex") + ZOHO_QUOTED_THREAD
        problems = z.check("alex@example.com", "Re: cookies", body, purpose="approved_oneoff",
                           approval=self.approval, now=MON_10)
        self.assertIn("quoted_text", problems)

    def test_existing_wrote_colon_still_blocks_approved_oneoff(self):
        body = pitch("Alex") + "\nOn Wed, 2 Dec 2026 at 11:47, Alex <alex@example.com> wrote:\nHi\n"
        problems = z.check("alex@example.com", "Re: cookies", body, purpose="approved_oneoff",
                           approval=self.approval, now=MON_10)
        self.assertIn("quoted_text", problems)

    def test_outreach_followup_may_still_carry_quoted_text(self):
        body = pitch("Alex") + ZOHO_QUOTED_THREAD
        problems = z.check("alex@example.com", "Re: A founding sponsor slot", body,
                           purpose="outreach_followup", now=MON_10)
        self.assertNotIn("quoted_text", problems)

    def test_threaded_reply_posts_new_message_without_action_reply(self):
        fake = FakeZoho()
        body = pitch("Alex")
        with mock.patch.object(z, "call", fake):
            st, _ = z.reply("mid-original", "alex@example.com", "Re: A founding sponsor slot", body,
                            purpose="approved_oneoff", approval=self.approval, now=MON_10)
        self.assertEqual(st, 200)
        self.assertEqual(len(fake.posts), 1)
        method, path, posted = fake.posts[0]
        self.assertEqual(method, "POST")
        self.assertEqual(path, "/messages")
        self.assertNotIn("action", posted)
        self.assertEqual(posted["content"], body)
        self.assertNotIn(ZOHO_QUOTE_SEP, posted["content"])

    def test_threaded_reply_with_zoho_separator_is_held_before_post(self):
        fake = FakeZoho()
        body = pitch("Alex") + ZOHO_QUOTED_THREAD
        with mock.patch.object(z, "call", fake):
            with self.assertRaises(Blocked) as ctx:
                z.reply("mid-original", "alex@example.com", "Re: A founding sponsor slot", body,
                        purpose="approved_oneoff", approval=self.approval, now=MON_10)
        self.assertIn("quoted_text", ctx.exception.problems)
        self.assertEqual(fake.posts, [])

    def test_action_reply_is_checked_as_if_zoho_will_append_quotes(self):
        problems = z.check("alex@example.com", "Re: A founding sponsor slot", pitch("Alex"),
                           purpose="approved_oneoff", approval=self.approval, now=MON_10,
                           reply_to_mid="mid-original", action="reply")
        self.assertIn("quoted_text", problems)
        self.assertIn("quoted_text", z.check(
            "alex@example.com", "Re: A founding sponsor slot", pitch("Alex"),
            purpose="auto_reply", intent="interested", inbound_text="How does a slot work?",
            now=MON_10, action="reply"))

    def test_raw_send_refuses_action_reply(self):
        with self.assertRaises(PermissionError):
            z._raw_send({"toAddress": "alex@example.com", "action": "reply"}, "mid-original", z._GATE_PASS)

    def test_auditor_trips_on_logged_approved_oneoff_with_zoho_separator(self):
        """If a quoted Zoho reply still lands in Sent, the auditor must pause on quoted_text."""
        from sendguard.auditor import run_audit
        cfg = guardlib.email_config(inject_postal=False)
        when = dt.datetime(2026, 12, 31, 8, 45, tzinfo=ET)
        sent = [{
            "id": "reply845",
            "sent_at": when.isoformat(),
            "purpose": "approved_oneoff",
            "to": "alex@example.com",
            "subject": "Re: A founding sponsor slot",
            "body": pitch("Alex") + ZOHO_QUOTED_THREAD,
            "approval": self.approval,
            "logged": True,
        }]
        rep = run_audit(cfg, lambda since: sent, lambda since: [], when + dt.timedelta(minutes=15))
        os.environ.pop("SENDGUARD_READONLY", None)
        self.assertTrue(rep["tripped"], rep)
        codes = {c for v in rep["violations"] for c in v["problems"]}
        self.assertIn("quoted_text", codes)


if __name__ == "__main__":
    unittest.main(verbosity=1)
