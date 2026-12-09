<!-- SPDX-License-Identifier: Apache-2.0 AND CC-BY-4.0 -->
<!-- Copyright (c) 2026 NVIDIA Corporation. All rights reserved. -->

# NVIDIA Agent Skills and Plugins

**Official, NVIDIA-verified Agent Skills & Plugins for Claude Code, Codex, and other coding agents.**

[![NVIDIA](https://img.shields.io/badge/NVIDIA-Verified-76B900?style=flat&logo=nvidia&logoColor=white)](https://nvidia.com)
[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Specification-blue)](https://agentskills.io)
[![Agent Plugins Spec](https://img.shields.io/badge/Agent%20Plugins-Specification-blue)](https://agent-plugins.org)
[![Claude Code Plugins](https://img.shields.io/badge/Claude%20Code-Plugins-D97757)](https://code.claude.com/docs/en/plugins-reference)
[![License](https://img.shields.io/badge/License-Apache%202.0%20%2B%20CC--BY--4.0-green.svg)](#license)

> 📖 **Docs:** [docs.nvidia.com/skills](https://docs.nvidia.com/skills) &nbsp;·&nbsp;
> 📺 **Livestream:** [From Vulnerable to Verified](https://www.youtube.com/watch?v=sVpKonYJ4D4&list=PL5B692fm6--vEL0FwctKghCpyEnBGAQJA&index=1) &nbsp;·&nbsp;
> 📝 **Blog:** [NVIDIA Verified Agent Skills: Capability Governance for AI Agents](https://developer.nvidia.com/blog/nvidia-verified-agent-skills-provide-capability-governance-for-ai-agents/)

---

Skills are portable instruction sets that teach AI agents how to use NVIDIA software optimally: Physical AI and robotics workflows, simulation, CUDA-X libraries, RAG and AI Blueprints, and platform tools. Plugins bundle a product's skills, plus a local MCP server where the product needs one, into a single install for Claude Code, Codex, Cursor, and other agents.

This repository is a catalog of both. Skills are maintained in their respective product repos and mirrored here daily through an automated sync pipeline. Plugins are maintained by product teams in their own repos, mirrored here through a matching plugin sync, and published to build.nvidia.com and the major agent marketplaces. Every skill and every NVIDIA Verified Plugin is signed, scanned, and evaluated before it ships. New skills and plugins are added continuously, so check back for updates. We are building this infrastructure in the open, and contributions are welcome. See the [Roadmap](#roadmap) for what is planned next.

---

## Quickstart

Install individual **skills** with the [`skills` CLI](https://github.com/vercel-labs/skills), or install a whole product toolset as an NVIDIA Verified **plugin**:

<!-- TODO: run a real install test of every plugin command, and confirm the OpenClaw and Hermes skill paths, before merge. -->

| Agent | Skills | Plugins |
|-------|--------|---------|
| **Claude Code** | `npx skills add nvidia/skills --agent claude-code` | `/plugin marketplace add NVIDIA/skills`<br>`/plugin install <plugin>@nvidia-official` |
| **Codex** | `npx skills add nvidia/skills --agent codex` | `codex plugin marketplace add NVIDIA/skills`<br>`codex plugin add <plugin>@nvidia-official` |
| **Cursor** | `npx skills add nvidia/skills --agent cursor` | [Cursor Marketplace](https://cursor.com/marketplace), or add the `NVIDIA/skills` marketplace |
| **OpenClaw** | [ClawHub](https://clawhub.ai) | [ClawHub](https://clawhub.ai) |
| **Hermes** | Hermes Hub | [Hermes plugin marketplace](https://hermes-agent.nousresearch.com/docs/plugins) |
| **Other agents** (Kiro, Snowflake CoCo, …) | `npx skills add nvidia/skills --agent <agent>` | — |

- **Skills:** the CLI prompts you to choose skills and an install destination; you do not need to clone this repo. Browse the [Skill Catalog](#skill-catalog).
- **Plugins:** replace `<plugin>` with a name from the **Plugin** column of the [Plugin Catalog](#plugin-catalog). Verified Plugins are also listed in the Anthropic, Codex, and Cursor plugin directories.
- **Not sure what you need?** Start with the NVIDIA Skill Finder skill, which searches this catalog and installs the right skills for your use case: `npx skills add nvidia/skills --skill nvidia-skill-finder --yes`. As a plugin, install `nvidia-skills`, which also recommends Verified Plugins first.

> **Requires a current `skills` CLI (v1.5.16 or newer).** Installing via `npx skills@latest add nvidia/skills` always uses the latest. On older CLIs (v1.5.15 and earlier), skills may install but not appear in Claude Code — see [Troubleshooting](docs/advanced-install.mdx#troubleshooting).

A skill is available the next time your agent loads skills and encounters a relevant task. For example, ask your agent to "solve a linear programming problem with cuOpt" and the skill guides it through the cuOpt Python API. In Claude Code, run `/reload-skills` to load newly installed skills in your current session.

### Install One Skill Without Prompts

Use this when you already know the skill name and want to skip prompts.

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --yes
```

Replace `cuopt-numerical-optimization-api` with any skill name from the [Skill Catalog](#skill-catalog).

### Install for a Specific Agent

Use `--agent` to target a specific AI coding agent. Initially, we'll support common client targets, expanding the list over time. For the full list of clients supported by the spec, see the [`skills` CLI Supported Agents table](https://github.com/vercel-labs/skills#supported-agents).

**Claude Code**

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --agent claude-code
```

**Codex**

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --agent codex
```

**Snowflake CoCo**

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --agent cortex
```

**Cursor**

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --agent cursor
```

**Kiro**

```bash
npx skills add nvidia/skills --skill cuopt-numerical-optimization-api --agent kiro-cli
```

Use `--agent` more than once to install the same skill into multiple agents.

```bash
npx skills add nvidia/skills \
  --skill cuopt-numerical-optimization-api \
  --agent claude-code \
  --agent codex \
  --agent cursor \
  --agent kiro-cli
```

### Keep Skills Up to Date

New skills land continuously, and existing ones are revised, renamed, or consolidated as the catalog evolves. Refresh what you have installed with:

```bash
npx skills update
```

Run it interactively and the CLI also flags skills that were removed or merged upstream (for example, when several skills are consolidated into one) and offers to remove the stale local copies. Use `npx skills list` to see what is installed and `npx skills check` to preview what is out of date first.

### Browse the Catalog

Use this when you want to see available NVIDIA skills before installing anything.

```bash
npx skills add nvidia/skills --list
```

For non-interactive installs, global installs, agent-specific installs, updates, removals, and fallback manual copying, see [Advanced installation](docs/advanced-install.mdx).

---

## Skill Catalog

<!-- skills-table-start -->
| Product | Description | Skills |
|---------|-------------|--------|
| **AISim** | Plan LLM inference serving offline with the AISim simulator, on CPU only — size how many GPUs of which type a request rate and latency SLA need, and rank serving configurations for a chosen GPU type and budget. | [`aisim-deployment-search`](skills/aisim-deployment-search), [`aisim-gpu-selection-and-sizing`](skills/aisim-gpu-selection-and-sizing) |
| **ALCHEMI Toolkit** | GPU-accelerated atomistic simulation and machine-learned interatomic potential workflows, including batched relaxation, molecular dynamics, training and fine-tuning, and Zarr datasets. | [`nvalchemi-toolkit`](skills/nvalchemi-toolkit) |
| **Auto Ontology** | Set up Auto Ontology, model and publish its semantic layer, and run validated text-to-SQL queries through it. | [`nvidia-ontology-setup`](skills/nvidia-ontology-setup), [`nvidia-ontology-management`](skills/nvidia-ontology-management), [`nvidia-ontology-query`](skills/nvidia-ontology-query) |
| **BioNeMo Libraries** | Accelerate cheminformatics, genomic analysis, biomolecular structure prediction, molecular dynamics, and equivariant model development with NVIDIA GPU libraries and tools. | [`bioir-bench-perf-oss`](skills/bioir-bench-perf-oss), [`bioir-make-data-pipeline`](skills/bioir-make-data-pipeline), [`bioir-model-onboard`](skills/bioir-model-onboard), [`bionemo-cuequivariance`](skills/bionemo-cuequivariance), [`bionemo-cuequivariance-jax`](skills/bionemo-cuequivariance-jax), [`bionemo-cuequivariance-torch`](skills/bionemo-cuequivariance-torch), [`bionemo-cupotential-install`](skills/bionemo-cupotential-install), [`bionemo-cupotential-openmm`](skills/bionemo-cupotential-openmm), [`bionemo-cupotential-custom-potentials`](skills/bionemo-cupotential-custom-potentials), [`bionemo-cupotential-validate`](skills/bionemo-cupotential-validate), [`bionemo-cupotential-benchmark`](skills/bionemo-cupotential-benchmark), [`bionemo-nvmolkit-usage`](skills/bionemo-nvmolkit-usage), [`bionemo-parabricks`](skills/bionemo-parabricks), [`bionemo-genomics-workflow-acceleration`](skills/bionemo-genomics-workflow-acceleration) |
| **BioNeMo NIMs** | Run and combine BioNeMo NIM microservices for biomolecular research and drug discovery through hosted APIs or local deployments. | [`bionemo-drug-discovery-pipeline`](skills/bionemo-drug-discovery-pipeline), [`bionemo-msa-structure-prediction-pipeline`](skills/bionemo-msa-structure-prediction-pipeline), [`bionemo-openfold2-nim`](skills/bionemo-openfold2-nim), [`bionemo-molmim-nim`](skills/bionemo-molmim-nim), [`bionemo-diffdock-nim`](skills/bionemo-diffdock-nim), [`bionemo-genmol-nim`](skills/bionemo-genmol-nim), [`bionemo-evo2-nim`](skills/bionemo-evo2-nim), [`bionemo-rfdiffusion-nim`](skills/bionemo-rfdiffusion-nim), [`bionemo-rfd4-proteina-nim`](skills/bionemo-rfd4-proteina-nim), [`bionemo-openfold3-nim`](skills/bionemo-openfold3-nim), [`bionemo-proteinmpnn-nim`](skills/bionemo-proteinmpnn-nim), [`bionemo-msa-search-nim`](skills/bionemo-msa-search-nim), [`bionemo-boltz2-nim`](skills/bionemo-boltz2-nim) |
| **BioNeMo Open Models** | Apply BioNeMo open models to molecular property prediction and generative protein design. | [`bionemo-codonfm-setup`](skills/bionemo-codonfm-setup), [`bionemo-codonfm-embed`](skills/bionemo-codonfm-embed), [`bionemo-codonfm-score`](skills/bionemo-codonfm-score), [`bionemo-codonfm-finetune`](skills/bionemo-codonfm-finetune), [`bionemo-complexa-evaluate-pdbs`](skills/bionemo-complexa-evaluate-pdbs), [`bionemo-complexa-sweep`](skills/bionemo-complexa-sweep), [`bionemo-complexa-target`](skills/bionemo-complexa-target), [`bionemo-kermt-add-cmim-pretrain`](skills/bionemo-kermt-add-cmim-pretrain), [`bionemo-kermt-continue-pretrain`](skills/bionemo-kermt-continue-pretrain), [`bionemo-kermt-embed`](skills/bionemo-kermt-embed), [`bionemo-kermt-finetune`](skills/bionemo-kermt-finetune), [`bionemo-kermt-infer`](skills/bionemo-kermt-infer), [`bionemo-kermt-monitor`](skills/bionemo-kermt-monitor), [`bionemo-kermt-pretrain-scratch`](skills/bionemo-kermt-pretrain-scratch), [`bionemo-kermt-setup`](skills/bionemo-kermt-setup) |
| **CCCL** | Official NVIDIA guidance for CUDA C++ with CCCL (Thrust, CUB, libcu++), including replacing hand-written kernels with CCCL algorithms, porting to CCCL 3.x / CUDA 13, performance, streams, and deterministic results. | [`cccl`](skills/cccl) |
| **CDF AnomalyGen** | Run Cosmos Data Factory AnomalyGen workflows for fine-tuning, synthetic defect generation, evaluation, refinement, and pseudo-labeling. | [`cdf-anomalygen`](skills/cdf-anomalygen) |
| **CDF Augmentation** | Author, validate, and run Cosmos Data Factory augmentation pipelines for image and video generation and transformation. | [`cdf-augmentation`](skills/cdf-augmentation) |
| **CDF Auto-Labeling** | Build and run Cosmos Data Factory auto-labeling pipelines for video enhancement, tracking, captioning, and question generation. | [`cdf-