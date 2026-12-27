# 医学题库网站 · 给接手 AI 的完整操作手册

> 读这份文件的 AI：用户会把这份手册、他的要求和题库文件（PDF/Word/JSON）一起给你。
> 请按本手册替他把事情做完；如果你没有文件系统/浏览器/终端权限，就按第 9 节生成给真人执行的操作。
> 更新日期：2026-12-27。

## 0. 先记住三件事

- **网站**： https://magical13149.github.io/medical-quiz-site/
- **仓库**： https://github.com/Magical13149/medical-quiz-site （公开，`main` 分支）
- **权威源文件是 `source/`**。根目录的 `index.html` 和四套 `*/index.html` 都是生成的，**不要手改**，改会被下次构建覆盖。

这是纯静态站：没有后端、没有账号系统。访客的作答/错题/收藏存在各自浏览器的 localStorage。**把“改题库”和“给网站加登录/云同步”分开**；本手册只负责静态站能做的部分。

| 你要做的事 | 改哪里 | 改完会自动怎样 |
| --- | --- | --- |
| 改旧题、批量增删改题 | `source/data/{xy306,nk,wk,neuro}.data.json` | Actions 重建，旧链接不变 |
| 改题目标题/文案/标签 | `source/config/{xk306,neike,waike,shenjing}.json` | 同上 |
| 新建一整套题库 | 新增 `source/new-banks/<slug>.json` | 自动生成新页 + 主页新卡片 |
| 给题库加「套卷」整卷模式 | `source/new-banks/<slug>.json` 或老题库 `data/*.json` 里的 `data.papers` | 首页/顶栏出现「套卷」入口；整卷下滑作答、交卷判分 |
| 改页面样式/功能 | `source/template.html`、`source/home.template.html`、`source/port_build.py` | 同上 |
| 改主页老四套卡片文案 | `source/home-meta.json` | 同上 |

本地（仅站主电脑）：仓库在 `D:\文档\deepseek-harness\default-workspace\projects\quiz-site\site\`，更细的接手信息在 `HANDOFF.md`。

## 1. 仓库结构

```
<仓库根 = 本地 site/ 文件夹>
├─ index.html                 ← 主页目录（自动生成，由 home.template.html 生成）
├─ xk306/index.html           ← 306 题库（自动生成）
├─ neike/index.html           ← 内科学题库（自动生成）
├─ waike/index.html           ← 外科学题库（自动生成）
├─ shenjing/index.html         ← 神经病学题库（自动生成）
├─ outline/index.html          ← 提纲模块总目录（手写静态；4 个分区：宁雨昔 / sanae333 / umikaaaa / 苏定方）
├─ outline/ningyuxi/           ← 宁雨昔的 9 份精编提纲 + 列表页
├─ outline/{sanae333,umikaaaa,sudingfang}/ ← 三个同学空分区
├─ README.md                  ← 给同学看的说明
├─ source/
│  ├─ template.html           ← 所有题库页共用的 HTML/CSS/JS 模板
│  ├─ medqb_common.py         ← 校验等公共函数
│  ├─ port_build.py           ← 唯一构建脚本：读 data + config → 生成 4 页和主页
│  ├─ data/                   ← 四套老题库数据（不要改名）
│  │  ├─ xy306.data.json      ← 西医综合 306
│  │  ├─ nk.data.json         ← 内科学
│  │  ├─ wk.data.json         ← 外科学
│  │  └─ neuro.data.json      ← 神经病学
│  ├─ config/                 ← 四套老题库的页面配置
│  │  ├─ xk306.json / neike.json / waike.json / shenjing.json
│  │  └─ xy306.cfg.json / neuro.cfg.json   （旧配置备份，通常不用动）
│  ├─ home.template.html      ← 主页模板（含 __CARDS__ / __TOTAL__ / __BANKS__ / __CHAPTERS__）
│  ├─ home-meta.json          ← 四套老题库的主页卡片（title/icon/tag/extra/desc/color/soft）
│  ├─ port-report.json        ← 生成结果 + validate() 校验统计（自动写）
│  ├─ sources.json            ← 四套老题库的原站 URL 记录
│  └─ new-banks/              ← 新题库入口（见第 4 节）
│     ├─ AI_PROMPT.md         ← 给 PDF → JSON 的 AI 提示词
│     ├─ _template.json       ← 新题库单文件样例
│     ├─ jingshen.json        ← 精神病学历年真题（5 套卷，含 21/22 级回忆版残卷）
│     ├─ shenjing-xxt.json    ← 神经病学·学习通选择题（1 套卷）
│     └─ README.md
└─ .github/workflows/build.yml ← 自动重建 workflow
```

四套老题库现在：`xk306` 5130 题 / 65 章，`neike` 2074 题 / 57 章，`waike` 4091 题 / 52 章（另有 882 道 `it` 子题），`shenjing` 2795 题 / 19 章。另有新题库 `jingshen` 194 条（另有 40 道 `it` 子题，实际 221 题）/ 13 章、`shenjing-xxt` 204 题 / 13 章。主页 6 套题库，按题组计 14488 题、219 章。

**四个 localStorage key 不能改**：`xk306_v2`、`nk_v1`、`wkt_v1`、`sjbx_v1`。
改 `ls_key` 或改页面路径 = 所有人的作答记录对不上。

## 2. 自动构建是怎么跑的

`.github/workflows/build.yml` 的 `on.push.paths` 只监听 `source/**` 和 workflow。动作：

1. 有人 push 改动了 `source/**` 到 `main`；
2. GitHub Actions `Rebuild quiz pages` 运行 `python source/port_build.py`；
3. 脚本生成：根目录 `index.html`、四套 `*/index.html`、`source/port-report.json`；
4. 若有变化，`github-actions[bot]` 自动 commit 回来（`自动重建页面 [skip ci]`）；
5. GitHub Pages 从 `main / (root)` 发布，**网址不变**，约 1–2 分钟生效。

所以：**只改源文件 → commit → 等 Actions + Pages。** 不要手动去改根目录那五个 index.html。

**手动触发**：仓库 Actions 页 → `Rebuild quiz pages` → Run workflow（`workflow_dispatch` 支持）。改 `source/**` 的 push 才自动触发；改文档/根目录文件不会触发。

**本地重建**（仓库根目录，需要 Python 3.10+，只用标准库）：

```bash
python source/port_build.py
```

它会打印每套的题量、题型、validate() 的 `problems`，并重写上述 5 个 html 和 `source/port-report.json`。本地改了源文件后先跑这个看效果。Windows 的 Python 可以找站主机器上的 `C:\Users\16784\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`，但不是必需路径。

**校验注意**：`validate()` 只给省事警告，不阻止构建。`port-report.json` 的 `validate_problems` 有数字也要看：比如外科原数据就有“结构不全 66、选项异常 10”；不是本次改出来的。新增内容后，确认没有新的大量警告或 repeats。`port_build.py` 会在题目 `i` 重复或章节下标越界时直接报错（Action 变红）。

## 3. 修改旧题库（批量增加 / 删除 / 改题）

### 3.0 先做安全准备

- 先问用户：哪一套（xk306/neike/waike/shenjing）、改哪些题、依据哪份文件、要不要保留原题号、是否允许删题。
- 用 GitHub Desktop 或 git 先同步最新 `main`。
- 大改/批改开分支：`git switch -c edit/<topic>`。只改一两题也可以改 main。
- 永远先备份（git 本身就是备份）：改动前 `git status` 确认干净。
- 绝不凭记忆改答案；答案只能来自用户给的材料。

### 3.1 数据格式（四套老题库）

每个 `source/data/*.data.json` 顶层：`pian`（篇名数组）、`ch`（[{n:章名, p:篇名}]）、`q`（题目数组）。

每一道题 `q[]` 常见字段：

| 字段 | 含义 |
| --- | --- |
| `i` | **唯一 ID**。改题时不要改；新增题要自己给一个本文件里没出现过的 ID |
| `t` | 题型：S 单选、M 多选、J 判断、F 填空、T 名词解释、Q 问答、E 论述、P 配伍 |
| `c` | 章节在 `ch` 里的下标（**从 0 开始**，不是章名） |
| `s` | 题干 |
| `o` | 选项文本数组；主观题 `[]` |
| `a` | 答案：S=选项下标数字（0=A,1=B…）；M=下标数组；J=true/false；F/T/Q/E=答案字符串 |
| `x` | 解析（无则 ""） |
| `e` | 教材原文（无则 ""） |
| `l` | 出处（来源+题号/页码） |
| `r` | 真题标记 1/0（没有依据就 0） |
| `y` | 年份/年级原文（无则 ""） |
| `k` | 病例题 1/0 |
| `g` | 共用题干/配伍组 1/0 |
| `ctx` | 共用题干/病例背景 |
| `it` | 子题数组；每个子题结构和题相同（有唯一 `i`）；没有就 [] |
| `src` | 来源标签数组 |
| `u` | 不确定/待核 1/0 |

四套老数据并不全有所有字段（如内科没有 `src`、`it` 等）；**原样保留即可**；新增题最好补齐主要字段。别改老题目的 `i`/`c` 或既有 `f/fr/tag`（有考频的 306/神经）。`port_build.py` **不会**重算考频。
删除章节时：删除 `ch` 中那项后，后面所有 q 的 `c` 必须重新编号；新增章节：append `{"n":"章名","p":"篇名"}` 到 `ch`，并让 q.c 指向新下标。
改章节名只改 `ch[i].n` 就行。

### 3.2 建议做法（让脚本改，别手抠 JSON）

```python
import json
p = 'source/data/nk.data.json'
d = json.load(open(p, encoding='utf-8'))

# 找题：优先用 i；不知道 i 就按题干文字找，并把候选给用户确认
hits = [q for q in d['q'] if '关键词' in q.get('s', '')]
# 改：
hits[0]['x'] = '新解析'
# 新增：加到 d['q']，必须给全局唯一 i，例如 'nk-new-0001'，c 指向现有 ch 的下标
# 删除：从 d['q'] 过滤掉明确确认的项

json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
```

批量替换时：先统计匹配数；和用户给的数目对不上就**停**，把候选列出来让用户选。不确定性大的同题多版本/单选多答案 → 不要乱改，标 `u=1` 并向用户报告。

常见转换：
- 来源答案是字母 `A-E` → `a` 要把字母转成下标：A→0、B→1…
- 多选题 `a=[0,2,4]`；判断题 `a=true/false`。
- 加新题到老题库：`i` 用带前缀的唯一串（如 `nk-new-0001`，先在整份文件里确认没重复）；`c` 是 0-based 的 `ch` 下标；可选字段填 ""/0/[]。
- 不要手动改 `port-report.json` 里的总数（脚本重新算）。

改完：

1. 运行 `python source/port_build.py`，看总数变化是否等于用户要求的数量；
2. 打开 `source/port-report.json` 看有没有新增 `validate_problems`；
3. 本地可把 `index.html` 打开抽查（或起 `python -m http.server` 看）；
4. `git add source/data/... && git commit -m "…" && git push origin main`（或推分支再 PR）；
5. Actions 绿了后，线上刷新，链接不变。

## 4. 新建一整套题库（主页会自动多一栏）

**最省事的做法：一个文件 = 一整套题库。**

### 4.1 格式

`source/new-banks/<slug>.json`，其中 `<slug>` 是**小写英文/数字/连字符**（如 `yaolixue`）。文件为一整个 JSON：

```json
{
  "config": { "...": "..." },
  "data": { "pian": ["..."], "ch": [{"n": "章名", "p": "篇名"}], "q": [ ... ] }
}
```

- `data.q` 的字段和旧题库同（见 3.1）；新题库**不需要给 `i`**，`port_build.py` 会自动 `assign_ids()`。
- `config` 至少要有 `title`、`subject`、`ls_key`、`home`；其他语义同旧 config：
  `subtitle`、`home_note_html`、`about_html`、`export_name`、`real_stat_label`、`real_card_title`、`real_card_sub`、`real_filter_label`、`hot_title`、`hot_hint`、`search_hint`。
- `config.ls_key` 必须唯一，建议 `mq_<slug>_v1`。
- `config.home` 控制主页卡片：`title`、`icon`(一个 emoji)、`tag`、`extra`(数组)、`desc`、`color`、`soft`。
- 现成样例：`source/new-banks/_template.json`（下划线开头，不会当成题库）。
- 把 PDF 变 JSON 的完整提示词：`source/new-banks/AI_PROMPT.md`。

`port_build.py` 会自动发现 `source/new-banks/*.json`：生成 `site/<slug>/index.html`；在主页加一张卡片；主页上的题数/章数也自动算。**不需要改 `port_build.py` / `index.html` / `home-meta.json`。**

### 4.2 三种执行方式

- **你有文件/终端能力**：把 JSON 写入 `source/new-banks/<slug>.json` → `python source/port_build.py` 本地确认 → commit + push main → 等 Actions 绿；结果：`https://magical13149.github.io/medical-quiz-site/<slug>/`，主页多一张卡片。
- **只有浏览器权限的人类（同学）**：GitHub 仓库 → `source/new-banks/` → **Add file → Upload files** → 上传 `<slug>.json` → Commit changes。等 1–2 分钟。
- **AI 只能输出文本**：按第 9 节给真人可执行的步骤；并把整个 JSON 给他保存/上传。

也支持目录形式 `source/new-banks/<slug>/data.json` + `config.json`（高级用法）。

### 4.3 从 PDF 整理成 JSON 的质量检查

- 题源里**没有答案**的题，`a` 用 `null`、`u` 设 1；不要编答案。没有依据不要把 `r` 设 1 或猜年份。
- 核对：题量、章数、每个 `c` 在 `ch` 范围内、`S` 的 `a` 在 0..len(o)-1、`M` 的 `a` 是有效下标数组、选项至少 4 个（单选）。
- 统计答案字母分布；如果某字母异常集中（比如全是 A），可能是解析错位，先别发布。
- OCR 扫描件不可靠：标 `u=1`；没经用户同意不要用 OCR 数据冒充准确原文。
- 用 `source/new-banks/AI_PROMPT.md` 让 PDF → JSON，默认输出就是合并的 `{config,data}` 一个文件。

## 5. 给模板加新功能 / 改样式

- 题库页模板：`source/template.html`（所有四套共用；里面有 `__SUBJECT__`、`__CFG__`、`__DATA__` 三个占位符，**不能删**）。
- 主页模板：`source/home.template.html`（含 `__CARDS__`、`__TOTAL__`、`__BANKS__`、`__CHAPTERS__`）。
- 数据→页面的脚本：`source/port_build.py`。它只生成，不联网。
- 改完必须 `python source/port_build.py`：能跑通并输出四套题量；浏览器里抽查看原功能（选择判分、多选提交、问答自评、外科配伍、搜索、错题本、手机宽度）。
- 样式/脚本最好只在模板里改；不要动 `data/*.json` 里的 ID、不要动 `ls_key`。
- 大改 → 分支 + PR 让站主看；直接改 main 也可以，Actions 会自动更新。
- 别引入不明第三方脚本/token；不要向 `source/` 里加会偷偷发数据的脚本。

## 6. 版本控制 / 发布步骤（给有终端的人）

先决条件：能写这个仓库（GitHub collaborator Write，或站主本人）。

```bash
git clone https://github.com/Magical13149/medical-quiz-site.git
cd medical-quiz-site
git switch -c edit/<topic>          # 大改时；小改可直接 main
# 改 source/...
python source/port_build.py         # 本地看校验
git diff --stat
git add source/...
git commit -m "简短说明改了什么"
git push -u origin edit/<topic>     # 分支：GitHub 上开 PR；合并到 main 才触发
# 或直接：git push origin main
```

- GitHub Desktop 用法：Add Local Repository → 选仓库文件夹 → 改文件会出现在 Changes → 写 Summary → Commit to main → Push origin。
- Actions 只在 `main` 的 `source/**` 改动时自动跑；分支/PR 本身不会部署。合并后才部署。
- 同步：别人（访客）不需要任何操作，网页刷新就是新版；**网址不变**。
- 不要改仓库名（会改网址 / localStorage 失效）；不要改 `site/.git`。
- 推送被拒绝：先 `git pull --rebase`，别 `push --force`。冲突：保留两者内容或请站主处理。

## 7. 怎么验证成功

- Actions 页：`Rebuild quiz pages` 绿色。它可能自动产生一个 `自动重建页面 [skip ci]` commit（尤其是跨系统行尾/汇总文件有差）。
- `source/port-report.json`：`banks` 内总数/章数/题型是否和用户要的一致；`validate_problems` 不应在新改动的内容中异常增加；`home` 总题数/总章数对。
- 主页：看卡片数量、总题数、新卡片有没有出现（新建时）；点进页面：首页数字对、能点选项判分、搜索有结果。
- 文件名就是 `/slug/`；新题库访问 `https://magical13149.github.io/medical-quiz-site/<slug>/`。
- 等 1–2 分钟还旧内容：看 Actions 是否还在跑；看 Actions 是否失败；最后才考虑刷新缓存。

## 8. 卡住了怎么办（AI/人共用）

| 现象 | 先检查 | 下一步 |
| --- | --- | --- |
| 仓库页面没有铅笔/Add file / 权限被拒 | 是否登录了 GitHub；是否已接受邀请；是不是仓库 collaborator(Write) | 让站主去 **Settings → Collaborators → Add people** 加 GitHub 用户名；接受邀请邮件 |
| 没有 GitHub 账号 | — | 先去 github.com 免费注册；把用户名发给站主，等邀请 |
| Actions 跑红了 | Actions → 最新运行 → 日志；看错误像 JSON 语法/缺 `ch`/`q`/c 越界/id 重复 | 修 JSON/数据，再 commit；把报错原文复制给 AI |
| 提交后网站没变 | 是不是只改了根目录生成页没改 `source/`？是不是在分支/PR 没合并？Actions 是否还在跑？ | 改源文件 / 合并 PR / 等 1–2 分钟 |
| 推送非 fast-forward | 别人先推了 | `git pull --rebase`；不要强推；有冲突请站主 |
| 文件太大无法网页编辑 | GitHub 编辑器提示 | 用 **Add file → Upload files** 上传同名文件，或让站主用 GitHub Desktop |
| 改了文章后发现卡片文案没变 | 老四套改 `source/home-meta.json`；新题库改 JSON 的 `config.home` | `port_build.py` 会重写主页 |
| 需要密码/2FA | — | **AI 绝不索要密码、验证码、token**；让真人自己登录/授权 |
| 不确定某个答案是哪个 | 题源没有 | 不要猜；`u=1` 或先问用户；列出候选让他确认 |

AI 如果卡在权限/验证码：立刻停下，告诉真人**你现在看到哪一步、要点击什么、输入什么（不能是密码）**；最好让真人发截图。不要假称“已经上传/已经提交”。

## 9. 当 AI 不能操作网页时：给真人的精确交底模板

AI 要输出：

```
目标：<一句话>
要上传/修改的文件：<给出完整文件名和内容>
1. 打开 https://github.com/Magical13149/medical-quiz-site
2. 进 source/... 文件夹
3. 点 Add file → Upload files（或选中文件点铅笔）
4. 选 <文件名> → 写 Commit 说明 "<一句>" → Commit changes
5. 等 1–2 分钟；看 Actions 是否绿；刷新 https://magical13149.github.io/medical-quiz-site/
如果你看到 <错误>，截图发我。
```

- 需要让真人登录时：只说“请你在浏览器里登录 GitHub”；**不要**让他把密码/验证码发给你。
- 真人操作前，最好先把要改的源文件内容备份/生成好。
- 若用户仅提供 PDF 且无法运行代码：用第 4 节的 `AI_PROMPT.md` 让 AI（包括你自己）先产出一个 JSON；告诉用户保存成 `<slug>.json`，再按上面上传。

## 10. 每次交付前自检清单

- [ ] 改的是 `source/`，不是生成的根目录页面。
- [ ] 旧题库 `i` 没变、`ls_key` 没变、旧 `f/fr/tag` 没乱动。
- [ ] 新增题有唯一 `i`；删除/增加章节后所有 `q.c` 已重新对齐。
- [ ] 运行过 `python source/port_build.py`（或已 push 等 Actions）。
- [ ] `port-report.json` 题量/章数变化和用户要求一致。
- [ ] 用户确认删除/改答案等高风险操作。
- [ ] 告诉用户：网址不变；访客刷新即可；作答记录仍只在本机。
- [ ] 如果没权限：给出精确的下一步和截图请求，不假装完成。

## 附：当前四套的 `ls_key` / 数据 / 配置

| 目录 / URL | 数据文件 | 配置 | localStorage key |
| --- | --- | --- | --- |
| `xk306/` | `source/data/xy306.data.json` | `source/config/xk306.json` | `xk306_v2` |
| `neike/` | `source/data/nk.data.json` | `source/config/neike.json` | `nk_v1` |
| `waike/` | `source/data/wk.data.json` | `source/config/waike.json` | `wkt_v1` |
| `shenjing/` | `source/data/neuro.data.json` | `source/config/shenjing.json` | `sjbx_v1` |

新题库：`source/new-banks/<slug>.json` → 自动 `ls_key = mq_<slug>_v1`（若 config 没写）。务必自己写一个唯一的 `ls_key`。

## 11. 配色切换（2026-12-27 新增）

- 页面主题：`data-theme` 为 `eye`（护眼，默认）/ `light`（清爽）/ `dark`（夜间），存于 `localStorage["wk-outline-theme"]`，与 9 份精编页共用。
- 题库页主题在 `source/template.html` 的 `:root,html[data-theme="eye"]` / `html[data-theme="light"]` / `html[data-theme="dark"]` 变量；顶栏有 `#themeBtn`（`themeCycle()`）。主页模板和 outline 页也带同样的三套变量和 `themeBtn`。
- 改配色时改这三组变量即可；别删掉 `data-theme` 属性和切换脚本。

## 12. 提纲模块、上传者分区、9 份精编与返回导航（2026-12-27 晚）

### 现在的结构

- `outline/index.html` — 提纲总目录（**手写静态页，不由 `port_build.py` 生成**）。里面有 4 张 `.area` 卡片：宁雨昔、sanae333、umikaaaa、苏定方；还有一个写着「4 个分区」的计数。
- `outline/ningyuxi/index.html` — 宁雨昔的提纲列表页，9 张 `.outline-card`：儿科学、耳鼻喉科学、妇产科学、核医学、精神病学、内科学（完整版）、皮肤性病学、外科学、眼科学。
- `outline/ningyuxi/<原文件名>.html` — 这 9 份「精编」页（原是从 `C:\Users\16784\Desktop\文件夹大合集\大四上提纲\*.html` 拷来的自包含单文件，已注入返回菜单）。**2026-12-27 起图片已外置**：343 张 base64 原图抽成 `outline/ningyuxi/assets/<erke|neike|waike|fuchan|heyixue|pifu|yanke|jingshen|erbihou>/fig-xxx.webp`（q85），`<img>` 带 `loading="lazy" decoding="async"`；9 份 HTML 合计由约 70MB 降到约 2.8MB（内科学完整版 11.6MB→约 0.54MB，耳鼻喉 32.8MB→约 0.26MB），首屏不再等所有图，画笔/按钮能尽快初始化。CSS/JS 仍内联。
- `outline/sanae333/index.html`、`outline/umikaaaa/index.html`、`outline/sudingfang/index.html` — 三个同学的空白占位分区（苏定方的路径是 `sudingfang`）。
- 主页右上 `📝 提纲模块 →` 在 `source/home.template.html` 的 `.outline-entry`，由 `port_build.py` 生成；
- 四套题库页左上角的「←」返回总目录在 `source/template.html` 的 `a.backdir[href="../"]`。

### 改这些地方

1. **给宁雨昔加/换一份提纲**：把新 html 放进 `site/outline/ningyuxi/`，在 `outline/ningyuxi/index.html` 的 `.outline-grid` 里照着现成的 `.outline-card` 加一张卡（`href="./文件名.html"` + 标题/标签/emoji）。如果换的是原文件，务必先看下面「返回菜单」的注意事项。也要把「9 份」文案改对。
2. **新增一个上传者分区**：新建 `site/outline/<slug>/index.html`（可复制 `sanae333/index.html`，把名字/标题换了），在 `outline/index.html` 的 `.areas` 里加一个 `<a class="area" href="./<slug>/">` 卡片，并把「4 个分区」计数改对。分区页顶部要保留「← 返回提纲总目录」链接。
3. **主页的『提纲模块 →』入口**：改 `source/home.template.html`（文字/样式都在这儿）→ 跑 `python source/port_build.py`（会重新生成根目录 `index.html`）→ commit。
4. **题库页左上返回箭头**：改 `source/template.html` 的 `.backdir`/`a.backdir`；跑 `port_build.py` 会同步四套题库页。
5. **提纲页不参与 `port_build.py`**：直接改 `site/outline/**` 的 html → commit/push main。它们不属于 `source/**`，不会触发 Actions，但 Pages 会直接发布。

### 9 份精编页里的「← 返回」菜单（重要）

- 每份精编页顶栏最左都有：`#backnav`（按钮 `#backnavBtn`）→ `#backnavPanel`；对应样式 `<style id="backnavStyle">`、脚本 `<script id="backnavScript">`。这些是在原文件基础上**注入**的，不是原模板自带。
- 一级：↩ 回到上一步（`history.back()`，没有历史时回 `../`）、📝 提纲总目录（`../`）、🧭 刷题总目录（`../../`）。
- 「提纲总目录」悬停/▾ 的二级：宁雨昔、sanae333、umikaaaa、苏定方。
- 二级里的「宁雨昔」悬停/▾ 再在它右边展开三级：9 科（链接 `./文件名.html`；当前页由 JS 标 `is-cur` / `aria-current="page"`）；其余 3 个分区是直接链接。
- 桌面 `:hover` 逐级展开；窄屏用 `.bn-caret` 逐级点开（`.bn-group.open`，≤640px 内联缩进）；`Esc` 或点外面关闭（Esc 同时 blur，避免 `:focus-within` 撑住面板）。
- `.aside-toggle` 在 `#backnavStyle` 里设 `z-index:55`，低于顶栏 `.topbar` 的 60：返回面板/二级展开时会盖住目录收起键，不会浮在菜单上被误触；菜单收起后收起键正常。
- **如果从桌面原件重新覆盖这几个 html，backnav 会被冲掉**。注入/更新脚本：`projects/quiz-site/tools/inject_backnav.js`（幂等，已有块会原地替换；从工作区根目录运行）；验证脚本：`projects/quiz-site/tools/verify_backnav.js`。`tmp/inject_backnav.js` 也有同一份。
- 其它说明：9 份精编页自带的收藏/草稿/笔迹 key 原本就带 `location.pathname` 作 scope，同域名下不会互相串；主题 key `wk-outline-theme` 是故意共用的。别改它们的存储逻辑。
- 9 份 HTML 已外置图片，但仍尽量用脚本/文本替换，别用编辑器全文渲染改坏了；`assets/` 下 343 个 WebP 要随 `outline/ningyuxi/` 一起提交。如果以后又用桌面原件覆盖 HTML，会重新变回内嵌 base64（能跑但很慢），需重跑图片外置：`python projects/quiz-site/tools/extract_outline_images.py`（用 Pillow）；改完用无头浏览器抽查菜单/链接/画笔/图片加载。

## 13. 套卷（整卷模式）与两个新题库（2026-12-27 晚）

### 页面与交互

- 套卷功能在 `source/template.html`。模板里**始终保留「套卷」和「真题与高频考点」两个入口**，互不覆盖：
  - 题库 `data.papers` 非空时，首页「套卷」卡片显示“整卷模式 · N 套”，顶栏出现「套卷」标签，点进是套卷列表；没有 `papers` 时，卡片仍保留并显示“无”，顶栏标签隐藏，不会串用别库的卷子。
  - 「真题与高频考点」入口（`C.realCardTitle`/`C.realCardSub`，`REAL = q.r` 数量）始终保留；有数据时点进 `startSession({r:1})` 刷这些题，没有时卡片显示“无”。`shenjing.json` 的 `real_card_title=真题与高频考点`、45 题；`shenjing-xxt.json` 的 `real=0`，卡片显示“无”。
- 入口：首页「套卷」卡片 / 顶栏「套卷」标签 → 套卷列表（显示年份、题量、自动判分满分、主观题、作答进度）→ 点一套卷进入整卷。
- 整卷是**一页向下作答**（不是单题模式）：所有题目按卷面顺序铺在同一页；顶部有返回、卷名和说明；底部固定条显示「已答 x / y 题 · 交卷并判分」。
- 作答草稿与交卷状态保存在 `localStorage[ls_key].papers`（同旧记录一个 key，`q/f/last` 结构不动）。刷新不丢；交卷后客观题自动判分，并把作答写入原本的 `ST.q` 错题/统计；「再做一遍」只清本卷作答/自评/成绩，不撤销已写入错题/统计的记录。
- 客观题：单选、多选、判断、B1 配伍子题（`a` 为数字/数组/布尔值）自动判分，多选按“全对才得分”。主观题（`a` 为字符串，如问答题）不自动判分：交卷后显示参考答案，由用户点“记住了/没记住”自评。
- **纯主观题/回忆卷**（如 21/22 级残卷）：整卷无自动判分题，卷面/卡片显示“主观题自评”而不是“0 / 0 分”；交卷后显示“主观题自评卷”，每题列参考答案并自评。`sections[].points` 可写 `null`（不显示每题分值）。
- A3 共用题干、B1 共用备选答案沿用 `g=1` 父题 + `it` 子题的旧结构；整卷里父题按组展示（共用题干框/共用备选答案框），子题按 `it` 顺序逐题计分。
- `a` 为 `null` 的题（待核/缺答案）在套卷里不计入自动判分，标“待核”。

### `data.papers` 格式

```json
"papers": [
  {
    "id": "2021A",
    "title": "2021级五年制临床医学本科《精神病学》试卷（A卷）",
    "short": "2021级 A 卷",
    "year": "2021级",
    "note": "卷尾附参考答案；卷面满分 100，自动判分统计客观题 80 分，问答题自评。",
    "sections": [
      {
        "title": "一、单项选择题（A1型，第1～32题）",
        "kind": "S",
        "points": 1,
        "items": [
          {"q": "q0000", "no": 1, "points": 1},
          {"g": "q0032", "no": [33, 34, 35, 36, 37], "points": 1}
        ]
      }
    ]
  }
]
```

- `q`：独立题 ID（`D.q` 里的一级题）；`g`：共用题组父题 ID（该题必须有 `it` 子题）；二选一。
- `no`：卷面题号；独立题给数字，题组给与 `it` 等长的数字数组。`points`：每题/每个子题分值；省略 `points` 字段时默认 1，写成 `null` 表示不显示/不计分（回忆版主观卷用）。
- `port_build.py` 的 `audit_papers()` 会校验卷 id 唯一、题目/题组引用存在、题组 `no` 数量匹配；出错会直接让构建失败。`source/port-report.json` 的 `banks.<slug>.papers` 会记录每套卷的题量、自动判分满分、主观题数、待核数。
- 新题库直接把 `papers` 放在 `source/new-banks/<slug>.json` 的 `data` 里即可（`port_build.py` 会原样带入页面）；老题库如确实需要，可放 `source/data/<bank>.data.json` 顶层（不改旧 `q/ch/pian`）。**不同题库的套卷只引用本库的题，绝不能把新题库的卷子挂到另一个题库上**；目前老四套的 `papers` 都为空，旧神经病学首页保持原样（保留“真题与高频考点”45 题）。
- 新增题库的 `i` 由 `assign_ids()` 按 `q` 数组顺序重写为 `q0000…`；`papers` 里的 `q`/`g` 必须引用重写后的 ID。子题 ID 形如 `q0000-0`。编写新卷时建议先从 `q` 数组顺序算出 ID 再写 `papers`。

### 本次新增的两个题库

- `source/new-banks/jingshen.json`（`ls_key = mq_jingshen_v1`，主页卡片「精神病学历年真题」）：
  - 来源：《精神病学历年真题.pdf》。收录 2021 级五年制临床医学本科《精神病学》A 卷（72 单选 + 4 多选 + 2 问答；卷尾参考答案）、2019 级期末原卷（88 单选 + 4 多选；题后括号答案），以及 PDF 第 1–3 页有具体年级的 21/22 级回忆版残卷（21 级 5+3：23 题；22 级 5+3：24 题；22 级五临：4 题，仅简答）。
  - 数据结构：194 条一级题（127 单选 + 6 配伍题组父题 + 8 多选 + 53 问答）+ 40 道 A3/B1 子题，实际 221 题；13 章 / 4 篇；最后 1 章「历年回忆版考点（不完整）」收 51 道回忆版问答。
  - 套卷（5 套）：`2021A`（78 题，自动判分 80 分，2 道问答各 10 分）、`2019`（92 题，自动判分 92 分；原卷缺 88/89/91 题干或选项、缺 92–96 题，未收录并在 `note` 里写明）、`21_53`（21 级 5+3 回忆版，23 题，全部主观自评）、`22_53`（22 级 5+3 回忆版，24 题）、`22_wl`（22 级五临回忆版，仅 4 道简答）。
  - **残卷规则**：有具体年级的回忆版即使题干/选项不全也编入套卷；统一整理为考点问答（`t:Q`），参考答案按原回忆线索/教材整理，全部 `u:1`；`points:null`，不自动判分，交卷后显示参考答案 + 自评。回忆版原题带有选项的（如 21 级第 21 题）把选项写进题干并在答案里给出对应选项。
  - 2019 原卷第 63 题原卷把第五个选项也印成 D；按答案 E 把第二个 D 视为 E，已在 `x` 说明并标 `u=1`。
  - 校验：`validate_problems` 里 7 条“结构不全”是 7 个 A3 共用题干父题（本身无选项，占位结构），子题均有效；其余为 0。
- `source/new-banks/shenjing-xxt.json`（`ls_key = mq_shenjing_xxt_v1`，主页卡片「神经病学·学习通选择题」）：
  - 来源：《神经病学学习通选择题.docx》（209 道原始单选，标题「神经病学作业单选题」）。按题干去重后 204 道；其中 203 道沿用现有 `/shenjing/` 的学习通条目及答案，Docx 第 179 题（Alzheimer 病治疗不包括）现库缺失，按网络同题答案 C（化疗）补入并标 `u=1`，解析里注明。
  - 13 章 / 7 篇，1 套卷 `xxt`（204 题，自动判分 204 分），全部标“待核”。`about_html` 说明它与旧神经病学题库中学习通题目重复、单独成区方便集中刷。
- 现有 `shenjing`（`source/data/neuro.data.json`、`source/config/shenjing.json`、`source/home-meta.json`）：**完全没动**（旧 2795 题 / 19 章 / ID / `ls_key=sjbx_v1` 不变，`papers` 为空，首页仍保留“真题与高频考点 45 题”和原描述）。学习通套卷只属于 `shenjing-xxt` 新题库，不挂到旧神经病学；之前那次误挂已撤回。

### 修改/验证

- 重新生成：`python source/port_build.py`（会写 6 套题库页面、主页、`port-report.json`）。
- 无头验证：`node projects/quiz-site/tools/verify_papers.js`（5 套卷列表、21/22 级残卷与主观自评卷、2021 A 卷整卷渲染/作答/交卷判分/刷新保留/重做、2019 卷缺题说明与 63 题修复、旧神经病学“真题与高频考点”仍在且套卷显示“无”/不串库、学习通新题库 204 题套卷、无套卷题库回归、旧单题模式、390px 无横向溢出）；另跑 `verify_port_site_cdp.js` 确认旧四套不回归。
- 预览截图：`preview/papers-list.png`、`paper-2021-top.png`、`paper-2021-result.png`、`paper-2021-mobile.png`、`paper-recall-22_53.png`。
