# 安装与升级 ZedUI

将本仓库的 `zedui/` 作为完整 Skill 安装到宿主识别的位置。维护源可直接从仓库链接。安装或切换后用新会话确认宿主实际加载的名称和路径。

| Skill | 来源及安装目录 |
|---|---|
| impeccable | [作者提供的宿主专用包](https://github.com/pbakaus/impeccable#installation)，保留 launcher、引擎和参考。 |
| interface-design | [作者仓库](https://github.com/Dammyjay93/interface-design#installation) 中的完整 Skill。 |
| design-taste-frontend | [Taste Skill](https://github.com/Leonxlnx/taste-skill#install) 的 `skills/taste-skill/`，保留参考与素材。 |
| ui-ux-pro-max | [官方包](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill#installation) 或匹配宿主的完整 Skill，保留 `scripts/` 与 `data/`。 |
| shadcn | [官方 Skill](https://ui.shadcn.com/docs/skills)，用于采用 shadcn 的项目。 |
| logo-design | [Logo Design](https://github.com/kaankiziltug/logo-design-skill#install) 的 `skills/logo-design/`，用于 Logo 任务。 |

用 Python 3.8+ 运行体检。显式路径优先，可以只为实际已知的宿主路径传参。安装检查会列出 shadcn 和 Logo Design 的状态，常规任务按实际调用范围检查。已有桥接项目可同时检查衍生表格与 token CSS。

```sh
python3 <zedui-skill>/scripts/doctor.py --project-root <project> \
  --skill-home impeccable=<actual-install> \
  --skill-home ui-ux-pro-max=<actual-install>
```

旧桥接项目可加 `--tokens-css <path>`，指定项目实际加载的生成 CSS，支持相对于 `--project-root` 的路径和绝对路径。省略时自动查找该规范作用域内的桥接生成 CSS，并继续检查旧桥接的传统 `tokens.css` 路径。

升级时先在临时目录核对上游版本、技能名称、必要资源及实际可执行入口，再替换本宿主的旧安装。检查同名影子安装和跨宿主链接。新项目需要出稿时确认宿主图像生成与预览能力。已有项目先识别实际设计规范和 token 来源。运行浏览器、注册工具、组件安装和项目改动遵从宿主及项目权限。
