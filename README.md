# PPT Review Workflow

把一份汇报 PPT 的代表页先做成能试讲、能修改的样稿。确认后，按演示顺序替换指定页，保留原稿的备注、封面、留白和其余页面。

适用于中文述职、课程答辩、作品展示。可配合 [PPT Master](https://github.com/hugohe3/ppt-master) 制作原生可编辑页面。本项目独立提供工作流程和局部合并脚本，上游工具需单独安装。

## 作为 Skill 使用

把本仓库克隆到支持 SKILL.md 的客户端技能目录下，目录名使用 ppt-review-workflow。以 Codex 的默认用户目录为例，先进入 ~/.codex/skills，然后执行

    git clone https://github.com/tang-86/ppt-review-workflow.git

新对话中试试以下提示词。

> 用 $ppt-review-workflow 优化这份年度汇报。先做方向、分工、作品、反思四页。保留真实照片，作品区用深蓝衬底，页眉保持白色。给我可编辑样稿和预览。

> 把确认的四页按顺序替换到原稿第 3、6、9、12 页。保留讲稿和其余页面，比较替换前后的渲染结果。

## 单独运行合并脚本

使用 Python 3.10 或更新版本。在仓库根目录运行

    python -m pip install lxml
    python -m unittest discover -s tests
    python scripts/merge.py original.pptx sample.pptx result.pptx 3 6 9 12

样稿的第 1 页进入原稿第 3 页，依此类推。页码从 1 开始，包含隐藏页。输出文件必须尚不存在。保留原稿备注、隐藏状态和版式关系，替换目标页的正文、图片、动画与转场。样稿中的直接主题色和常见主题字体会转成明确值，降低跨模板偏色风险。

## 适用边界

- 仅处理可信的普通 PPTX，建议使用相同画布尺寸和空白版式。支持显式背景、普通形状、文本与嵌入的 PNG/JPEG。复杂母版、图表、音视频、外链、特殊主题和占位符请用原生编辑器处理。
- 脚本不会自动生成设计、安装 PPT Master 或渲染幻灯片。由使用 Skill 的助手负责内容设计与导出检查。完整操作见 [SKILL.md](SKILL.md)。
- 合并保留原始包内资源，可能包含未显示的媒体和讲稿。对外分享前请另做隐私检查。测试使用合成 XML，仅验证合并逻辑。请在实际播放设备核对字体与动画。
