# 给同学：怎么用 AI 一起改医学题库站

**网站：** https://magical13149.github.io/medical-quiz-site/  
**仓库：** https://github.com/Magical13149/medical-quiz-site

现在不用自己抠 JSON、翻文件了：把任务交给 AI，让它先读仓库根目录的 [`AI_RUNBOOK.md`](https://github.com/Magical13149/medical-quiz-site/blob/main/AI_RUNBOOK.md) 再动手。第一次先接受仓库邀请；之后每次改完等 1–2 分钟自动上线，网址不变。

## 只需要准备这几样

1. **AI_RUNBOOK.md**：仓库根目录那份给 AI 的操作手册，最重要，先让它读。
2. **你的要求**：改什么、改哪套题库、依据什么、有什么限制（比如要不要保留原题号、能不能删题）。
3. **题目文件**（可选）：PDF / Word / TXT / 已经整理好的 JSON。
4. **仓库地址**：https://github.com/Magical13149/medical-quiz-site

如果 AI 能读网页或仓库，它会自己去看 `source/` 里的数据和模板；如果它只能聊天、不能碰文件，也会按手册给出要保存/上传的文件和一步步操作。

## 直接把这段发给 AI

```text
请接手我的医学题库站：
仓库：https://github.com/Magical13149/medical-quiz-site
网站：https://magical13149.github.io/medical-quiz-site/
先读仓库根目录的 AI_RUNBOOK.md，按里面的方法做。

这次要改：<写清楚要改什么，例如“用附带的 PDF 新建一套药理学题库”或“改内科学某题答案”>
材料：<附上 PDF / Word / JSON；没有就删掉这行>
要求：<例如“保留原题号 / 不要删题 / 先给方案再改”>

如果你没有权限改仓库、或需要我在浏览器里登录，请直接告诉我下一步该点什么；
不要向我索要密码、验证码或 token。
```

也可以把 `AI_RUNBOOK.md`、你的要求、PDF 题目文件一起作为附件发给 AI，再附上上面的仓库地址。仓库里这份 `AI_RUNBOOK.md` 就是专门写给 AI 看的。

可以这样提要求：

- “用附带的 PDF 新建一套 xxx 题库，主页自动加卡片。”
- “把内科学第 xxx 题答案改为 X，依据是材料第 x 页，解析也一起补上。”
- “给目录页加一个 xxx 入口，配色沿用现在的三套主题。”
- “先别改文件，先告诉我准备怎么改、会影响哪些地方。”

## AI 能帮你做什么（AI_RUNBOOK 摘要）

| 你想做的事 | 让 AI 改哪里 | 改完会怎样 |
| --- | --- | --- |
| 改旧题、批量增删改题 / 答案 / 解析 | `source/data/` 下对应题库的 `.data.json` | Actions 自动重建，旧链接不变 |
| 改一套题库的标题、文案、标签、免责声明 | `source/config/` 下对应的 `.json` | 同上 |
| 从 PDF / Word 新建一整套题库 | 新增 `source/new-banks/<slug>.json`（或 `<slug>/data.json` + `config.json`） | 自动生成 `/<slug>/` 新页面，并在主页多一张卡片，不用改 `port_build.py` |
| 给题库加「套卷」整卷模式 | 题库 JSON 的 `data.papers`（老题库放 `source/data/*.data.json` 顶层的 `papers`） | 题库首页/顶栏出现「套卷」：一页向下作答、交卷自动判分 |
| 改页面功能 / 样式 / 配色 | `source/template.html`（题库页）、`source/home.template.html`（目录页） | 四套题库页 / 目录页一起更新 |
| 改主页老四套题库的卡片文案 | `source/home-meta.json` | 主页自动重建 |
| 改提纲模块、上传者分区、9 份精编内容 | `outline/**`（手写静态页，不走 `port_build.py`） | 直接发布；9 份精编的返回菜单细节见 AI_RUNBOOK 第 12 节 |

除了这些，AI 还可以帮你查题、去重、统计题量和答案分布、检查章节映射、生成新题库 JSON，以及改完后的线上抽查。具体规则都写在 `AI_RUNBOOK.md` 里。

## AI 一般会按这个流程做

1. **先读手册、再确认**：读 `AI_RUNBOOK.md`，确认改哪套、改哪些题、依据哪份材料、要不要保留原题号、是否允许删题；答案只从你给的材料里来，不凭记忆猜。
2. **改源文件**：旧题改 `source/data/`，文案改 `source/config/`，新题库放 `source/new-banks/`，模板改 `source/` 里的 HTML；不直接改根目录生成的 `index.html` 和四套 `*/index.html`。大改建议开分支提 PR，小改可以直接改 `main`。
3. **本地检查（有终端和 Python 时）**：跑 `python source/port_build.py`，看总题量/章数变化和 `source/port-report.json` 里的校验统计，再抽查页面；校验只警告不拦构建，有数字异常要停下来问。
4. **提交并上线**：Commit + push 到 `main`（或提 PR 让站主合并），等 GitHub Actions 的 `Rebuild quiz pages` 变绿；约 1–2 分钟后刷新原网址，链接不变。
5. **线上验证**：看题数、章节、卡片、搜索结果、选项判分等有没有变对；如果没权限修改仓库，AI 会按手册给出要上传的文件和精确步骤，不会假装已经提交。

## 几条别踩的红线

- **不要手改生成页**：根目录 `index.html`、`xk306/`、`neike/`、`waike/`、`shenjing/` 里的 `index.html` 都是 `source/` 自动生成的，下次构建会覆盖。
- **不要改这些 key**：旧题库的 `ls_key`（`xk306_v2`、`nk_v1`、`wkt_v1`、`sjbx_v1`）、题号 `i`、章节下标 `c` 和已有考频字段不要乱动；改掉会让做题记录、统计、错题本对不上。新题库的 `ls_key` 要唯一。
- **答案要有依据**：没有答案的题标待核（`u=1`），年份/真题标记没依据就别填；扫描件要 OCR 先确认，别把识别结果直接当准确原文。
- **不动仓库根基**：不要改仓库名，不要删本地 `.git`；这是公开仓库，别传私密文件；AI 不应向你索要密码、验证码或 token。
- **做题记录在各自浏览器里**：没有账号系统，也不做云同步；换设备、清缓存不会跟着走。改题时保留原来的 `ls_key`，大家的记录才不会断。
- **改完网站没变**：先看是不是只改了生成页、是不是还在分支/PR 没合并、Actions 是否还在跑或已经报错；报错原文复制给 AI 最快。

## 开始前：权限 / 没有权限怎么办

- 想让 AI 直接改仓库并上线，需要这个仓库的 Write 权限：把 **GitHub 用户名**发给站主，站主在仓库 **Settings → Collaborators → Add people** 里邀请；你点邮件里的 **Accept invitation**，能进 `source/` 就说明有权限了。没有 GitHub 账号先去 github.com 免费注册。
- 没有权限也能让 AI 干活：让它按 `AI_RUNBOOK.md` 输出要改的文件和步骤，你在 GitHub 网页点 **Add file → Upload files** 上传（只需浏览器，不用装软件），再 Commit changes；或把文件发给站主合并。
- 只改 `outline/**`、README 等非 `source/**` 文件时，不会触发自动重建的 Actions，但 GitHub Pages 仍会直接发布更新，稍等片刻刷新即可。

## 常用链接

- [`AI_RUNBOOK.md`](https://github.com/Magical13149/medical-quiz-site/blob/main/AI_RUNBOOK.md) — 给 AI 的完整操作手册（先让 AI 读这份）
- [`source/new-banks/AI_PROMPT.md`](https://github.com/Magical13149/medical-quiz-site/blob/main/source/new-banks/AI_PROMPT.md) — 从 PDF 整理一套新题库时给 AI 的提示词
- [`source/new-banks/_template.json`](https://github.com/Magical13149/medical-quiz-site/blob/main/source/new-banks/_template.json) — 新题库 JSON 样例
- [Actions 构建状态](https://github.com/Magical13149/medical-quiz-site/actions) — 看 `Rebuild quiz pages` 是否绿色
- [题库网站](https://magical13149.github.io/medical-quiz-site/)

**一句话流程：把 `AI_RUNBOOK.md` + 你的要求 + 题目文件 + 仓库地址交给 AI → AI 改 `source/` → Commit / push → Actions 重建 → 1–2 分钟后刷新原网址。网址不会变。**
