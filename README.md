# 给同学：怎么一起改医学题库站

**网站：** https://magical13149.github.io/medical-quiz-site/
**仓库：** https://github.com/Magical13149/medical-quiz-site

如果需要把任务交给别的 AI（比如让 AI 从 PDF 生成新题库），把仓库根目录的 `AI_RUNBOOK.md` 一起给它。只需要浏览器，不用装软件。第一次先接受邀请，之后每次改完“等一下”就自动上线。

## 第一次：接受邀请

1. 把 **GitHub 用户名**发给站主，让他把你加进仓库。没有 GitHub 账号的话，先去 github.com 免费注册一个。
2. 收到邀请邮件（或者站主发来的邀请链接）后，点 **Accept invitation**。
3. 打开仓库，能点进 `source` 文件夹就说明有权限了。

## 改一道题 / 改一句文案

1. 打开 `source/data/` 文件夹，点要改的那套题库：
   - 西医综合 306 → `xy306.data.json`
   - 内科学 → `nk.data.json`
   - 外科学 → `wk.data.json`
   - 神经病学 → `neuro.data.json`
2. 点右上角的 **铅笔图标**（Edit this file），按 `Ctrl+F` 搜题干或题号。
3. 改完点右上角 **Commit changes...** → 写一句“改了什么”（例如：改动第 123 题答案）→ 再点 **Commit changes**。
4. 等 1–2 分钟，刷新网站；也可以到仓库 **Actions** 页，看见 `Rebuild quiz pages` 变成绿色就说明好了。

## 上传改好的文件

1. 先点进要放的位置（例如 `source/data`），再点 **Add file → Upload files**。
2. 把文件拖进去。**覆盖旧题**时要同名同位置；新加文件就放在对应文件夹里。
3. 底部写一句“改了什么” → **Commit changes** → 等 1–2 分钟刷新网站。

## 从 PDF 新建一整套题库（主页会自动多一栏）

1. 把 PDF 连同 [`source/new-banks/AI_PROMPT.md`](https://github.com/Magical13149/medical-quiz-site/blob/main/source/new-banks/AI_PROMPT.md) 的提示词一起交给 AI，让它输出**一个 JSON**（里面含 `config` 和 `data`）。
2. 把 JSON 存成小写拼音文件名，例如 `yaolixue.json`。
3. 在 GitHub 打开 `source/new-banks/` → **Add file → Upload files** → 拖入这个 JSON → **Commit changes**。
4. 等 1–2 分钟。Actions 会自动生成新题库页 `/<文件名>/`，并在主页自动多一张卡片（题数、章数、简介都从你的 JSON 里取）。

想改主页卡片的名字、emoji、标签、简介：改 JSON 里的 `config.home`。可以照 `source/new-banks/_template.json` 的格式；所有字段在 AI 提示词里写全了。主页自动生成，**不需要手改 index.html**。

## 改功能 / 改样式

- 页面外壳（样式、按钮、脚本）都在 `source/template.html`。
- 把数据灌进模板的脚本是 `source/port_build.py`。
- 目录页模板是 `source/home.template.html`；四套老题库的卡片文案在 `source/home-meta.json`，新题库的卡片在它 JSON 的 `config.home` 里。
- 大改建议先开一个分支（**Create a new branch**），改完提 **Pull request** 让站主检查后再合并。只是一两道小题就不用这么麻烦，直接 commit 到 main 就行。

## 注意

- 不要直接改根目录 `index.html`，也不要改 `xk306/`、`neike/`、`waike/`、`shenjing/` 里的 `index.html`：那些是自动生成的，下次构建会覆盖。要改题，改 `source/data/`；要改目录页，改 `source/home.template.html`。
- 不要改 `source/config/*.json` 里的 `ls_key`（`xk306_v2`、`nk_v1`、`wkt_v1`、`sjbx_v1`）——会让大家的答题记录对不上。
- 这是公开仓库，任何拿到链接的人都能看到题目；别把私密文件传进去。改坏了也不用怕，GitHub 有历史记录，可以恢复。

**一句话流程：改 `source/` → Commit changes → 等绿色勾 / 1–2 分钟 → 刷新原网址。网址不会变。**
