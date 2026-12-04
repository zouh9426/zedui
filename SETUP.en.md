# zedui Setup Guide Prompt

> **Usage**: copy the **entire content** of this file (starting from the divider below) and paste it to your AI agent (Kimi Code / Claude Code / Codex, etc.). It will automatically complete the full installation and self-check.
> 中文版：[SETUP.md](SETUP.md)

---

You are an installation assistant. Please help me install **zedui** (the UI-spec orchestration skill) and its four companion skills. Follow the steps below; after each step, tell me the result. If any step fails, stop and report — do not skip anything.

## Step 1: Identify the environment

1. Confirm which tool you are (Kimi Code / Claude Code / Codex / other) and determine your skills directory. Common candidates:
   - `~/.agents/skills/` (common convention)
   - `~/.kimi-code/skills/` (Kimi Code)
   - `~/.claude/skills/` (Claude Code)
   - `~/.codex/skills/` (Codex)
   If your tool has its own designated skills directory, use that convention.
2. Check `python3 --version`. Check `node --version` as well when using the legacy Impeccable entry points.
3. Check whether the host provides a built-in browser. For a separate Impeccable URL scan, prepare an isolated browser instance in step 4.

## Step 2: Check existing installations

Walk the skills directory looking for `SKILL.md` files, read the `name:` field in the frontmatter, and check whether the following five skills are installed (**match by `name`, not by directory name** — the directory name may differ from the skill name; name matching is case-insensitive. If you use `find`, pass `-L` to follow symlinks, otherwise symlink-installed skills are missed):

| Skill name | Purpose |
|---|---|
| `zedui` | The orchestration layer itself |
| `ui-ux-pro-max` | Kickoff & direction |
| `design-taste-frontend` | Marketing-facing production |
| `interface-design` | Product-facing production |
| `impeccable` | Review |

Report a list of what's present / missing.

## Step 3: Install the missing skills

- **zedui**: `git clone https://github.com/zouh9426/zedui` into a temp directory, then copy its `zedui/` subdirectory into the skills directory.
- **The four companion skills**: install each into the same skills directory following its upstream repo's README:
  - `ui-ux-pro-max` → https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
  - `design-taste-frontend` → https://github.com/Leonxlnx/taste-skill
  - `interface-design` → https://github.com/Dammyjay93/interface-design
  - `impeccable` → https://github.com/pbakaus/impeccable
- Prefer the upstream-provided official install method (npm CLI / `npx skills add`, etc.); if none exists, copy the skill directory from the repo into the skills directory. After installing, verify by `name:` that all five skills are in place.

## Step 4: Configure the Impeccable browser engine (optional, strongly recommended)

Prefer the host’s built-in browser for inspecting the rendered page. For Impeccable URL findings, follow the installed version’s instructions for an isolated browser and use `scripts/impeccable detect --help` to see the supported options. The source-level health check requires the local CLI engine. On Windows without sh, use `scripts/impeccable.cmd`.

## Step 5: Self-check

Run the following in order (using the actual paths resolved in Steps 2/3):

1. `python3 <ui-ux-pro-max>/scripts/search.py "dashboard" --domain style` — should return style suggestions rather than an error (a single-item smoke test; it does not replace item 4 below, the full-chain doctor health check)
2. `<impeccable>/scripts/impeccable detect --help` should print usage. If an older installation has no launcher, use Node to run `scripts/detect.mjs` (or `scripts/detector/detect-antipatterns.mjs`).
3. `python3 <zedui>/scripts/uupm_to_design.py --help` — should print usage info
4. **`python3 <zedui>/scripts/doctor.py --skill-home zedui=<zedui> --skill-home ui-ux-pro-max=<ui-ux-pro-max> --skill-home design-taste-frontend=<design-taste-frontend> --skill-home interface-design=<interface-design> --skill-home impeccable=<impeccable>`** — full-chain installation health check: the five skill resolutions, the Impeccable version and live local probes of `context` and `detect --json`, a real UUPM `--design-system --json` contract probe, and zedui script compilation. Note the two tiers of path provenance: only paths from the host's own loaded-skill registry (e.g. the session's skill listing) are truly "the copies the host loads" — pass those explicitly so doctor checks exactly them. The directory-scan results from Steps 2/3 are convention-based inferences; they may still be passed, but treat them as what they are — when in doubt, let doctor auto-discover with no arguments and read the `[auto-discovered]` markers as fallback results (an invalid explicit path fails closed; there is no silent fallback to auto-discovery). **The installation counts as complete only when all critical checks pass.** Report ⚠️ warnings to me as-is (e.g. impeccable version differing from the tested baseline, duplicate-install notices), but a ✗ critical failure must be fixed and re-run — never treat it as a successful install.

When everything passes, report back to me: the install paths of the five skills, a summary of the doctor results, the Chrome path (if configured), and a confirmation sentence — "zedui installation complete. Say 'use zedui for UI' in your project to get started."
