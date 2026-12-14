---
name: zedui
description: Project UI workflow for creating or maintaining DESIGN.md, exploring visual directions with ImageGen, implementing approved designs, reusing components, and reviewing changes. Routes new products, landing pages, existing app screens, component work, redesigns, and logo-only work separately. Use for project UI changes and design-system work, including requests from zedboot to establish DESIGN.md only.
---

# ZedUI

Own the route, the user decision, the project-root `DESIGN.md`, and the evidence of delivery. Use Impeccable's documentation and extraction methods as the design-system foundation. Its critique and audit are review inputs. Keep one written design authority per project.

## Decide the route

Read the user's requested deliverable, the project's instructions, and any named approved design. For work inside an existing UI, find the nearest implemented page, theme and components. A missing `DESIGN.md` alone does not make an existing UI greenfield. Use the [design-system guide](references/design-system.md) to establish or repair it when implementation needs it.

Pick the first applicable route. Write a brief user-facing route summary when there is a decision, blocker or material assumption.

| Request | Route |
|---|---|
| Logo only | [Logo](references/exploration.md#logo). Work with the brand brief and existing asset rules. Update consumers only within the requested scope. |
| Review only | [Review](references/build-and-review.md#review). Collect evidence and report findings. |
| DESIGN.md only, zedboot UI setup, or legacy Phase 0 delegation | [Design system](references/design-system.md). Extract the incumbent system, or explore for a greenfield system and write it after selection. Stop after the specification. |
| Approved draft supplied or selected | Capture the [approval handoff](references/exploration.md#approval-handoff) and durable decisions in [DESIGN.md](references/design-system.md). Go directly to [implementation](references/build-and-review.md). |
| New product | Choose one representative screen. Run [visual exploration](references/exploration.md) and wait for selection. Reuse the existing approved mark or take the selected brand into the logo route. Write DESIGN.md before implementation and run full review. |
| New Landing Page in an existing product | Explore 3–5 marketing directions within the shared brand. Use Taste for selected references. Write any approved durable marketing rules in the same DESIGN.md, then build and review. |
| Substantial redesign | Inspect the incumbent rendered page and list the behavior and content to carry forward. Compare it with 3–5 new directions. Build and run full review after selection. |
| New product screen | Use Interface Design for task hierarchy and states. Reuse existing patterns and build directly when they cover the task. Explore if the screen introduces a distinct visual language, primary workflow or information architecture. Use full review for significant workflows. |
| Component, small UI change or local bug | Reuse project tokens and component APIs. Build directly and review the affected states and interactions. Call a specialist only for a concrete gap. |

Treat zedboot's existing Phase 0 / UUPM wording as a DESIGN.md-only delegation. UUPM is a research option; the current design-system guide owns the workflow.

An explicit request to explore UI directions uses [visual exploration](references/exploration.md) within the requested scope. A selected approved image or user directive to do specific edits does not reopen exploration.

## Load only the dependencies in that route

Use the host's reported skill path when available, then project-declared installs, then user installs. Match `name:` in SKILL.md and resolve symlinks. For duplicate copies, prefer the actual host-loaded path and distinguish it from inferred disk discovery. For the Codex migration, use the direct library copy when installed, not the old Kimi path. For other hosts follow their project and user paths. For setup or troubleshooting, pass known host paths explicitly to `scripts/doctor.py` with one `--skill-home name=<actual-skill-directory>` per dependency. Resolve any duplicate warning against the host before accepting that copy as verified. Skip installation probes during routine UI work.

- **impeccable** — consult `document` and `extract` references for design-system methodology. Keep ZedUI in charge of the approved write. Load `critique` and/or `audit` on the review route; follow the installed version's command protocol.
- **interface-design** — product tasks, density, hierarchy, states and component construction. Use project DESIGN.md instead of opening an additional system file.
- **design-taste-frontend** — optional marketing references, layouts and assets. Use relevant material from the package. Project scope, approved decisions, stack and browser policy govern any actual implementation.
- **shadcn** — load only if the project already uses it or has explicitly chosen it. Find installed components first. Use the existing registry and base configuration for gaps.
- **ui-ux-pro-max** — optional targeted catalog queries for chart types, typography, color or platform patterns. Keep results as research until accepted. `--persist` is outside the ZedUI workflow. The legacy bridge remains available for existing projects.
- **logo-design** — only for identity work. Use the project brief, original concepts and an approved mark. See the logo route.

Use the host image generator for UI drafts (ImageGen in Codex). Check that it is available before promising visual options. Missing optional tools do not block independent work. Name the specific missing capability and evidence still owed for the selected route.

## Return evidence

Report the delivered change, reused components where applicable, user-approved design decisions or scope assumptions, actual review evidence, and remaining blockers. Keep design guidance current before marking the implementation complete.
