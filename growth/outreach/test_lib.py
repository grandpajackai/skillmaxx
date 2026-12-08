#!/usr/bin/env python3
"""Unit tests for outreach helpers. No network, no email."""
from __future__ import annotations

import datetime as dt
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts"))

import lib  # noqa: E402
import outreach_config  # noqa: E402


class PostalTests(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        self._old_cfg = os.environ.pop("SKILLMAXX_OUTREACH_CONFIG", None)

    def tearDown(self):
        if self._old is None:
            os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        else:
            os.environ["SKILLMAXX_POSTAL_ADDRESS"] = self._old
        if self._old_cfg is None:
            os.environ.pop("SKILLMAXX_OUTREACH_CONFIG", None)
        else:
            os.environ["SKILLMAXX_OUTREACH_CONFIG"] = self._old_cfg

    def test_committed_config_has_approved_address(self):
        os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        os.environ.pop("SKILLMAXX_OUTREACH_CONFIG", None)
        addr = outreach_config.postal_address()
        self.assertIn("66 W Flagler St #900", addr)
        self.assertIn("Miami, FL 33130", addr)
        self.assertEqual(outreach_config.require_postal_address(), addr)

    def test_footer_and_require(self):
        os.environ["SKILLMAXX_POSTAL_ADDRESS"] = "123 Example St, Springfield, IL 62701"
        footer = lib.can_spam_footer()
        self.assertIn('Reply "no thanks"', footer)
        self.assertIn("123 Example St, Springfield, IL 62701", footer)
        body = lib.append_footer("Hi team,\n\nPitch here.\n\nBrandon")
        self.assertIn("Pitch here.", body)
        self.assertIn("123 Example St", body)
        self.assertEqual(body.count('Reply "no thanks"'), 1)

    def test_empty_env_holds_send(self):
        os.environ["SKILLMAXX_POSTAL_ADDRESS"] = "   "
        self.assertEqual(outreach_config.postal_address(), "")
        with self.assertRaises(SystemExit):
            lib.can_spam_footer()


class CapAndWindowTests(unittest.TestCase):
    def test_cap_drops_to_20_after_recent_bounce(self):
        today = dt.date(2026, 11, 25)
        self.assertEqual(lib.daily_cap(today, [dt.date(2026, 11, 19)]), 20)
        self.assertEqual(lib.daily_cap(today, [dt.date(2026, 11, 13)]), 30)
        self.assertEqual(lib.daily_cap(today, []), 30)

    def test_window_weekdays_9_to_5_et(self):
        wed = dt.datetime(2026, 11, 25, 9, 0, tzinfo=lib.ET)
        self.assertTrue(lib.in_send_window(wed))
        self.assertTrue(lib.in_send_window(wed.replace(hour=16, minute=59)))
        self.assertFalse(lib.in_send_window(wed.replace(hour=17)))
        self.assertFalse(lib.in_send_window(wed.replace(hour=8, minute=59)))
        sat = dt.datetime(2026, 11, 28, 11, 0, tzinfo=lib.ET)
        self.assertFalse(lib.in_send_window(sat))

    def test_gap_range(self):
        gaps = {lib.sleep_seconds() for _ in range(80)}
        self.assertTrue(all(15 * 60 <= g <= 25 * 60 for g in gaps))
        self.assertGreater(max(gaps) - min(gaps), 0)


class PipelineGateTests(unittest.TestCase):
    def test_skip_followup_statuses(self):
        for status in ("Bounced", "opted-out", "declined-warm", "Replied", "do-not-contact"):
            reason = lib.should_skip_followup({"status": status, "company": "X"})
            self.assertIsNotNone(reason, status)
        self.assertIsNone(lib.should_skip_followup({"status": "Contacted", "company": "X"}))
        self.assertIsNone(lib.should_skip_followup(None))

    def test_opt_out_phrases_and_mark(self):
        self.assertTrue(lib.is_opt_out_text('Please reply "no thanks" wait no: no thanks, take me off the list.'))
        self.assertTrue(lib.is_opt_out_text("Unsubscribe."))
        self.assertFalse(lib.is_opt_out_text("Thanks, interesting — tell me more about the $19 slot."))
        row = lib.mark_opted_out({"company": "X", "status": "Contacted", "notes": "src", "next_follow_up": "2026-11-30"}, when=dt.date(2026, 11, 25))
        self.assertEqual(row["status"], "opted-out")
        self.assertEqual(row["next_follow_up"], "")
        self.assertIn("do not email again", row["notes"])


class ContactSourcingTests(unittest.TestCase):
    def test_blocked_shared_inboxes_only_means_needs_named_contact(self):
        picked = lib.select_published_contact([
            {"email": "hello@example.com", "source": "https://example.com"},
            {"email": "info@example.com", "source": "https://example.com/contact"},
            {"email": "sales@example.com", "source": "https://example.com"},
            {"email": "partners+noreply@example.com", "source": "https://example.com"},
            {"email": "noreply@example.com", "source": "https://example.com"},
        ])
        self.assertIsNone(picked)

    def test_partnerships_allowed_after_named(self):
        picked = lib.select_published_contact([
            {"email": "hello@example.com", "source": "https://example.com"},
            {"email": "partnerships@example.com", "source": "https://example.com/partners"},
        ])
        self.assertEqual(picked["email"], "partnerships@example.com")
        picked = lib.select_published_contact([
            {"email": "partnerships@example.com", "source": "https://example.com/partners"},
            {"email": "collaborations@example.com", "source": "https://example.com/c"},
            {"email": "adam@example.com", "source": "https://example.com/about"},
        ])
        self.assertEqual(picked["email"], "adam@example.com")

    def test_named_person_beats_shared_inbox(self):
        picked = lib.select_published_contact([
            {"email": "hello@example.com", "source": "https://example.com"},
            {"email": "adam@example.com", "source": "https://example.com/about"},
        ])
        self.assertEqual(picked["email"], "adam@example.com")

    def test_prefers_named_person_over_sales(self):
        picked = lib.select_published_contact([
            {"email": "sales@example.com", "source": "https://example.com"},
            {"email": "jane.doe@example.com", "source": "https://example.com/team", "role": "devrel"},
        ])
        self.assertEqual(picked["email"], "jane.doe@example.com")

    def test_never_invents(self):
        self.assertIsNone(lib.select_published_contact([]))
        self.assertIsNone(lib.select_published_contact([{"email": "", "source": "x"}]))


class AutoReplyGuardTests(unittest.TestCase):
    def test_skips_when_we_already_replied(self):
        self.assertTrue(lib.thread_already_has_our_reply([
            {"fromAddress": "prospect@brand.com"},
            {"fromAddress": "Brandon at SkillMaxx <skillmaxx@gilventures.ai>"},
        ]))
        self.assertFalse(lib.thread_already_has_our_reply([
            {"fromAddress": "prospect@brand.com"},
        ]))


class ZohoGuardTests(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)

    def tearDown(self):
        if self._old is None:
            os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        else:
            os.environ["SKILLMAXX_POSTAL_ADDRESS"] = self._old

    def test_zoho_send_refuses_when_unset(self):
        os.environ["SKILLMAXX_POSTAL_ADDRESS"] = ""
        import zoho_mail as z
        with self.assertRaises(SystemExit) as ctx:
            z.send("nobody@example.com", "subj", "body", purpose="outreach_first")
        self.assertIn("SKILLMAXX_POSTAL_ADDRESS is unset", str(ctx.exception))



class NewThreadFollowupTests(unittest.TestCase):
    """First follow-ups whose original subject has a $ price go out as a new thread."""

    def setUp(self):
        self._old = os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        self._old_cfg = os.environ.pop("SKILLMAXX_OUTREACH_CONFIG", None)

    def tearDown(self):
        if self._old is None:
            os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        else:
            os.environ["SKILLMAXX_POSTAL_ADDRESS"] = self._old
        if self._old_cfg is None:
            os.environ.pop("SKILLMAXX_OUTREACH_CONFIG", None)
        else:
            os.environ["SKILLMAXX_OUTREACH_CONFIG"] = self._old_cfg

    def test_job_helpers_and_rank_accept_dicts(self):
        import run_day
        listed = ["Sendbird", "partnerships@sendbird.com"]
        rec = {"company": "Dify", "to": "business@dify.ai", "subject": "following up", "new_thread": True,
               "purpose": "outreach_followup"}
        self.assertEqual(run_day.job_company(listed), "Sendbird")
        self.assertEqual(run_day.job_to(listed), "partnerships@sendbird.com")
        self.assertEqual(run_day.job_company(rec), "Dify")
        self.assertEqual(run_day.job_to(rec), "business@dify.ai")
        ranked = run_day.rank_jobs([listed, rec])
        self.assertEqual({run_day.job_company(x) for x in ranked}, {"Sendbird", "Dify"})

    def test_compose_new_thread_uses_fresh_subject_and_no_reply_mid(self):
        import run_day
        qdir = HERE / "queue-2026-12-08"
        job = {
            "company": "Dify",
            "to": "business@dify.ai",
            "subject": "following up, in front of people building agent workflows",
            "new_thread": True,
            "purpose": "outreach_followup",
        }
        subj, body, purpose, mid = run_day.compose_fu1(job, {"subject": "a $19 test", "messageId": "SHOULD-NOT-USE"}, qdir)
        self.assertEqual(subj, job["subject"])
        self.assertIsNone(mid)
        self.assertEqual(purpose, "outreach_followup")
        self.assertNotIn("$", subj)
        self.assertNotIn("Re:", subj)
        self.assertIn("skillmaxx.gilventures.ai/reports/week/", body)
        self.assertIn("66 W Flagler St #900", body)
        self.assertIn("Miami, FL 33130", body)
        self.assertIn("Gil Ventures LLC", body)
        self.assertIn("no thanks", body.lower())
        self.assertIn("Hi again, one nudge", body)

    def test_compose_legacy_fu_still_replies_in_thread(self):
        import run_day
        thread = {"subject": "coding agents in governed workspaces", "messageId": "mid-123"}
        subj, body, purpose, mid = run_day.compose_fu1(
            ["Coder", "ask@coder.com"], thread, HERE / "queue-2026-12-08")
        self.assertEqual(subj, "Re: coding agents in governed workspaces")
        self.assertEqual(mid, "mid-123")
        self.assertEqual(purpose, "outreach_followup")
        self.assertIn("66 W Flagler St #900", body)

    def test_priced_re_subject_still_trips_the_guard_new_subjects_do_not(self):
        import sys
        sys.path.insert(0, str(HERE.parent))
        from sendguard.rules import PRODUCT_CODE_RE
        priced = "Re: a $19 test in front of people building agent workflows"
        self.assertIsNotNone(PRODUCT_CODE_RE.search(priced))
        import json
        # Dec 7 evening: founder-only hygiene (skill outreach-list-hygiene-and-bounce-recovery,
        # Brandon 6:00 PM ET). All five new-thread follow-ups went to role inboxes and were dropped.
        fus = json.loads((HERE / "queue-2026-12-08" / "fu.json").read_text())
        wed_fus = json.loads((HERE / "queue-2026-12-09" / "fu.json").read_text())
        new_threads = [x for x in fus + wed_fus if isinstance(x, dict) and x.get("new_thread")]
        self.assertEqual(len(new_threads), 0)
        for x in new_threads:
            subj = x["subject"]
            self.assertLessEqual(len(subj), 90)
            self.assertIsNone(PRODUCT_CODE_RE.search(subj), subj)
            self.assertNotIn("$", subj)
            self.assertFalse(subj.lower().startswith("re:"))
            self.assertEqual(x.get("purpose"), "outreach_followup")
            self.assertIn("@", x["to"])





class ReleasedHeldFirstTouchTests(unittest.TestCase):
    """The Dec 7 held-email release: dict first-touches and the Tue/Wed queues."""

    def setUp(self):
        self._old = os.environ.get("SKILLMAXX_POSTAL_ADDRESS")
        os.environ["SKILLMAXX_POSTAL_ADDRESS"] = "Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130"

    def tearDown(self):
        if self._old is None:
            os.environ.pop("SKILLMAXX_POSTAL_ADDRESS", None)
        else:
            os.environ["SKILLMAXX_POSTAL_ADDRESS"] = self._old

    def test_compose_new_list_uses_template(self):
        import run_day
        job = ["Acme", "ada@acme.test", "a note about agent tools", "Ada",
               "Your MCP is already in the directory.", "https://acme.test"]
        subj, body, purpose, approval = run_day.compose_new(job, "Last night 1 of 2 installs passed.")
        self.assertEqual(subj, "a note about agent tools")
        self.assertEqual(purpose, "outreach_first")
        self.assertIsNone(approval)
        self.assertIn("Hi Ada", body)
        self.assertIn("Last night 1 of 2 installs passed.", body)
        self.assertIn("66 W Flagler St #900", body)
        self.assertIn("no thanks", body.lower())

    def test_compose_new_dict_keeps_held_body_and_approved_oneoff(self):
        import run_day
        approval = "Yes to sending the held emails, we should never hold, we need frequency and volume."
        body = (
            "Hi friends,\n\nI'm Brandon. Founding sponsors (the first 10) also get a written "
            "install deep-dive across all five agents — you can fact-check it; the results stay honest "
            "— plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.\n\n"
            "Not interested? Reply \"no thanks\" and I won't email again.\n"
            "Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130\n"
        )
        job = {"company": "TinyFish", "to": "info@tinyfish.ai",
               "subject": "TinyFish passes in Grok Build every night",
               "body": body, "purpose": "approved_oneoff", "approval": approval}
        self.assertTrue(run_day.approved_generic(job))
        subj, out, purpose, appr = run_day.compose_new(job, "unused")
        self.assertEqual(subj, job["subject"])
        self.assertEqual(purpose, "approved_oneoff")
        self.assertEqual(appr, approval)
        self.assertIn("Founding sponsors (the first 10)", out)
        self.assertIn("66 W Flagler St #900", out)
        self.assertEqual(out.lower().count("no thanks"), 1)

    def test_released_queues_are_deduped_and_guard_clean(self):
        import json, sys
        import run_day
        sys.path.insert(0, str(HERE.parent))
        from sendguard.rules import PRODUCT_CODE_RE, check_copy, check_recipient, greeting_name, bad_greeting
        from guardlib import email_config, inbox_class

        mon = json.loads((HERE / "queue-2026-12-07" / "jobs.json").read_text())
        tue = json.loads((HERE / "queue-2026-12-08" / "jobs.json").read_text())
        wed = json.loads((HERE / "queue-2026-12-09" / "jobs.json").read_text())
        fus = json.loads((HERE / "queue-2026-12-08" / "fu.json").read_text())
        wed_fus = json.loads((HERE / "queue-2026-12-09" / "fu.json").read_text())
        # Dec 7: the 5 Monday leftovers (Hostinger, Mapbox, AI Hero, OpenAny, TinyFish) moved to the
        # front of Tuesday's queue after the bounce pause (COO decision, Dec 7).
        self.assertEqual(len(mon), 5)
        thu_path = HERE / "queue-2026-12-10" / "jobs.json"
        thu = json.loads(thu_path.read_text()) if thu_path.is_file() else []
        # Dec 7 evening founder refill: 8 recovered dropped leads + 5 new founder leads on Tuesday (19 first-touches
        # + AgentOps fu1 = 20, the cap); 5 new on Wednesday; 3 new on Thursday.
        self.assertEqual(len(tue), 19)
        self.assertEqual(len(wed), 20)  # Dec 7 night founder refill 2: +12 new founder leads (20 = cap)
        self.assertEqual(len(thu), 20)  # Dec 7 night founder refill 2: +17 new founder leads (20 = cap)
        self.assertEqual(len(fus), 1)
        names = [x["company"] for x in mon + tue + wed + thu]
        emails = [x["to"].lower() for x in mon + tue + wed + thu]
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual(len(set(emails)), len(emails))
        self.assertNotIn("Morphik", names)
        self.assertNotIn("Cerbos", names)
        self.assertNotIn("Toolsmith", names)
        self.assertTrue(all("guild.marketing" not in e for e in emails))
        carried = [x for x in tue if x.get("carry_over")]
        self.assertEqual([x["company"] for x in carried], ["AI Hero"])
        self.assertEqual([x["carry_over"] for x in carried], [1])
        ranked = [run_day.job_company(x) for x in run_day.rank_jobs(list(reversed(tue)))]
        self.assertEqual(ranked[:1], ["AI Hero"])
        for x in tue:
            if x.get("carry_over"):
                self.assertIn(x["purpose"], ("outreach_first", "approved_oneoff"))
                continue
            self.assertEqual(inbox_class(x["to"]), "person")
            self.assertEqual(x["purpose"], "outreach_first")
        self.assertEqual(
            [x["company"] for x in mon],
            ["Hyperbrowser", "Neo4j", "AgentsNet", "Couchbase", "Factory"],
        )
        # person, then role, then generic on Monday; Wednesday is the remaining generics
        mon_classes = [inbox_class(x["to"]) for x in mon]
        self.assertEqual(mon_classes, sorted(mon_classes, key=lambda k: {"person": 0, "role": 1, "generic": 2}[k]))
        self.assertEqual([inbox_class(x["to"]) for x in wed + thu], ["person"] * (len(wed) + len(thu)))
        self.assertEqual(
            [x["company"] for x in wed],
            ["Metorial", "Linkup", "Ref", "Klavis AI", "HTML/CSS to Image", "mcp-use", "Supermemory", "Crawl4AI",
             "Glama", "Open WebUI", "Remotion", "Serena (Oraios AI)", "Lightpanda",
             "Browserless", "BAML (BoundaryML)", "BMad Method", "Charm (Crush)", "tldraw",
             "Windmill", "Agenta"],
        )
        self.assertEqual([x["company"] for x in thu], ["AnythingLLM", "Ollama", "Unsloth",
                                                                       "Novu", "Maxim AI (Bifrost)", "Atomic Agents",
                                                                       "agent-postbox (Aethelgard Systems)", "ClaimIDX",
                                                                       "Meilisearch", "SurrealDB", "VoltAgent", "Sim", "OpenCode",
                                                                       "Dokploy", "LocalAI", "Logseq", "assistant-ui", "Excalidraw",
                                                                       "Circleback", "GoVisit (inHotel)"])
        # Every queued Tue/Wed/Thu address is a named founder with its published source recorded.
        for x in tue + wed + thu + fus + wed_fus:
            self.assertIsInstance(x, dict)
            self.assertEqual(inbox_class(x["to"]), "person", x["company"])
            self.assertIn("pass: named founder", (x.get("hygiene") or {}).get("result", ""), x["company"])
            self.assertIn("http", (x.get("hygiene") or {}).get("source", ""), x["company"])

        cfg = email_config(inject_postal=True)
        bonus = "Founding sponsors (the first 10) also get a written install deep-dive"
        for x in mon + tue + wed + thu:
            self.assertNotIn("$", x["subject"])
            self.assertIsNone(PRODUCT_CODE_RE.search(x["subject"]), x["subject"])
            subj, body, purpose, approval = run_day.compose_new(x, "")
            self.assertIn(bonus, body)
            self.assertIn("Gil Ventures LLC", body)
            self.assertIn("66 W Flagler St #900", body)
            self.assertIn("Miami, FL 33130", body)
            self.assertIn("no thanks", body.lower())
            self.assertFalse(bad_greeting(greeting_name(body)), greeting_name(body))
            pcfg = cfg.purposes.get(purpose) or (
                {"needs_approval": True, "skip_checks": ["scraped_text", "bad_greeting_name", "outside_window"]}
                if purpose == "approved_oneoff" else None
            )
            msg = {"to": x["to"], "subject": subj, "body": body, "purpose": purpose, "approval": approval or ""}
            self.assertEqual(check_copy(cfg, msg, pcfg if isinstance(pcfg, dict) else None), [])
            self.assertEqual(check_recipient(cfg, msg, purpose, {}), [])
        linkup = next(x for x in wed if x["company"] == "Linkup")
        self.assertEqual(linkup["subject"], "search for agents, in front of people picking agent tools")
        self.assertEqual(linkup["purpose"], "outreach_first")  # swapped to co-founder Denis (person inbox)


if __name__ == "__main__":
    unittest.main()
