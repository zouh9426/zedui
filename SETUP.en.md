# Install and upgrade ZedUI

Install the complete `zedui/` directory in a location the host recognizes. A maintained source checkout can be linked directly. Start a fresh session after the change and verify the skill name and actual loaded path.

| Skill | Source and layout |
|---|---|
| impeccable | [Author's host-specific package](https://github.com/pbakaus/impeccable#installation), including its launcher, engine and references. |
| interface-design | Complete skill from the [author's repository](https://github.com/Dammyjay93/interface-design#installation). |
| design-taste-frontend | `skills/taste-skill/` from [Taste Skill](https://github.com/Leonxlnx/taste-skill#install), including references and assets. |
| ui-ux-pro-max | [Official package](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill#installation) or complete rendered skill for the host, including `scripts/` and `data/`. |
| shadcn | [Official Skill](https://ui.shadcn.com/docs/skills) for projects using shadcn. |
| logo-design | `skills/logo-design/` from [Logo Design](https://github.com/kaankiziltug/logo-design-skill#install) for identity tasks. |

Run the installation check with Python 3.8+. When a host reports actual locations, pass those paths explicitly. The check reports optional shadcn and Logo Design installs. Regular tasks check only their active capabilities. Installation checks also verify derived DESIGN.md tables and token CSS in a legacy bridge project.

```sh
python3 <zedui-skill>/scripts/doctor.py --project-root <project> \
  --skill-home impeccable=<actual-install> \
  --skill-home ui-ux-pro-max=<actual-install>
```

For a legacy bridge project, add `--tokens-css <path>` to verify the generated CSS the project loads. The path may be absolute or relative to `--project-root`. Without it, doctor discovers generated bridge CSS in the design scope and continues to check the conventional `tokens.css` path in bridge projects.

Stage and verify the upstream version, skill name, required resources and runnable entries before replacing an install. Check for same-name copies and cross-host links. Verify image generation and preview capability when the task needs exploration. Read the existing design and theme ownership before modifying an established project. Browser, registry, installation and project changes follow the host and project permissions.
