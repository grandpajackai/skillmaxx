<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/logo/light.svg">
    <img alt="HyperFrames" src="docs/logo/light.svg" width="300">
  </picture>
</p>

<p align="center">
  <a href="https://skills.sh/heygen-com/hyperframes"><img src="https://img.shields.io/endpoint?style=flat&url=https%3A%2F%2Fskills.sh%2Fapi%2Fbadge%2Fheygen-com%2Fhyperframes" alt="Skills downloads"></a>
  <a href="https://www.star-history.com/heygen-com/hyperframes"><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/badge?repo=heygen-com/hyperframes&type=rank&theme=dark"><img alt="GitHub top repository global rank" src="https://api.star-history.com/badge?repo=heygen-com/hyperframes&type=rank" height="36"></picture></a>
  <a href="https://www.npmjs.com/package/hyperframes"><img src="https://img.shields.io/npm/v/hyperframes.svg?style=flat" alt="npm version"></a>
  <a href="https://www.npmjs.com/package/hyperframes"><img src="https://img.shields.io/npm/dm/hyperframes.svg?style=flat" alt="npm downloads"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue.svg" alt="License"></a>
  <a href="https://nodejs.org"><img src="https://img.shields.io/badge/node-%3E%3D22.19-brightgreen" alt="Node.js"></a>
  <a href="https://discord.gg/fzbdWyjphr"><img src="https://img.shields.io/badge/Discord-Join-5865F2?logo=discord&logoColor=white" alt="Discord"></a>
</p>

<p align="center"><b>The open-source AI video editor: create, edit, remake.</b></p>

<p align="center">Write HTML. Render video. Built for agents.</p>

<p align="center">
  <a href="https://hyperframes.studio/studio/download?utm_source=github&utm_medium=readme&src=github-readme">Download the app</a> ·
  <a href="https://hyperframes.heygen.com/quickstart?utm_source=github&utm_medium=readme">Quickstart</a> ·
  <a href="https://hyperframes.heygen.com/examples?utm_source=github&utm_medium=readme">Showcase</a> ·
  <a href="https://hyperframes.heygen.com/catalog/blocks/data-chart?utm_source=github&utm_medium=readme">Catalog</a> ·
  <a href="https://hyperframes.heygen.com/introduction?utm_source=github&utm_medium=readme">Docs</a> ·
  <a href="https://discord.gg/fzbdWyjphr">Discord</a> ·
  <a href="https://x.com/HyperFrames_">X</a> ·
  <a href="https://www.youtube.com/@HyperFrames_Official">YouTube</a>
</p>

<p align="center"><a href="https://static.heygen.ai/hyperframes-oss/site/studio-launch-nib-sf-audio.mp4"><picture><source type="image/avif" srcset="https://static.heygen.ai/hyperframes-oss/readme/2026-11/hero-studio-intro-26s-v3.avif"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/hero-studio-intro-v1.webp" width="800" alt="HyperFrames Studio, the AI video editor: ask for a launch video, get an editable project, then mark one word and the agent changes just that"></picture></a></p>

HyperFrames is HeyGen's AI video editor for people and agents. Describe a video, bring your own footage, or remake a video you love, and get a real project you can change down to the frame: ask for a bigger title, a faster cut or new captions, and it changes just that.

Underneath, HyperFrames is a free, open-source framework (Apache 2.0) for turning HTML, CSS, JavaScript, media and seekable animations into deterministic MP4 videos. Use it locally with the CLI, from AI coding agents like Claude Code, Codex and Cursor with skills, or as the rendering core behind hosted authoring workflows. No React required.

## Three ways to use it

|                                    | Best for                                                                                                                                                     | Start                                                                                                                                                                                                      |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **HyperFrames Studio app**         | Anyone, no code. Describe a video or drop in your footage, then edit by typing or pointing. Use the built-in agent on Pro, or your own Claude Code or Codex. | [Download for Mac, Windows or Linux](https://hyperframes.studio/studio/download?src=github-readme) (free plan)                                                                                             |
| **Your coding agent**              | Claude Code, Codex, Cursor, Gemini CLI and other agents.                                                                                                     | `npx skills add heygen-com/hyperframes`                                                                                                                                                                    |
| **Claude, ChatGPT or Grok** (beta) | Making a video in a chat, nothing to install. ChatGPT: Business, Enterprise and Edu workspaces.                                                              | Connect [HyperFrames by HeyGen](https://hyperframes.heygen.com/guides/mcp?utm_source=github&utm_medium=readme), listed in [Claude's connector directory](https://claude.com/connectors/hyperframes-heygen) |

The [HyperFrames Studio app](https://hyperframes.studio/studio?utm_source=github&utm_medium=readme) has a free plan. [Pro](https://hyperframes.studio/pricing?utm_source=github&utm_medium=readme) ($25 a month) adds top video, image, voice and music models (HeyGen Video 1, Seedance 2.5, Lyria 3 Pro and more) and 25,000 credits a month.

## Made with HyperFrames

<table>
<tr><td align="center" valign="bottom"><a href="https://x.com/HyperFrames_/status/2113670541274144802"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/script-based-editing-v1.webp" width="195" alt="Editing a talking-head video by editing its script in HyperFrames Studio"></a><br><b>Script-based editing</b></td><td align="center" valign="bottom"><a href="https://x.com/liu8in/status/2123562606535565629"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/edit-your-own-footage-v1.webp" width="195" alt="A creator's own phone footage edited into a finished social video with HyperFrames"></a><br><b>Edit your own footage</b></td><td align="center" valign="bottom"><a href="https://x.com/HyperFrames_/status/2112960682526490691"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/captions-v1.webp" width="195" alt="Animated captions added to a talking-head video with HyperFrames"></a><br><b>Captions on your video</b></td><td align="center" valign="bottom"><a href="https://x.com/HyperFrames_/status/2110784695634178256"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/remake-any-video-v1.webp" width="195" alt="A video rebuilt as an editable HyperFrames project, then changed"></a><br><b>Remake any video</b></td></tr>
<tr><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/homepage/showcase/hq/website-to-launch-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/launch-from-website-v1.webp" width="195" alt="Product launch video built from a company's website with HyperFrames"></a><br><b>Launch video from your website</b></td><td align="center" valign="bottom"><a href="https://x.com/WaterrrMiao/status/2114585876160455057"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/faceless-explainer-v1.webp" width="195" alt="Faceless YouTube explainer made with HyperFrames"></a><br><b>Faceless explainer</b></td><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/readme/2026-11/films/flat-cartoon-explainer-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/flat-cartoon-explainer-v1.webp" width="195" alt="Flat cartoon explainer video about the Sun made with HyperFrames"></a><br><b>Flat cartoon explainer</b></td><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/homepage/showcase/hq/real-ui-newspaper-1969-v2.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/real-ui-newspaper-v1.webp" width="195" alt="Motion graphics built from a real 1969 newspaper front page with HyperFrames"></a><br><b>Real-UI motion graphics</b></td></tr>
<tr><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/homepage/showcase/hq/cartoon-frameys-launch-one-take-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/3d-one-take-trailer-v1.webp" width="195" alt="3D one-take launch trailer made with HyperFrames"></a><br><b>3D one-take trailer</b></td><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/readme/2026-11/films/3d-type-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/3d-type-v1.webp" width="195" alt="Kinetic 3D typography made with HyperFrames"></a><br><b>3D type</b></td><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/homepage/showcase/hq/remotion-to-hyperframes-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/remotion-ported-voxels-v1.webp" width="195" alt="A Remotion project with 3D voxels, ported to HyperFrames"></a><br><b>Remotion project, ported</b></td><td align="center" valign="bottom"><a href="https://static.heygen.ai/hyperframes-oss/homepage/showcase/hq/generative-replica-v1.mp4"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/generative-motion-v1.webp" width="195" alt="Generative motion design made with HyperFrames"></a><br><b>Generative motion</b></td></tr>
</table>

Click any clip to watch it with sound.

## What you can make

| Video                                                                                                                     | How                                                                                                                                                   |
| ------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Branded UGC videos for TikTok and Instagram from your own phone clips: captions, music, text hooks, fast client revisions | The Studio app: drop in your footage, then edit by typing or pointing                                                                                 |
| Video podcast episodes: line up a multi-camera recording, cut to whoever is talking, clean up the sound, add captions     | The Studio app's podcast edit                                                                                                                         |
| Product demos, tutorials, launch videos and feature announcements, from your website or a screen recording                | Paste your URL into the Studio app, or ask your agent                                                                                                 |
| Explainer and faceless YouTube episodes from your topic, script or voiceover                                              | Ask for one; [`/style-sampling`](skills/style-sampling) for five proven series styles                                                                 |
| Remake a video you love, then make it yours                                                                               | [`/reverse-any-video`](skills/reverse-any-video)                                                                                    