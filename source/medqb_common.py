#!/usr/bin/env python3
"""医学题库解析公共函数。

所有来源解析器（附一/协和/阶段卷/名解问答……）都从这里取清洗、答案块、
页码定位、去重、校验、ID 与考频计算能力，避免每个项目重写一遍正则。

只依赖标准库。
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter

CJK = r'一-鿿'
LETTERS = 'ABCDEFGH'


# ---------------------------------------------------------------- 文本清洗

def clean_text(s: str) -> str:
    """合并空白；去掉中文字符之间因 PDF 排版插入的空格。"""
    s = re.sub(r'\s+', ' ', s or '').strip()
    s = re.sub(r'(?<=[' + CJK + r'，。；：、（）])\s+(?=[' + CJK + r'，。；：、（）])', '', s)
    s = re.sub(r'\s+([，。；：、）])', r'\1', s)
    return s.strip()


def strip_tail(s: str) -> str:
    """截掉题干/选项尾部混入的下一题号或题型标题。"""
    s = re.split(r'\s\d{1,3}\s*[．.]\s*(?=[' + CJK + r'])', s)[0]
    s = re.split(r'\s*[一二三四五六七八九十]+[、.]\s*[A-Z0-9、和]+\s*型?题', s)[0]
    s = re.split(r'\s*[\(（]\s*\d{1,3}\s*[～~\-—]\s*\d{1,3}\s*题共用', s)[0]
    return s.strip()


def split_opts(s: str, max_letter: str = 'H'):
    """按 A-H 切分选项，允许字母乱序/无顿号；返回按字母排序的列表。

    识别不到至少 3 个选项时返回 None。调用方应再做选项长度校验。
    """
    n = LETTERS.index(max_letter) + 1
    pat = re.compile(r'([A-H])(?=[\s、.．]*[' + CJK + r'A-Za-z0-9(（])')
    cands = []
    for m in pat.finditer(s):
        l = m.group(1)
        if l > max_letter:
            continue
        if m.start() > 0:
            prev = s[m.start() - 1]
            # 前一个字符仍是英文字母时，多半是单词内部字母（如 COPD A）
            if prev.isascii() and prev.isalpha():
                continue
        cands.append((l, m.start(), m.end()))
    if len(cands) < 3:
        return None
    first = {}
    for l, st, en in cands:
        first.setdefault(l, (st, en))
    order = sorted(first.items(), key=lambda kv: kv[1][0])
    opts = {}
    for i, (l, (st, en)) in enumerate(order):
        end = order[i + 1][1][0] if i + 1 < len(order) else len(s)
        opts[l] = re.sub(r'^[\s、.．]+', '', s[en:end]).strip(' ;；,，。')
    if len(opts) < 3:
        return None
    last = LETTERS.index(order[-1][0])
    return [opts.get(ch, '') for ch in LETTERS[:last + 1]]


def cut_stem_at_options(stem: str, opts) -> str:
    """题干里混入 A 选项起始时，从第一个选项标记处截断。"""
    if not opts or len(opts) < 3:
        return stem
    m = re.search(r'(?:^|\s)A(?=[\s、.．]*[' + CJK + r'A-Za-z0-9(（])', stem)
    if not m:
        m = re.search(r'A[、.．]\s*[' + CJK + r'A-Za-z0-9]', stem)
    if m and m.start() > 0:
        return stem[:m.start()].strip(' ;；,，。')
    return stem


SHARED_RE = re.compile(
    r'[\(（]\s*\d{1,3}\s*[～~\-—]\s*\d{1,3}\s*题?\s*共用(?:备选答案|题干)?[^）)]*[\)）]'
)


def clean_shared_marker(stem: str) -> str:
    """处理“（41～43 题共用题干）”：后面若还有子问题，用冒号拼成上下文。"""
    m = SHARED_RE.search(stem)
    if not m:
        return stem
    tail = stem[m.end():].strip()
    stem = stem[:m.start()].rstrip()
    return stem + ('：' + tail if tail else '')


def clean_choice_stem(stem: str, num=None) -> str:
    """选择题题干的统一清洗：共用标记、题型尾巴、尾部残留答案字母。"""
    stem = clean_shared_marker(stem)
    stem = re.sub(r'\s*[一二三四五六七八九十]+[、.]\s*[A-Z0-9、和]+\s*型?题.*$', '', stem)
    stem = strip_tail(clean_text(stem))
    stem = re.sub(r'[：:]\s*[A-H]\s*$', '', stem).strip()
    return stem


def clean_option(o: str, next_num=None) -> str:
    o = clean_text(o)
    if next_num is not None:
        # 选项尾部混入“6 冠状动脉造影……”这类下一题号+中文
        o = re.split(
            r'\s' + str(next_num) + r'\s*[．.、]?\s*(?=[' + CJK + r'])', o
        )[0]
    return strip_tail(o).strip(' ;；,，。')


def norm(s: str) -> str:
    """去空白与标点，用于匹配、去重、页码检索。"""
    return re.sub(r'[\s，。；：、（）()“”"\'’‘·—\-\[\]【】]', '', s or '')


# ---------------------------------------------------------------- 答案解析

def parse_answer_text(text: str) -> dict:
    """从一段答案文本提取 {题号: 字母}。

    兼容：
      1.E / 1、E / 1 E
      1~7：BCABDEB / 1-5BDABD / 1～7 BCABDEB
    先抓显式题号，再展开区间；先出现的映射不被覆盖。
    """
    pairs = {}

    def put(n, ch):
        if ch and ch in LETTERS:
            pairs.setdefault(int(n), ch)

    for m in re.finditer(r'(\d{1,3})\s*[.．、]\s*([A-H])(?![A-Za-z])', text):
        put(m.group(1), m.group(2))
    for m in re.finditer(r'(\d{1,3})\s+([A-H])(?![A-Za-z])', text):
        put(m.group(1), m.group(2))
    for m in re.finditer(
        r'(\d{1,3})\s*[-－—~～至]{1,3}\s*(\d{1,3})\s*[：:]?\s*([A-H\s]+)', text
    ):
        a, b = int(m.group(1)), int(m.group(2))
        letters = re.sub(r'\s', '', m.group(3))
        for i, ch in enumerate(letters):
            if a + i <= b:
                put(a + i, ch)
    return pairs


def inline_answer(stem: str):
    """题干中残留的行内答案，如“……是（B）”。返回 (答案或None, 去掉答案的题干)。"""
    m = re.search(r'[\(（]\s*([A-H])\s*[\)）]', stem)
    if not m:
        return None, stem
    ans = m.group(1)
    cleaned = re.sub(r'[\(（]\s*[A-H]\s*[\)）]', '', stem).strip()
    return ans, cleaned


# ---------------------------------------------------------------- PDF 页码

def build_page_cache(pdf_path: str, out_json: str) -> list:
    """用 pdftotext 逐页抽文本并缓存为 JSON 数组（下标 0 = 第 1 页）。"""
    import subprocess
    pages = []
    info = subprocess.run(['pdfinfo', pdf_path], capture_output=True, text=True)
    n = 0
    m = re.search(r'Pages:\s*(\d+)', info.stdout)
    if m:
        n = int(m.group(1))
    for i in range(1, n + 1):
        r = subprocess.run(
            ['pdftotext', '-f', str(i), '-l', str(i), '-enc', 'UTF-8', pdf_path, '-'],
            capture_output=True, text=True,
        )
        pages.append(r.stdout or '')
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(pages, f, ensure_ascii=False)
    return pages


def find_page(pages, stem: str, opts=None, start: int = 0):
    """按题干前 12 个归一化字符找页；首选项前 8 字命中加权。找不到返回 None。"""
    if not pages:
        return None
    key = norm(stem)[:12]
    if len(key) < 6:
        return None
    opt_key = norm(opts[0])[:8] if opts else ''
    cands = []
    for i, pg in enumerate(pages):
        n = norm(pg)
        if key in n:
            score = 2 if (opt_key and opt_key in n) else 1
            cands.append((score, i + 1))
    if not cands:
        return None
    cands.sort(key=lambda x: (-x[0], abs(x[1] - start) if start else x[1]))
    return cands[0][1]


# ---------------------------------------------------------------- 校验/去重/ID

def choice_problem(q: dict, min_opts: int = 4):
    """返回选择题被丢弃的原因；合格返回 None。q 需含 s/o/a。"""
    stem = (q.get('s') or '').strip()
    opts = q.get('o') or []
    a = q.get('a')
    if len(stem) < 4 or len(opts) < min_opts or a is None:
        return '结构不全'
    if not isinstance(a, int):
        return '答案类型错误'
    if a >= len(opts) or a < 0:
        return '答案越界'
    if any(len(str(o)) < 2 for o in opts):
        return '选项异常'
    return None


def dedupe_key(q: dict) -> str:
    return norm(q.get('s', ''))[:60] + '|' + '|'.join(
        norm(o)[:12] for o in (q.get('o') or [])[:3]
    )


def assign_ids(qs: list, prefix: str = 'q'):
    for i, q in enumerate(qs):
        q['i'] = f'{prefix}{i:04d}'
        for j, sub in enumerate(q.get('it') or []):
            sub.setdefault('i', f'{prefix}{i:04d}-{j}')
    return qs


def validate(qs: list):
    """汇总校验报告。返回 (报告dict, 异常题列表)。不修改题目。"""
    problems = Counter()
    bad = []
    seen = {}
    dup = 0
    type_count = Counter(q.get('t') for q in qs)
    for q in qs:
        t = q.get('t')
        if t == 'S':
            reason = choice_problem(q)
            if reason:
                problems[reason] += 1
                bad.append({'reason': reason, 's': (q.get('s') or '')[:80], 'l': q.get('l', '')})
                continue
        elif t in ('T', 'Q', 'E', 'F'):
            if len(q.get('s') or '') < 2 or len(str(q.get('a') or '')) < 5:
                problems['主观题题干或答案过短'] += 1
                bad.append({'reason': '主观题不完整', 's': (q.get('s') or '')[:80], 'l': q.get('l', '')})
                continue
        key = dedupe_key(q) if t == 'S' else norm(q.get('s', ''))[:60]
        if key in seen:
            dup += 1
            continue
        seen[key] = 1
    return {
        'total': len(qs),
        'types': dict(type_count),
        'duplicate': dup,
        'problems': dict(problems),
        'real': sum(1 for q in qs if q.get('r')),
        'case': sum(1 for q in qs if q.get('k')),
        'with_year': sum(1 for q in qs if q.get('y')),
        'pending': sum(1 for q in qs if q.get('u')),
    }, bad


# ---------------------------------------------------------------- 章节归一

def fuzzy_chapter(raw: str, pian_chapters: dict, pian_hint: str = None):
    """把来源章名映射到标准章名。

    精确（去空格）→ 双向包含；pian_hint 限定在某一篇内匹配。
    返回 (pian, chapter) 或 (None, None)。
    """
    name = re.sub(r'\s+', '', raw or '')
    if not name:
        return None, None
    pians = [pian_hint] if pian_hint else list(pian_chapters)
    for p in pians:
        for c in pian_chapters.get(p, []):
            cn = re.sub(r'\s+', '', c)
            if cn == name:
                return p, c
    for p in pians:
        best = None
        for c in pian_chapters.get(p, []):
            cn = re.sub(r'\s+', '', c)
            if name in cn or cn in name:
                if best is None or len(cn) > len(re.sub(r'\s+', '', best)):
                    best = c
        if best:
            return p, best
    return None, None


def compact_chapters(pian_order: list, pian_chapters: dict, used: set):
    """只保留实际有题的章，生成 ch=[{n,p}] 与 (pian,chapter)->index。"""
    order = [(p, c) for p in pian_order for c in pian_chapters.get(p, []) if (p, c) in used]
    index = {pc: i for i, pc in enumerate(order)}
    chapters = [{'n': c, 'p': p} for p, c in order]
    pians = [p for p in pian_order if any(cp[0] == p for cp in order)]
    return chapters, pians, index


# ---------------------------------------------------------------- 考频

DEFAULT_WEIGHTS = {
    # q.src 拼接文本命中正则 -> 权重（取最高一条）
    'source_rules': [
        ['历年|真题|试卷|考题|阶段考试', 3.0],
        ['附一|协和|题库|习题', 2.0],
    ],
    'grade': 3.0,      # 有年级/年份标注 y
    'real': 2.0,       # r=1
    'case': 0.5,       # 病例背景 k=1
    'group': 0.5,      # 共用题干 g
}


def question_score(q: dict, w: dict) -> float:
    score = 0.0
    src = ' '.join(q.get('src') or []) + ' ' + (q.get('l') or '')
    for pat, val in w.get('source_rules', []):
        if re.search(pat, src):
            score = max(score, float(val))
    if q.get('y'):
        score += float(w.get('grade', 0))
    if q.get('r'):
        score += float(w.get('real', 0))
    if q.get('k'):
        score += float(w.get('case', 0))
    if q.get('g'):
        score += float(w.get('group', 0))
    return score


def attach_frequency(data: dict, weights: dict = None):
    """给每章写 f（0-100 归一）、fr（真题/年级题数）和 tag（高频/中频）。

    这是多信号参考权重，不是官方考频；页面与进度文档必须保留该声明。
    """
    w = weights or DEFAULT_WEIGHTS
    chs = data['ch']
    scores = [0.0] * len(chs)
    real_n = [0] * len(chs)
    for q in data['q']:
        c = q.get('c')
        if not isinstance(c, int) or c >= len(chs):
            continue
        scores[c] += question_score(q, w)
        if q.get('r') or q.get('y'):
            real_n[c] += 1
    mx = max(scores) if scores else 0
    for i, c in enumerate(chs):
        f = round(100 * scores[i] / mx) if mx else 0
        c['f'] = f
        c['fr'] = real_n[i]
        if f >= 60:
            c['tag'] = '高频'
        elif f >= 30:
            c['tag'] = '中频'
        else:
            c.pop('tag', None)
    return data


def load_json(path, default=None):
    if not os.path.exists(path):
        return [] if default is None else default
    with open(path, encoding='utf-8') as f:
        return json.load(f)
