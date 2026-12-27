# 新增一整套题库（不用改代码）

1. 把 PDF 交给 AI，连同 [`AI_PROMPT.md`](AI_PROMPT.md) 里的提示词一起。让 AI 输出**一个 JSON**：`{"config": {...}, "data": {...}}`。
2. 把 JSON 存成小写拼音的 `<slug>.json`（例如 `yaolixue.json`）。
3. 在 GitHub 打开这个 `source/new-banks/` 文件夹 → **Add file → Upload files** → 拖入这个 JSON → 写一句说明 → **Commit changes**。
4. 等 1–2 分钟。GitHub Actions 会：
   - 自动生成 `site/<slug>/index.html`（新的刷题页）；
   - 自动在主页加一张卡片（题数、章数、简介都从你给的文件里来）。
   - 无需改 `port_build.py`、`index.html` 或 workflow。

**用到的字段**在 [`AI_PROMPT.md`](AI_PROMPT.md) 里写全了；`config.home` 可以控制主页卡片的标题、emoji、标签、简介、颜色：
```json
"home": {"title": "药理学", "icon": "💊", "tag": "新题库", "extra": ["8 章"], "desc": "一句话介绍", "color": "#2563eb", "soft": "rgba(37,99,235,.12)"}
```
不写 `home` 也可以，会自动用 `config.title` 和 `config.subtitle` 当标题/简介。

规则：
- 文件名就是网址路径：`<slug>.json` → `https://magical13149.github.io/medical-quiz-site/<slug>/`
- 只用小写英文/数字/`-`/`_`；不要中文或空格；不要以 `_` 开头（那是模板）。
- `config.ls_key` 一定要唯一（建议 `mq_<slug>_v1`），不然别人的答题记录会串。
- 同一个 slug 再上传一次 → 覆盖该题库页面。
- 范例文件：`_template.json`（`_` 开头，不会被网站收录）。
- 套卷（可选）：在 `data` 里加 `"papers": [...]`，题库首页/顶栏会出现「套卷」整卷模式（一页向下作答、交卷自动判分）。单个套卷的写法、`q/g/no/points` 字段和计分规则见仓库根 [`AI_RUNBOOK.md`](../../AI_RUNBOOK.md) 第 13 节；没有 `papers` 就保持旧界面。

更高级的放法：建 `source/new-banks/<slug>/data.json` 和 `config.json` 两个文件也可以（脚本都认）。日常建议直接用上面的单文件。
