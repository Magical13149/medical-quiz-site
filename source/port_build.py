#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把同学四套题库的 DATA 原样移植到我们自己最新的 medical-quiz-site 模板。

为什么不直接再跑 build_site.py：
- 同学四套的数据已经有自己的题目 i、章节 c、考频 f/fr/tag 等；重跑 assign_ids 会改题号，
  重跑 attach_frequency 会把神经病学原有的考频改掉。
- 所以这里只做「校验 + 直接注入模板」，不重算、不改动题目数据。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parent
TEMPLATE = ROOT / 'template.html'
sys.path.insert(0, str(ROOT))

from medqb_common import validate  # noqa: E402

BANKS = [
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


def main():
    template = TEMPLATE.read_text(encoding='utf-8')
    for token in ('__SUBJECT__', '__CFG__', '__DATA__'):
        if token not in template:
            raise SystemExit('模板里找不到占位符 ' + token)

    report = {'generated_at': '2026-12-27', 'banks': {}}
    for slug, data_rel, cfg_rel in BANKS:
        data = json.loads((ROOT / data_rel).read_text(encoding='utf-8'))
        cfg = json.loads((ROOT / cfg_rel).read_text(encoding='utf-8'))

        qs = data['q']
        all_ids = [q['i'] for q in qs]
        for q in qs:
            all_ids.extend(x['i'] for x in q.get('it') or [])
        dup = len(all_ids) - len(set(all_ids))
        if dup:
            raise SystemExit(f'{slug}: 题目 ID 有 {dup} 个重复')

        vreport, bad = validate(qs)
        types = {}
        for q in qs:
            types[q.get('t')] = types.get(q.get('t'), 0) + 1

        front = {}
        for src_key, dst_key in FIELDS:
            front[dst_key] = cfg.get(src_key, '')
        # 新模板 realCardSub 必须有值；原来的旧页没有这项时给个稳妥默认。
        if not front['realCardSub']:
            front['realCardSub'] = '带年份/真题标记的题'
        # old pages had no aboutHTML -> let the new template fall back to its generic note
        front['aboutHTML'] = cfg.get('about_html', '') or ''

        html = (template
                .replace('__SUBJECT__', cfg['title'])
                .replace('__CFG__', json.dumps(front, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
                .replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')))
        out = SITE / slug / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding='utf-8')

        report['banks'][slug] = {
            'title': cfg['title'],
            'source_url': cfg.get('source_url'),
            'ls_key': cfg['ls_key'],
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
        }
        print(slug, cfg['title'], 'q=', len(qs), 'types=', types, 'problems=', vreport['problems'])

    (ROOT / 'port-report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('wrote', ROOT / 'port-report.json')


if __name__ == '__main__':
    main()
