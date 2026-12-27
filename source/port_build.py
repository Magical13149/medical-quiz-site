#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把题库 DATA + CFG 注入模板，并生成主页目录卡片。

四套老题库：source/data 与 source/config 里那四套（保持原来的 ID、考频不动）。
新题库：放在 source/new-banks/<slug>/data.json + config.json 里，构建时会自动发现；
       会自动补题目 i、补 pian，并出现在主页上（可加 config.home 定制卡片）。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parent
TEMPLATE = ROOT / 'template.html'
HOME_TEMPLATE = ROOT / 'home.template.html'
HOME_META = ROOT / 'home-meta.json'
sys.path.insert(0, str(ROOT))

from medqb_common import assign_ids, validate  # noqa: E402

LEGACY_BANKS = [
    ('xk306', 'data/xy306.data.json', 'config/xk306.json'),
    ('neike', 'data/nk.data.json', 'config/neike.json'),
    ('waike', 'data/wk.data.json', 'config/waike.json'),
    ('shenjing', 'data/neuro.data.json', 'config/shenjing.json'),
]

FIELDS = [
    ('title', 'title'), ('subtitle', 'subtitle'), ('ls_key', 'ls'),
    ('home_note_html', 'homeNote'), ('about_html', 'aboutHTML'),
    ('export_name', 'exportName'), ('real_stat_label', 'realStatLabel'),
    ('real_card_title', 'realCardTitle'), ('real_card_sub', 'realCardSub'),
    ('real_filter_label', 'realFilterLabel'), ('hot_title', 'hotTitle'),
    ('hot_hint', 'hotHint'), ('search_hint', 'searchHint'),
]

NEW_DEFAULTS = {
    'subtitle': '',
    'home_note_html': '题目来自上传材料；答案未逐题核对教材。',
    'about_html': '',
    'ls_key': '',
    'export_name': '',
    'real_stat_label': '道真题',
    'real_card_title': '真题专练',
    'real_card_sub': '带年份/真题标记的题',
    'real_filter_label': '只看真题',
    'hot_title': '考频较高的章节',
    'hot_hint': '按参考权重排序，仅供参考，不是官方考频',
    'search_hint': '搜索题干、选项、解析',
}

PALETTE = ['#2563eb', '#0ea5a4', '#2f855a', '#7c3aed', '#b45309', '#be123c', '#0e7490', '#4f46e5']


def default_config(slug: str, cfg: dict) -> dict:
    cfg = dict(cfg)
    if not cfg.get('title'):
        cfg['title'] = slug + '题库'
    if not cfg.get('subject'):
        cfg['subject'] = cfg['title'].replace('题库', '') or slug
    for key, val in NEW_DEFAULTS.items():
        if not cfg.get(key):
            cfg[key] = val
    if not cfg.get('ls_key'):
        # 新题库默认 key，建议同学自己写一个唯一的 mq_<slug>_v1
        cfg['ls_key'] = 'mq_' + ''.join(ch if ch.isalnum() else '_' for ch in slug.lower()) + '_v1'
    if not cfg.get('export_name'):
        cfg['export_name'] = cfg['subject'] + '错题清单.txt'
    return cfg


SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9_-]*$')


def _make_new_bank(slug, data, cfg, data_rel='', cfg_rel=''):
    if not SLUG_RE.match(slug):
        print('WARN：新题库文件名必须是小写英文/数字（slug），已跳过：', slug)
        return None
    cfg = default_config(slug, cfg or {})
    qs = data.get('q') or [] if isinstance(data, dict) else []
    if not isinstance(qs, list) or not qs:
        print('WARN：新题库没有 q，已跳过：', slug)
        return None
    # 新题库：允许 AI 没给 i；这里统一补。老四套不走这里。
    assign_ids(qs)
    data.setdefault('ch', [])
    for c in data['ch']:
        c.setdefault('p', '未分类')
    if not data.get('pian'):
        data['pian'] = list(dict.fromkeys(c['p'] for c in data['ch'])) or ['未分类']
    for q in qs:
        if isinstance(q.get('c'), int) and q['c'] >= len(data['ch']):
            raise SystemExit(f'{slug}：题目 {q.get("i")} 的章节下标 c 越界')
    return {'slug': slug, 'data': data, 'cfg': cfg, 'is_new': True,
            'data_rel': data_rel, 'cfg_rel': cfg_rel}


def audit_papers(data):
    """校验并统计 data.papers（套卷）；结构有误会直接让构建失败。"""
    papers = data.get('papers') or []
    if not isinstance(papers, list):
        raise SystemExit('papers 必须是数组')
    by_id = {}
    parents = {}
    for q in data.get('q') or []:
        parents[q['i']] = q
        by_id[q['i']] = q
        for ch in q.get('it') or []:
            by_id[ch['i']] = ch
    out = []
    seen = set()
    for p in papers:
        pid = p.get('id')
        if not pid or pid in seen:
            raise SystemExit(f'套卷缺少 id 或 id 重复：{pid!r}')
        seen.add(pid)
        total = auto = subj = pending = 0
        auto_full = 0
        for sec in p.get('sections') or []:
            sec_pts = sec.get('points', 1)
            for it in sec.get('items') or []:
                pts = it.get('points', sec_pts)
                if it.get('g'):
                    parent = parents.get(it['g'])
                    if not parent or not parent.get('it'):
                        raise SystemExit(f'套卷 {pid}：共用题组不存在 {it["g"]}')
                    if not isinstance(it.get('no'), list) or len(it['no']) != len(parent['it']):
                        raise SystemExit(f'套卷 {pid}：题组 {it["g"]} 的 no 与子题数量不一致')
                    nodes = parent['it']
                elif it.get('q'):
                    q = by_id.get(it['q'])
                    if not q:
                        raise SystemExit(f'套卷 {pid}：题目不存在 {it["q"]}')
                    nodes = [q]
                else:
                    raise SystemExit(f'套卷 {pid}：每个 item 需要 q 或 g')
                for node in nodes:
                    total += 1
                    a = node.get('a')
                    if a is None:
                        pending += 1
                    elif isinstance(a, str):
                        subj += 1
                    else:
                        auto += 1
                        auto_full += pts
        out.append({
            'id': pid, 'title': p.get('title', ''),
            'questions': total, 'auto_questions': auto, 'auto_full': auto_full,
            'subjective': subj, 'pending': pending,
            'sections': len(p.get('sections') or []),
        })
    return out


def load_new_banks():
    """支持两种放法：
    1) 单文件：source/new-banks/<slug>.json = {"config": {...}, "data": {...}}
    2) 目录：source/new-banks/<slug>/data.json + config.json
    """
    out = []
    d = ROOT / 'new-banks'
    if not d.exists():
        return out
    for p in sorted(x for x in d.iterdir() if not x.name.startswith('_') and not x.name.startswith('.')):
        try:
            if p.is_dir():
                data_p, cfg_p = p / 'data.json', p / 'config.json'
                if not data_p.exists() or not cfg_p.exists():
                    print('WARN：新题库目录缺少 data.json/config.json，已跳过：', p.name)
                    continue
                data = json.loads(data_p.read_text(encoding='utf-8'))
                cfg = json.loads(cfg_p.read_text(encoding='utf-8'))
                bank = _make_new_bank(p.name, data, cfg, str(data_p.relative_to(ROOT)),
                                      str(cfg_p.relative_to(ROOT)))
            elif p.suffix.lower() == '.json':
                payload = json.loads(p.read_text(encoding='utf-8'))
                bank = _make_new_bank(p.stem, payload.get('data') or {},
                                      payload.get('config') or {}, str(p.relative_to(ROOT)))
            else:
                continue
        except Exception as e:  # 某个坏文件不该拖垮其它题库
            print('WARN：新题库读取失败，已跳过：', p.name, e)
            continue
        if bank:
            out.append(bank)
    return out


def card_html(slug: str, data: dict, cfg: dict, home: dict, idx: int) -> str:
    title = str(home.get('title') or cfg.get('title') or slug)
    icon = str(home.get('icon') or '📚')
    tag = str(home.get('tag') or '')
    desc = str(home.get('desc') or cfg.get('subtitle') or '')
    extra = home.get('extra') or []
    if isinstance(extra, str):
        extra = [extra]
    color = str(home.get('color') or PALETTE[idx % len(PALETTE)])
    soft = str(home.get('soft') or (color + '1f'))
    total, chapters = len(data.get('q') or []), len(data.get('ch') or [])
    esc = lambda s: html.escape(str(s), quote=True)
    chips = [f'<span><b>{total}</b> 题</span>', f'<span><b>{chapters}</b> 章</span>']
    chips += ['<span>' + esc(x) + '</span>' for x in extra]
    tag_html = (f'<span class="tag">{esc(tag)}</span>' if tag else '')
    return (
        f'    <a class="card" href="./{esc(slug)}/" data-key="{esc(slug)}" data-name="{esc(title)}">\n'
        f'      <span class="bar" style="background:{esc(color)}" aria-hidden="true"></span>\n'
        f'      <div class="top"><div class="icon" style="background:{esc(soft)}">{icon}</div>'
        f'<div><h2>{esc(title)}{tag_html}</h2></div></div>\n'
        f'      <div class="meta">{"".join(chips)}</div>\n'
        f'      <p class="desc">{esc(desc)}</p>\n'
        f'      <div class="go">进入题库 →</div>\n'
        f'    </a>'
    )


def main():
    template = TEMPLATE.read_text(encoding='utf-8')
    for token in ('__SUBJECT__', '__CFG__', '__DATA__'):
        if token not in template:
            raise SystemExit('模板里找不到占位符 ' + token)

    home_meta = json.loads(HOME_META.read_text(encoding='utf-8'))
    report = {'generated_at': '2026-12-27', 'banks': {}}
    cards = []
    all_banks = []

    for slug, data_rel, cfg_rel in LEGACY_BANKS:
        data = json.loads((ROOT / data_rel).read_text(encoding='utf-8'))
        cfg = json.loads((ROOT / cfg_rel).read_text(encoding='utf-8'))
        all_banks.append({'slug': slug, 'data': data, 'cfg': cfg, 'is_new': False})

    all_banks += load_new_banks()

    for idx, bank in enumerate(all_banks):
        slug, data, cfg = bank['slug'], bank['data'], bank['cfg']
        qs = data['q']
        all_ids = [q['i'] for q in qs]
        for q in qs:
            all_ids.extend(x['i'] for x in q.get('it') or [])
        dup = len(all_ids) - len(set(all_ids))
        if dup:
            raise SystemExit(f'{slug}: 题目 ID 有 {dup} 个重复')

        vreport, bad = validate(qs)
        paper_report = audit_papers(data)
        types = {}
        for q in qs:
            types[q.get('t')] = types.get(q.get('t'), 0) + 1

        front = {}
        for src_key, dst_key in FIELDS:
            front[dst_key] = cfg.get(src_key, '')
        if not front['realCardSub']:
            front['realCardSub'] = '带年份/真题标记的题'

        page = (template
                .replace('__SUBJECT__', cfg['title'])
                .replace('__CFG__', json.dumps(front, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
                .replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')))
        out = SITE / slug / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding='utf-8')

        report['banks'][slug] = {
            'title': cfg['title'],
            'source_url': cfg.get('source_url'),
            'ls_key': cfg['ls_key'],
            'is_new': bank['is_new'],
            'top_level_questions': len(qs),
            'sub_questions': sum(len(q.get('it') or []) for q in qs),
            'chapters': len(data.get('ch', [])),
            'pians': len(data.get('pian', [])),
            'types': types,
            'id_duplicates': dup,
            'validate_total': vreport['total'],
            'validate_problems': vreport['problems'],
            'validate_duplicate': vreport['duplicate'],
            'validate_real': vreport['real'],
            'validate_case': vreport['case'],
            'validate_with_year': vreport['with_year'],
            'validate_pending': vreport['pending'],
            'preserved_frequency_chapters': sum(1 for c in data.get('ch', []) if c.get('f') is not None),
            'html_bytes': out.stat().st_size,
            'error_blocks': len(bad),
            'papers': paper_report,
        }

        home = home_meta.get(slug) or {}
        if bank['is_new']:
            home = dict(home, **(cfg.get('home') or {}))
        cards.append(card_html(slug, data, cfg, home, idx))
        print(slug, cfg['title'], 'q=', len(qs), 'types=', types, 'problems=', vreport['problems'])

    home_template = HOME_TEMPLATE.read_text(encoding='utf-8')
    total_q = sum(len(b['data'].get('q') or []) for b in all_banks)
    total_ch = sum(len(b['data'].get('ch') or []) for b in all_banks)
    (SITE / 'index.html').write_text(
        home_template
        .replace('__TOTAL__', str(total_q))
        .replace('__BANKS__', str(len(all_banks)))
        .replace('__CHAPTERS__', str(total_ch))
        .replace('__CARDS__', '\n\n'.join(cards)),
        encoding='utf-8')
    report['home'] = {'banks': len(all_banks), 'questions': total_q, 'chapters': total_ch}

    (ROOT / 'port-report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('wrote', ROOT / 'port-report.json', '/', SITE / 'index.html')


if __name__ == '__main__':
    main()
