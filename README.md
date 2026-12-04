# ZedUI

[English](README.en.md) · [安装与升级](SETUP.md) · [兼容性](COMPATIBILITY.md) · [更新日志](CHANGELOG.md)

ZedUI 是面向 Web 项目的 UI 工作流。它用项目根目录的 `DESIGN.md` 延续设计决策，按任务决定何时出稿、何时直接复用，以及需要怎样的预览和评审。

| 任务 | 默认做法 |
|---|---|
| 新产品、新 Landing Page、大改版 | 以同一需求生成 3–5 个可比较的图像方向。记录选稿范围和关键状态后实现，以同视口对照定稿并实测交互。 |
| 新产品页 | 先查已有任务和界面模式，沿用成熟组件。新的主流程或视觉语言进入出稿。 |
| 小组件或局部修复 | 复用和扩展项目现有组件，检查受影响的交互和状态。 |
| 仅 Logo、仅规范、仅审查、已有定稿 | 直接进入指定环节。 |

Impeccable 的文档方法是规范基础，体验评审和技术审计按需启用。Interface Design 支持产品界面的信息层级和状态设计，Taste 提供营销视觉与素材参考。shadcn 用于项目已选择的组件体系，UI UX Pro Max 按需检索，Logo Design 处理品牌标志。ZedUI 管理 ImageGen 多稿比较、用户选稿和设计规则回写。

已有项目通过实际主题和共享组件核对过时的规则。能确定的规范差异直接修补，涉及已批准视觉或全站改动的冲突单独确认。新项目采用 Google DESIGN.md 与工具共同支持的字段。原有 ZedUI 桥接项目继续使用原格式、生成表格及 CSS 同步。

## 使用

可直接说「用 ZedUI 为现有产品新增 Landing Page」「用 ZedUI 给这张表加筛选」「只检查 DESIGN.md」。安装完先确认目标宿主能加载 `zedui`，按 [安装指引](SETUP.md) 检查当前路线所需的能力。

`zedui/SKILL.md` 是工作流入口。细节按需读取 `zedui/references/`。`zedui/scripts/doctor.py` 用于安装体检和排障。`uupm_to_design.py` 和 `token_lint.py` 的原有命令继续支持既有项目。

## 验证

```sh
python3 -m unittest discover -s zedui/scripts/tests -v
```

## 许可证

ZedUI 使用 [MIT](LICENSE)。上游技能和素材遵循各自许可。
