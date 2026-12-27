#!/usr/bin/env node
/**
 * 四套移植题库的模板配置。
 * - 西医综合、神经病学：直接沿用原站 CFG 的文案与 localStorage key（改成 snake_case 字段名）
 * - 内科学、外科学：原站是旧版模板（没有 CFG），文案从原页面抓取后按新模板字段重建；
 *   ls_key 仍是原来的 nk_v1 / wkt_v1，题号/答案/章节数据原样保留。
 */
const fs = require('fs');
const path = require('path');

const root = __dirname;
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const out = {};

function fromCfg(name, cfg, subject, source) {
  out[name] = {
    subject,
    title: cfg.title,
    subtitle: cfg.subtitle,
    ls_key: cfg.ls,
    home_note_html: cfg.homeNote,
    about_html: cfg.aboutHTML,
    export_name: cfg.exportName,
    real_stat_label: cfg.realStatLabel,
    real_card_title: cfg.realCardTitle,
    real_card_sub: cfg.realCardSub,
    real_filter_label: cfg.realFilterLabel,
    hot_title: cfg.hotTitle,
    hot_hint: cfg.hotHint,
    search_hint: cfg.searchHint,
    source_url: source,
  };
}

fromCfg('xk306', read(path.join(root, 'config', 'xy306.cfg.json')), '西医综合 306', 'https://4mtydrxkdep34.doubao.link/app/app_17mrm7j30y6');
fromCfg('shenjing', read(path.join(root, 'config', 'neuro.cfg.json')), '神经病学', 'https://4mtydrxkdep34.doubao.link/app/app_17mre4c8kqy');

out.neike = {
  subject: '内科学',
  title: '内科学题库',
  subtitle: '八大系统 · 按章节与题型整理的刷题本（附一题库 / 协和题库 / 历年名解问答 / 阶段考试）',
  ls_key: 'nk_v1',
  home_note_html: '题目整理自内科学材料：附一题库（8 篇 51 章，逐章答案）、协和分章习题、历年名解问答、03.25 阶段考试。每题标了原书章节、题号和 PDF 页码，可回原文件核对。<br>《内科学》精选 300 题是扫描版、无文字层，本次未逐题录入；《福建医科大学历年考题》只列了题型与考点、没有答案，也未录入题目。',
  about_html: '<b>题量：</b>2074 道，分 57 章 8 篇；带病例背景的 384 道，标注了年级来源的历年名解/问答 73 道。<br><b>来源：</b>福医大内科学选择题题库（附一题库 8 篇，逐章附答案；PDF 111 页）、协和分章习题、内科学历年名解问答（09—14 级）、03.25 内科阶段考试（60 题）。<br><b>出处：</b>每题下方写有原书章节与题号，多数附 PDF 页码，可回原文件核对。<br><b>未收录：</b>《内科学》精选 300 题（扫描版、无文字层）与《福建医科大学历年考题》（只有题型与考点、无答案）未逐题录入。<br><b>记录只在本机：</b>作答、错题、收藏存在这台设备的浏览器里，换设备或清缓存会丢。',
  export_name: '内科学错题清单.txt',
  real_stat_label: '道名解·问答真题',
  real_card_title: '真题专练',
  real_card_sub: '名解/问答',
  real_filter_label: '只看真题/名解',
  hot_title: '真题与名解集中的章节',
  hot_hint: '按历年名解/问答题数排序，仅供参考',
  search_hint: '如：甲状腺危象、休克、腹膜刺激征',
  source_url: 'https://4mtydrxkdep34.doubao.link/app/app_17msw2fd29g',
};

out.waike = {
  subject: '外科学',
  title: '外科学题库',
  subtitle: '《外科学》第10版 · 按章节与题型整理的刷题本',
  ls_key: 'wkt_v1',
  home_note_html: '题目与解析整理自外科学试题库、协和题库、各年级历年真题等材料，每题附《外科学》第10版对应原文可回查。答案存疑的题带「待核」标记，说明见「统计」页。',
  about_html: '',
  export_name: '外科学错题清单.txt',
  real_stat_label: '道历年真题',
  real_card_title: '真题专练',
  real_card_sub: '历年真题',
  real_filter_label: '只看真题',
  hot_title: '真题命中最多的章节',
  hot_hint: '按真题数排序，仅供参考先后',
  search_hint: '如：甲状腺危象、休克、腹膜刺激征',
  source_url: 'https://4mtydrxkdep34.doubao.link/app/app_17msxumyd39',
};

for (const [name, cfg] of Object.entries(out)) {
  fs.writeFileSync(path.join(root, 'config', name + '.json'), JSON.stringify(cfg, null, 2) + '\n', 'utf8');
}
fs.writeFileSync(path.join(root, 'sources.json'), JSON.stringify({
  fetched_at: '2026-12-27',
  note: '题号、答案、解析、章节与考频标记原样取自同学当前公开站点的 DATA JSON；没有复制平台脚本/统计代码/水印。',
  banks: Object.fromEntries(Object.entries(out).map(([name, c]) => [name, c.source_url])),
}, null, 2) + '\n', 'utf8');
console.log(Object.entries(out).map(([n, c]) => n + ' -> ' + c.title + ' / ' + c.ls_key).join('\n'));
