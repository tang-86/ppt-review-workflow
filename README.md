<div align="center">

# PPT Review Workflow

**整套 PPT 都定稿了，明天上台，今晚只改 4 页。**

*Redesign selected slides. Keep your speaker notes. Check the result.*

![Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-214ECC) ![Python](https://img.shields.io/badge/Python-3.10%2B-10203E) ![PPTX](https://img.shields.io/badge/PowerPoint-PPTX-C43E1C)

[快速开始](#快速开始) · [复制提示词](#复制提示词) · [合并脚本](#合并脚本) · [查看 Skill](SKILL.md)

</div>

PPT Review Workflow 是一套给 **已有 PPT 改版** 的中文 Agent Skill。你指定哪几页要改、哪些内容必须保留，AI 先用真实素材做出可编辑样稿。确认之后，把新页放回原位，沿用原稿的讲者备注，再逐页检查成稿。

> **一次真实汇报中的测试**  
> 26 页底稿，替换第 5、7、16、21 页。用同一渲染器、同一尺寸对比，4 页与确认样稿逐像素一致，另外 22 页与原稿一致。26 页备注均保留。  
> 这是一次静态画面对比，动画和转场仍需在实际演示设备上试播。

## 为什么做这个工具

我们在一次汇报里遇到过一个很具体的问题。样稿上的蓝色标题，合回完整版后变成了紫色。文字没变，图片没丢，但放在一起看，像两套 PPT。

原因藏在主题里。同一个颜色编号，在两份母版上可能代表两种颜色。字体也会随主题变化。这个项目把**固定样稿配色和字体、保留原稿备注、合并后重新渲染**放进了同一套流程。

| 你想保留的 | 合并时怎么处理 |
| --- | --- |
| 已经背熟的讲稿 | 目标页继续使用底稿备注，样稿备注不会覆盖它 |
| 确认过的视觉效果 | 将支持的主题颜色和字体引用转换为具体色值与字体名 |
| 样稿的可编辑性 | 保留原生文字、形状、嵌入图片、动画和转场 |
| 定稿的封面、章节页和结尾 | 只替换指定页，按演示顺序计数，包含隐藏页 |

## 快速开始

**想让 AI 帮你改稿？** 把这句话发给支持安装 Skill 的助手。

> 请从 https://github.com/tang-86/ppt-review-workflow 安装 ppt-review-workflow，检查 Python 和 lxml 是否可用。先告诉我安装结果，暂时不要修改我的 PPT。

也可以手动安装到 Codex 的默认技能目录。

```bash
git clone https://github.com/tang-86/ppt-review-workflow.git ~/.codex/skills/ppt-review-workflow
python -m pip install lxml
```

新开对话，附上原稿和可用素材。需要 SVG 转原生 PPTX 时，可另行安装 [PPT Master](https://github.com/hugohe3/ppt-master)。只合并现成的两份 PPTX，直接用下面的 Python 脚本即可。

## 复制提示词

### ① 先看四页，再决定风格

> 用 $ppt-review-workflow 优化我上传的汇报。先只做第 5、7、16、21 页，依次展示工作方向、团队分工、代表作品和工作反思。活动用实拍，作品用原图，缺少的素材请标出来。交付可编辑样稿和四页总览，先别改全稿。

### ② 保留作品的电影感，让翻页更连贯

> 第 16 页的深蓝色很好看，但和前面的白底落差太大。保留白色页眉、标题位置和页边距，把深蓝收进海报与游戏画面所在的区域。其他三页保持原样。

### ③ 定稿后，只换确认过的页

> 把样稿第 1 至 4 页依次放回原稿第 5、7、16、21 页。保留底稿备注、双标识封面、第 20 页的留白和结束页合照。另存为新文件，逐页比对，告诉我哪些页有差异、哪些动效还没实机验证。

## 合并脚本

已有底稿和样稿时，在仓库根目录用 Python 3.10+ 运行。

```bash
python -m pip install lxml
python -m unittest discover -s tests
python scripts/merge.py original.pptx sample.pptx result.pptx 5 7 16 21
```

最后四个数字按顺序对应样稿的四页。脚本会拒绝重复页码、越界页码、画布尺寸不一致和覆盖已有输出。**渲染比对由使用 Skill 的助手另行执行**，脚本本身只做合并与结构检查。

<details>
<summary><strong>兼容范围与隐私提醒</strong></summary>

- 仅处理可信的普通 PPTX。建议使用空白版式、单一主题样稿、显式背景、原生文本与形状、嵌入式 PNG/JPEG。
- 遇到复杂母版、图表、音视频、外链、特殊主题或占位符，请用原生编辑器处理。目标设备缺少字体时，仍可能出现替换和换行变化。
- 合并后的文件可能保留不再显示的旧媒体和讲者备注。公开分享前请单独检查隐私。
- [单元测试](tests/test_merge.py)使用合成数据。仓库不包含真实汇报原稿和个人照片。

</details>

---

如果它帮你少返工了一次，欢迎点亮 **Star ⭐**。遇到变色、错位或备注丢失，欢迎带上脱敏样例、软件版本和复现步骤[提交 Issue](https://github.com/tang-86/ppt-review-workflow/issues)。
