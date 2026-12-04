# zedui 安装引导提示词

> **用法**：把本文件**全部内容**（从下面分隔线开始）复制贴给你的 AI agent（Kimi Code / Claude Code / Codex 等均可），它会自动完成全套安装与自检。
> English version: [SETUP.en.md](SETUP.en.md)

---

你是安装助手。请帮我安装 **zedui**（UI 规范编排 skill）及其四个配套 skill。按以下步骤执行，每步完成后告诉我结果；任何一步失败，停下来报告，不要跳过。

## 第 1 步：识别环境

1. 确认你是什么工具（Kimi Code / Claude Code / Codex / 其他），确定你的技能目录。常见候选：
   - `~/.agents/skills/`（通用约定）
   - `~/.kimi-code/skills/`（Kimi Code）
   - `~/.claude/skills/`（Claude Code）
   - `~/.codex/skills/`（Codex）
   如果你的工具另有约定的技能目录，以你的约定为准。
2. 检查 `python3 --version`。只有采用旧版 Impeccable 的 Node.js 入口时，才需要额外检查 `node --version`。
3. 检查宿主有没有内置浏览器。需要单独测 Impeccable 的 URL 扫描时，再按第 4 步准备隔离的浏览器实例。

## 第 2 步：检查已有安装

在技能目录下逐层找 `SKILL.md`，读 frontmatter 的 `name:` 字段，检查以下五个 skill 是否已安装（**按 name 匹配，不按目录名**——目录名可能与 skill 名不同；name 比对不区分大小写。用 `find` 时加 `-L` 跟随符号链接，否则会漏掉符号链接安装的 skill）：

| skill 名 | 作用 |
|---|---|
| `zedui` | 编排层本体 |
| `ui-ux-pro-max` | 开局定方向 |
| `design-taste-frontend` | 营销面生产 |
| `interface-design` | 产品面生产 |
| `impeccable` | 审查 |

列出"已有 / 缺失"清单给我。

## 第 3 步：安装缺失的 skill

- **zedui**：`git clone https://github.com/zouh9426/zedui` 到临时目录，把其中的 `zedui/` 子目录拷进技能目录。
- **四个配套 skill**：按各自上游仓库的 README 指引安装到同一技能目录：
  - `ui-ux-pro-max` → https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
  - `design-taste-frontend` → https://github.com/Leonxlnx/taste-skill
  - `interface-design` → https://github.com/Dammyjay93/interface-design
  - `impeccable` → https://github.com/pbakaus/impeccable
- 优先使用上游提供的官方安装方式（npm CLI / `npx skills add` 等）；没有就把仓库里的 skill 目录拷进技能目录。安装后再次按 `name:` 核实五个 skill 全部就位。

## 第 4 步：配置 Impeccable 浏览器引擎（可选，强烈建议）

优先使用宿主的内置浏览器检查真实页面。需要 Impeccable 的 URL 扫描结果时，按当前安装的 Impeccable 说明准备隔离浏览器，用 `scripts/impeccable detect --help` 查看支持的参数。源码级体检只需要本地 CLI 引擎。Windows 无 sh 时改用 `scripts/impeccable.cmd`。

## 第 5 步：自检

依次运行（路径用第 2/3 步解析出的实际位置）：

1. `python3 <ui-ux-pro-max>/scripts/search.py "dashboard" --domain style` —— 应返回风格建议而非报错（单项冒烟，不代替下方第 4 项的 doctor 全链路体检）
2. `<impeccable>/scripts/impeccable detect --help` 应输出用法说明。只有旧版缺少启动器时，才用 Node 调用 `scripts/detect.mjs`（或 `scripts/detector/detect-antipatterns.mjs`）。
3. `python3 <zedui>/scripts/uupm_to_design.py --help` —— 应输出用法说明
4. **`python3 <zedui>/scripts/doctor.py --skill-home zedui=<zedui> --skill-home ui-ux-pro-max=<ui-ux-pro-max> --skill-home design-taste-frontend=<design-taste-frontend> --skill-home interface-design=<interface-design> --skill-home impeccable=<impeccable>`** —— 全链路安装体检：五个 skill 解析、impeccable 版本及本地 `context`、`detect --json` 实测、UUPM `--design-system --json` 真实契约探测、zedui 脚本可编译。注意路径来源分两档：宿主主动暴露的加载注册表（会话 skill 列表等）给出的才是真·宿主实际加载路径，显式传入让 doctor 体检那五份；第 2/3 步的目录扫描结果只是按约定的推断——推断出来的路径也可以传，但如实认识它的性质；拿不准就让 doctor 无参自动发现，输出里 `[auto-discovered]` 标注即 fallback 结果（显式路径无效会 fail-closed 报错，不会退回自动发现）。**critical checks 全过才算安装完成**；⚠️ warning（如 impeccable 版本与实测基线不同、重复安装提示）如实向我汇报即可，但 ✗ critical failure 必须修复后重跑，不能当安装成功。

全部通过后，向我汇报：五个 skill 的安装路径、doctor 体检结果摘要、Chrome 路径（如配置）、以及一句确认——"zedui 安装完成，对你的项目说『用 zedui 做 UI』即可开始"。
