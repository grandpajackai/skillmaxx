# Brandon's queue, Wed Nov 25, 2026 (~8:30 AM ET, daily queue routine)

Numbers come only from the prep brief (/home/box/skillmaxx-prep/out/2026-11-25/queue.md; it was missing at 7:40 AM, so run-now.sh was run at 7:56 AM). The radar file was dated Nov 24 and stale, and none of the Nov 24 picks were posted (no @SkillMaxxAI replies since Nov 24 00:00 UTC), so they were all dropped. Picks come from a live X search over the last ~12h, and each thread was re-read through the X API. LinkedIn people were checked with §0 web searches. Wingspan was dropped because Sara Strope's fractional CMO role ended in April 2026. No DMs are due. Promise: add EL4CTEO/fast-anything to data/skills.json if Brandon posts X #3.

---
## Full queue message as delivered
# Your SkillMaxx queue: Wed Nov 25 (~20 min)
Last night (Nov 25 report): 921 of 1,085 installs passed across 430 add-ons. https://skillmaxx.gilventures.ai/reports/2026-11-25/
Yesterday's X replies didn't go out, and they're 24+ hours old now, so I dropped them (the @godsystemsmd follow-up too). No DMs or after-accepts are due. Tomorrow through Sunday is family time, so nothing here carries over. Nothing has been posted or sent.

## 1. X replies (tap Open post, then Reply, then paste; space them out)
Today's topic is Uber's write-up on running 5,000+ agent skills.

**1 · ~9:00 AM: @arpit_bhayani's summary of Uber's skills post** (130k followers, 664 likes, 42 replies, posted 10:52 PM ET)
Open post: https://x.com/arpit_bhayani/status/2125437501703909387
```
The "don't chase a 100% eval pass rate" point holds for installs too. SkillMaxx installs 430 public agent add-ons nightly in Claude Code, Codex, Cursor, Grok Build and Pi: last night 921 of 1,085 passed, and every failure ships with its log. Which Uber idea would you copy first?
```

**2 · ~10:30 AM: @praveenTweets, Uber's CTO, on 5,000+ skills** (582 likes, 42 replies, posted 5:22 PM ET yesterday)
Open post: https://x.com/praveenTweets/status/2125354369281618007
```
Agent-agnostic is the hard part in public too. SkillMaxx installs 430 open-source agent add-ons nightly in Claude Code, Codex, Cursor, Grok Build and Pi; last night Claude Code passed 345 of 374 installs and Cursor 34 of 57. Which agent has been the most work for aifx to support?
```
(Checked first: Uber's post says each agent installs skills differently and aifx handles that, but it never says which agent was hardest. So the question is new.)

**3 · ~12:30 PM: @RoundtableSpace on fast-anything** (274k followers, 51k views, 12 replies, posted 8:45 PM ET)
Open post: https://x.com/RoundtableSpace/status/2125405358680145923
```
On parity: per the README it replays up to 500 recorded real calls plus edge cases (NaN, -0.0, non-ASCII), and won't enable a port that's slower per call. SkillMaxx install-tests 430 agent add-ons nightly; adding its plugin + MCP server to tonight's run. Anyone tried it in Codex?
```
(It answers @loid0x's question in the thread from the README. fast-anything isn't in our run yet. If you post this, I'll add EL4CTEO/fast-anything tonight.)

## 2. Reddit (one comment)
**r/ClaudeAI**: search `Uber skills` or `5000 skills` (sort New, past week) and pick the thread about Uber's post.
```
The part of Uber's write-up I'd copy first is aifx, the one CLI that absorbs how each agent defines and installs skills differently. That difference is very real outside Uber too.

Every night we install the same public skills, plugins and MCP servers in five agents. Last night's install pass rates:
- Grok Build 358/389
- Claude Code 345/374
- Codex 97/122
- Pi 87/143
- Cursor 34/57

So if your team uses more than one agent, test the install in each one instead of assuming SKILL.md makes a skill portable.

(Disclosure: I run SkillMaxx, which publishes those nightly install results.)
```

## 3. LinkedIn: 3 new connection notes (no links in the note)
Before you send, check that the top job says the company and Present, with nothing newer above it.

**Katie Hoesley, Developer Marketing Manager, Shippo** (her LinkedIn shows Aug 2026 to Present) · https://www.linkedin.com/in/katiehoesley
```
Hi Katie, the Shippo plugin installed clean in Claude Code and Grok Build in our latest nightly install tests. goshippo/ai writes the 9 skills once and ships them to Claude Code, Codex and ClawHub. Which surface is getting the most real use so far? Would love to connect.
```
**Christie Dahmen, SVP Marketing, Synthflow AI** (her LinkedIn shows Aug 2026 to Present) · https://www.linkedin.com/in/christie-dahmen-14b0527
```
Hi Christie, the Synthflow plugin installed clean in Claude Code and Grok Build in our latest nightly install tests. It connects to the Global MCP endpoint, so US and EU workspaces add their regional one by hand. Is a region choice coming to the plugin? Would love to connect.
```
**Adam Borrett, Director of Industry Content Marketing, Scandit** (in the role since May 2024, and he posted about Scandit's AI coding skills) · https://www.linkedin.com/in/adamborrett
```
Hi Adam, the Scandit SDK plugin passed in Claude Code and Grok Build in our latest nightly install tests. Claude Code and Cursor get your 87 skills automatically each release, but Codex waits for a new directory version. Does that lag show up for Codex users? Would love to connect.
```
I dropped Wingspan: Sara Strope's fractional CMO role ended in April 2026.

## Notes
- Monday's LinkedIn items at the top of your dashboard (Chris Griffing, 4 after-accepts, Lakshay, Simantak, Vivek) still aren't marked done. Tell me which ones you sent so I stop carrying them.
- Bluesky: nothing needed from you. @claimidx's two wishlist ideas stay on my list.
