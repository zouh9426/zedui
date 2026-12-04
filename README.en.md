# ZedUI

[中文](README.md) · [Setup and upgrades](SETUP.en.md) · [Compatibility](COMPATIBILITY.md) · [Changelog](CHANGELOG.md)

ZedUI is a Web UI workflow. It carries project decisions through a root `DESIGN.md` and chooses the amount of exploration, component work, preview and review the task needs.

| Task | Default path |
|---|---|
| New product, new landing page, major redesign | Generate 3–5 comparable image directions from one brief. Record the approved scope and key states, then compare the implementation with the reference at the same viewport and test its interactions. |
| New product screen | Inspect existing workflows and components. Explore when the screen introduces a new primary flow or visual language. |
| Small component or local UI fix | Reuse or extend existing components and check affected interactions and states. |
| Logo only, design system only, review only, or approved draft | Start at the requested stage. |

Impeccable's documentation method provides the design-system foundation and its reviews are used as needed. Interface Design guides product hierarchy and states. Taste provides references and assets for marketing. shadcn supports a project that uses it, UI UX Pro Max provides targeted research, and Logo Design handles identity work. ZedUI owns image exploration, approval and documenting the approved outcome.

For existing projects, verify stale notes against the real theme and components. Repair evidence-backed gaps and isolate decisions that would change approved visuals or shared behavior. New projects use the DESIGN.md subset understood by the selected tools. Existing ZedUI bridge projects retain their schema, generated tables and CSS synchronization.

## Use

Try “Use ZedUI to add a landing page to this product,” “Add filters to this table with ZedUI,” or “Only review DESIGN.md.” Verify that your host loads `zedui` and use the [setup guide](SETUP.en.md) to check task-specific capabilities.

`zedui/SKILL.md` is the entry point. Task details live in `zedui/references/`. Use `zedui/scripts/doctor.py` for installation checks and troubleshooting. The existing `uupm_to_design.py` and `token_lint.py` commands remain available for legacy projects.

## Verify

```sh
python3 -m unittest discover -s zedui/scripts/tests -v
```

## License

ZedUI uses [MIT](LICENSE). Upstream skills and assets have their own terms.
