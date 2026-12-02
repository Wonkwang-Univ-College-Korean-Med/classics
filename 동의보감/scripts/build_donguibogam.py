# -*- coding: utf-8 -*-
r"""
build_donguibogam.py — 《동의보감(東醫寶鑑)》 원문 113개 마크다운 통합 단일 HTML 전자책 빌더

Source (read-only): G:\내 드라이브\도서 번역\01_도서_번역_및_원전\동의보감\*.md
Outputs:
  - C:\workspace\classics\donguibogam.html
  - C:\workspace\classics\donguibogam\index.html
  - C:\workspace\classics\동의보감\동의보감_원문_통합.html
"""
import glob
import json
import os
import re
import sys

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC_DIR = r"G:\내 드라이브\도서 번역\01_도서_번역_및_원전\동의보감"
REPO_DIR = r"C:\workspace\classics"
BASE_URL = "wonkwang-univ-college-korean-med.github.io/classics"

MACRO_ORDER = [
    ("序·目錄", "서문 · 총목 · 목록"),
    ("內景篇", "내경편 (卷一~四 · 27문)"),
    ("外形篇", "외형편 (卷一~四 · 26문)"),
    ("雜病篇", "잡병편 (卷一~十一 · 38문)"),
    ("湯液篇", "탕액편 (卷一~三 · 17부)"),
    ("鍼灸篇", "침구편 (1문)"),
    ("부록", "부록 (벽자 위치 목록)"),
]


def classify_macro(part: str) -> str:
    if part in ("序·總目", "目錄上", "目錄下"):
        return "序·目錄"
    if part.startswith("內景篇"):
        return "內景篇"
    if part.startswith("外形篇"):
        return "外形篇"
    if part.startswith("雜病篇"):
        return "雜病篇"
    if part.startswith("湯液篇"):
        return "湯液篇"
    if part.startswith("鍼灸篇"):
        return "鍼灸篇"
    return "부록"


def load_chapters():
    files = sorted(glob.glob(os.path.join(SRC_DIR, "*.md")))
    assert len(files) == 113, f"Expected 113 markdown files, got {len(files)}"
    chapters = []
    total_h3 = 0
    total_h4 = 0
    for fp in files:
        fn = os.path.basename(fp)
        with open(fp, "r", encoding="utf-8") as f:
            raw = f.read().replace("\r\n", "\n").strip()

        m_fn = re.match(r"동의보감_(\d{3})_([^_]+?)(?:_(.+))?\.md$", fn)
        num_str, vol, sub = m_fn.groups() if m_fn else ("000", fn, "")
        macro = classify_macro(vol)
        short_title = sub if sub else vol

        # Extract first H1 title and > 원본: meta line if present
        lines = raw.split("\n")
        doc_title = short_title
        meta_line = ""
        body_start = 0
        if lines and lines[0].startswith("# "):
            doc_title = lines[0][2:].strip()
            body_start = 1
            while body_start < len(lines) and not lines[body_start].strip():
                body_start += 1
            if body_start < len(lines) and lines[body_start].startswith("> 원본:"):
                meta_line = lines[body_start][1:].strip()
                body_start += 1

        body_md = "\n".join(lines[body_start:]).strip()

        # Count entries for stats
        h3_cnt = len(re.findall(r"^### ", body_md, re.M))
        h4_cnt = len(re.findall(r"^#### ", body_md, re.M))
        total_h3 += h3_cnt
        total_h4 += h4_cnt

        chapters.append({
            "id": f"ch-{num_str}",
            "num": int(num_str),
            "macro": macro,
            "vol": vol,
            "title": short_title,
            "fullTitle": doc_title,
            "meta": meta_line,
            "h3": h3_cnt,
            "h4": h4_cnt,
            "md": body_md,
        })

    print(f"Loaded {len(chapters)} chapters ({total_h3:,} ### entries, {total_h4:,} #### sub-entries)")
    return chapters, total_h3, total_h4


def make_counter(rel_url: str) -> str:
    return (
        f'<div class="header-counter-bar" style="margin:4px 0 0;">'
        f'<span class="page-view-counter" style="display:inline-flex;align-items:center;vertical-align:middle;" title="Views 열람 횟수">'
        f'<a href="https://hits.sh/{BASE_URL}/{rel_url}/" target="_blank" rel="noopener noreferrer" style="text-decoration:none;display:inline-flex;align-items:center;">'
        f'<img src="https://hits.sh/{BASE_URL}/{rel_url}.svg?style=flat-square&label=%EC%A1%B0%ED%9A%8C%EC%88%98&color=2563eb&labelColor=0f172a" alt="Views" style="height:19px;vertical-align:middle;border-radius:3px;" />'
        f"</a></span></div>"
    )


HTML_TEMPLATE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<script src="__AUTH_JS__"></script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>동의보감(東醫寶鑑) 원문 정본 통합 열람판 — 허준 撰</title>
<style>
@font-face { font-family: "KoPubBatangX"; src: local("KoPubBatang Medium"), local("KoPubWorldBatang Medium"); font-weight: 400; }
@font-face { font-family: "KoPubBatangX"; src: local("KoPubBatang Bold"), local("KoPubWorldBatang Bold"); font-weight: 700; }

:root {
  --bg: #faf7f2;
  --bg-card: #ffffff;
  --bg-side: #f3ede2;
  --bg-hover: #eae1d1;
  --bg-quote: #f4efe6;
  --fg: #1f1d1a;
  --fg-muted: #5c564c;
  --border: #dfd6c7;
  --accent: #8b2635;
  --accent-soft: rgba(139, 38, 53, 0.10);
  --accent2: #24577a;
  --cite: #5f6f7e;
  --plate-bg: #efe8db;
  --plate-fg: #6b5d4d;
  --mark-bg: #fde68a;
  --mark-fg: #1f1d1a;
  --shadow: 0 2px 12px rgba(31, 29, 26, 0.06);
  --font-serif: "KoPubBatangX", "Noto Serif KR", "Batang", "SimSun", "PMingLiU", "AppleMyungjo", Georgia, serif;
  --font-sans: "Pretendard", "Malgun Gothic", "Apple SD Gothic Neo", system-ui, sans-serif;
  --reader-size: 18px;
}

[data-theme="dark"] {
  --bg: #141619;
  --bg-card: #1b1e23;
  --bg-side: #181b20;
  --bg-hover: #252a32;
  --bg-quote: #20252d;
  --fg: #e6e2da;
  --fg-muted: #9da3ae;
  --border: #2e3440;
  --accent: #e07a88;
  --accent-soft: rgba(224, 122, 136, 0.15);
  --accent2: #72b4e0;
  --cite: #8ba3b8;
  --plate-bg: #242933;
  --plate-fg: #9ea8b8;
  --mark-bg: #854d0e;
  --mark-fg: #fef9c3;
  --shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
}

* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; height: 100%; background: var(--bg); color: var(--fg); font-family: var(--font-sans); }

/* Top Bar */
.topbar {
  position: sticky; top: 0; z-index: 60;
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  height: 54px; padding: 0 16px;
  background: var(--bg-card); border-bottom: 1px solid var(--border);
  box-shadow: var(--shadow);
}
.topbar-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
.topbar-title {
  font-family: var(--font-serif); font-weight: 700; font-size: 1.08rem;
  color: var(--accent); white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.topbar-sub { font-size: 0.78rem; color: var(--fg-muted); white-space: nowrap; }
.topbar-actions { display: flex; align-items: center; gap: 6px; flex-wrap: nowrap; }

.tbtn {
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  height: 32px; padding: 0 10px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--bg); color: var(--fg);
  font-size: 0.82rem; font-weight: 500; cursor: pointer; text-decoration: none;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
  white-space: nowrap;
}
.tbtn:hover { background: var(--bg-hover); border-color: var(--accent); }
.tbtn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.tbtn-icon { width: 32px; padding: 0; }

/* Layout */
.layout {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr) 260px;
  height: calc(100vh - 54px);
}
.layout.no-rtoc { grid-template-columns: 300px minmax(0, 1fr); }
.layout.no-side { grid-template-columns: minmax(0, 1fr) 260px; }
.layout.no-side.no-rtoc { grid-template-columns: minmax(0, 1fr); }

/* Left Sidebar */
.sidebar {
  display: flex; flex-direction: column;
  background: var(--bg-side); border-right: 1px solid var(--border);
  overflow: hidden;
}
.layout.no-side .sidebar { display: none; }

.side-tabs {
  display: flex; border-bottom: 1px solid var(--border); background: var(--bg-card);
}
.side-tab {
  flex: 1; padding: 9px 6px; border: none; background: transparent; color: var(--fg-muted);
  font-size: 0.82rem; font-weight: 600; cursor: pointer; border-bottom: 2px solid transparent;
}
.side-tab.active { color: var(--accent); border-bottom-color: var(--accent); background: var(--bg-side); }

.side-panel { display: none; flex-direction: column; flex: 1; min-height: 0; }
.side-panel.active { display: flex; }

.side-filter-box { padding: 10px; border-bottom: 1px solid var(--border); background: var(--bg-side); }
.side-input {
  width: 100%; padding: 8px 10px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--fg);
  font-size: 0.86rem; outline: none;
}
.side-input:focus { border-color: var(--accent); }

.side-scroll { flex: 1; overflow-y: auto; padding: 8px; }

.macro-group { margin-bottom: 8px; }
.macro-hdr {
  display: flex; align-items: center; justify-content: space-between;
  width: 100%; padding: 7px 10px; border-radius: 7px;
  border: none; background: var(--bg-hover); color: var(--fg);
  font-size: 0.84rem; font-weight: 700; cursor: pointer; text-align: left;
}
.macro-hdr:hover { filter: brightness(0.97); }
.macro-hdr .cnt { font-size: 0.74rem; color: var(--fg-muted); font-weight: 500; }
.macro-body { padding: 4px 0 2px 4px; }
.macro-group.collapsed .macro-body { display: none; }

.vol-label {
  font-size: 0.74rem; font-weight: 700; color: var(--accent2);
  padding: 6px 8px 2px; letter-spacing: 0.02em;
}
.ch-btn {
  display: flex; align-items: baseline; justify-content: space-between; gap: 6px;
  width: 100%; padding: 5px 9px; margin: 1px 0; border-radius: 6px;
  border: none; background: transparent; color: var(--fg);
  font-size: 0.85rem; text-align: left; cursor: pointer;
}
.ch-btn:hover { background: var(--bg-hover); }
.ch-btn.active { background: var(--accent); color: #fff; font-weight: 700; }
.ch-btn .ch-num { font-size: 0.72rem; opacity: 0.65; flex-shrink: 0; font-family: monospace; }
.ch-btn .ch-name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ch-btn .ch-cnt { font-size: 0.71rem; opacity: 0.65; flex-shrink: 0; }

/* Search Panel */
.search-opts {
  display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; align-items: center;
}
.search-select {
  padding: 4px 7px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--fg); font-size: 0.78rem;
}
.search-chk {
  display: inline-flex; align-items: center; gap: 4px; font-size: 0.78rem; color: var(--fg-muted); cursor: pointer;
}
.search-stat { font-size: 0.78rem; color: var(--fg-muted); padding: 6px 10px; border-bottom: 1px solid var(--border); }
.sr-item {
  display: block; width: 100%; text-align: left;
  padding: 8px 10px; margin-bottom: 6px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--fg);
  cursor: pointer; transition: border-color 0.15s;
}
.sr-item:hover { border-color: var(--accent); }
.sr-head { display: flex; justify-content: space-between; gap: 6px; font-size: 0.78rem; font-weight: 700; color: var(--accent); margin-bottom: 3px; }
.sr-sub { font-size: 0.76rem; color: var(--accent2); margin-bottom: 3px; }
.sr-snip { font-family: var(--font-serif); font-size: 0.82rem; line-height: 1.5; color: var(--fg-muted); word-break: break-all; }
.sr-snip mark, .reader mark { background: var(--mark-bg); color: var(--mark-fg); padding: 0 2px; border-radius: 3px; }

/* Main Reader */
.main-wrap { overflow-y: auto; scroll-behavior: smooth; padding: 24px 28px 64px; }
.reader {
  max-width: 860px; margin: 0 auto;
  background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px;
  padding: 32px 38px 42px; box-shadow: var(--shadow);
  font-family: var(--font-serif); font-size: var(--reader-size); line-height: 1.92;
}

.book-banner {
  border-bottom: 2px solid var(--accent); padding-bottom: 14px; margin-bottom: 22px;
}
.book-crumb { font-family: var(--font-sans); font-size: 0.8rem; color: var(--accent2); font-weight: 600; margin-bottom: 4px; }
.book-banner h1 { margin: 0 0 6px; font-size: 1.6em; color: var(--accent); line-height: 1.35; }
.book-meta { font-family: var(--font-sans); font-size: 0.8rem; color: var(--fg-muted); }

.notice-bar {
  font-family: var(--font-sans); font-size: 0.78rem; line-height: 1.55;
  color: var(--fg-muted); background: var(--bg-quote);
  border-left: 3px solid var(--accent); border-radius: 6px;
  padding: 9px 12px; margin-bottom: 20px;
}

.reader h1.md-h1 { font-size: 1.4em; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 6px; margin: 1.6em 0 0.7em; }
.reader h2.md-h2 { font-size: 1.24em; color: var(--accent); margin: 1.5em 0 0.6em; padding-left: 10px; border-left: 4px solid var(--accent); }
.reader h3.md-h3 {
  font-size: 1.08em; color: var(--accent2); margin: 1.45em 0 0.45em;
  padding: 5px 10px; background: var(--accent-soft); border-radius: 6px;
  scroll-margin-top: 16px;
}
.reader h4.md-h4 {
  font-size: 0.98em; color: var(--fg); font-weight: 700; margin: 1.1em 0 0.25em;
  padding-left: 8px; border-left: 3px solid var(--accent2);
  scroll-margin-top: 16px;
}
.reader p { margin: 0.55em 0; text-align: justify; word-break: break-word; }
.reader ul { margin: 0.6em 0; padding-left: 1.4em; font-family: var(--font-sans); font-size: 0.88em; line-height: 1.7; }
.reader li { margin: 0.3em 0; }

.plate-tag {
  display: inline-block; font-family: var(--font-sans); font-size: 0.7em; font-weight: 500;
  color: var(--plate-fg); background: var(--plate-bg);
  padding: 1px 6px; margin: 0 4px; border-radius: 4px; vertical-align: middle;
}
body.hide-plates .plate-tag { display: none; }

.note-box {
  font-family: var(--font-sans); font-size: 0.78em; line-height: 1.6;
  color: var(--fg-muted); background: var(--bg-quote);
  border-left: 3px solid var(--border); border-radius: 5px;
  padding: 6px 12px; margin: 0.4em 0 0.9em;
}
body.hide-notes .note-box { display: none; }

.cite { color: var(--cite); font-size: 0.88em; }
.rare-glyph {
  display: inline-block; padding: 0 3px; border: 1px dashed var(--accent);
  border-radius: 3px; font-size: 0.82em; color: var(--accent); font-family: var(--font-sans);
}

.md-table-wrap { overflow-x: auto; margin: 1em 0; }
.md-table { width: 100%; border-collapse: collapse; font-family: var(--font-sans); font-size: 0.84em; }
.md-table th, .md-table td { border: 1px solid var(--border); padding: 6px 10px; text-align: left; }
.md-table th { background: var(--bg-side); font-weight: 700; }

.ch-nav {
  display: flex; justify-content: space-between; gap: 12px; margin-top: 32px; padding-top: 18px;
  border-top: 1px solid var(--border); font-family: var(--font-sans);
}
.ch-nav button {
  padding: 9px 14px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--bg); color: var(--fg); font-size: 0.86rem; font-weight: 600; cursor: pointer;
}
.ch-nav button:hover:not(:disabled) { border-color: var(--accent); color: var(--accent); }
.ch-nav button:disabled { opacity: 0.4; cursor: default; }

/* Right In-Chapter TOC */
.rtoc {
  display: flex; flex-direction: column;
  background: var(--bg-side); border-left: 1px solid var(--border); overflow: hidden;
}
.layout.no-rtoc .rtoc { display: none; }
.rtoc-hdr {
  padding: 10px 12px; font-size: 0.82rem; font-weight: 700; color: var(--fg);
  border-bottom: 1px solid var(--border); background: var(--bg-card);
  display: flex; justify-content: space-between; align-items: center;
}
.rtoc-list { flex: 1; overflow-y: auto; padding: 8px; }
.rtoc-link {
  display: block; padding: 4px 8px; border-radius: 5px;
  color: var(--fg); text-decoration: none; font-size: 0.8rem; line-height: 1.45;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.rtoc-link:hover { background: var(--bg-hover); color: var(--accent); }
.rtoc-link.lv4 { padding-left: 18px; font-size: 0.76rem; color: var(--fg-muted); }

/* Bookmarks */
.bm-item {
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  padding: 7px 9px; margin-bottom: 6px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--bg-card);
}
.bm-go {
  flex: 1; text-align: left; border: none; background: transparent; color: var(--fg);
  font-size: 0.82rem; cursor: pointer; padding: 0;
}
.bm-go:hover { color: var(--accent); }
.bm-del { border: none; background: transparent; color: var(--fg-muted); cursor: pointer; font-size: 0.85rem; }
.bm-del:hover { color: #dc2626; }

/* Responsive */
@media (max-width: 1120px) {
  .layout { grid-template-columns: 270px minmax(0, 1fr); }
  .rtoc { display: none !important; }
}
@media (max-width: 820px) {
  .layout { grid-template-columns: minmax(0, 1fr); }
  .sidebar {
    position: fixed; top: 54px; left: 0; bottom: 0; width: 300px; max-width: 86vw;
    z-index: 55; box-shadow: 4px 0 24px rgba(0,0,0,0.25);
  }
  .layout.mobile-side-closed .sidebar { display: none; }
  .main-wrap { padding: 14px 10px 48px; }
  .reader { padding: 20px 16px 28px; }
  .topbar-sub { display: none; }
}
@media print {
  .topbar, .sidebar, .rtoc, .ch-nav, .notice-bar, .header-counter-bar { display: none !important; }
  .layout, .main-wrap { display: block; height: auto; overflow: visible; padding: 0; }
  .reader { border: none; box-shadow: none; max-width: 100%; padding: 0; }
}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-left">
    <button class="tbtn tbtn-icon" id="btn-side" title="목차·검색 패널 열기/닫기">☰</button>
    <a class="tbtn" href="__HOME_HREF__" title="고전 디지털 도서관 홈">🏛️ 서고</a>
    <div style="min-width:0;">
      <div class="topbar-title">동의보감(東醫寶鑑) 원문 정본</div>
      <div class="topbar-sub">허준(許浚) 撰 · 전 25권 113문 통합본</div>
    </div>
  </div>
  <div class="topbar-actions">
    <button class="tbtn" id="btn-font-dec" title="글자 작게">A−</button>
    <button class="tbtn" id="btn-font-inc" title="글자 크게">A+</button>
    <button class="tbtn active" id="btn-plates" title="판심·쪽 번호 표시">판심</button>
    <button class="tbtn active" id="btn-notes" title="교감·참조 주석 표시">교감</button>
    <button class="tbtn" id="btn-bm" title="현재 문 책갈피 저장">🔖</button>
    <button class="tbtn" id="btn-rtoc" title="조목 목차 열기/닫기">조목</button>
    <button class="tbtn tbtn-icon" id="btn-theme" title="다크/라이트 모드">🌙</button>
    <button class="tbtn tbtn-icon" onclick="window.print()" title="현재 문 인쇄">🖨️</button>
  </div>
</header>

<div class="layout" id="app-layout">
  <!-- LEFT SIDEBAR -->
  <aside class="sidebar">
    <div class="side-tabs">
      <button class="side-tab active" data-tab="toc">📑 편·문 (113)</button>
      <button class="side-tab" data-tab="search">🔍 전문 검색</button>
      <button class="side-tab" data-tab="bm">🔖 책갈피</button>
    </div>

    <!-- Tab 1: Chapters TOC -->
    <div class="side-panel active" id="panel-toc">
      <div class="side-filter-box">
        <input class="side-input" id="toc-filter" type="text" placeholder="문(門)·편명 빠른 찾기 (예: 身形, 咳嗽, 鍼灸)...">
      </div>
      <div class="side-scroll" id="toc-tree"></div>
    </div>

    <!-- Tab 2: Full-Text Search -->
    <div class="side-panel" id="panel-search">
      <div class="side-filter-box">
        <input class="side-input" id="search-q" type="text" placeholder="한자·처방·병증·출전 검색 (Enter)...">
        <div class="search-opts">
          <select class="search-select" id="search-scope">
            <option value="ALL">전체 편 (113문)</option>
            <option value="內景篇">內景篇 (27)</option>
            <option value="外形篇">外形篇 (26)</option>
            <option value="雜病篇">雜病篇 (38)</option>
            <option value="湯液篇">湯液篇 (17)</option>
            <option value="鍼灸篇">鍼灸篇 (1)</option>
            <option value="序·目錄">序·目錄 (3)</option>
          </select>
          <label class="search-chk"><input type="checkbox" id="search-heads-only"> 표제·처방만</label>
          <button class="tbtn" id="btn-do-search" style="height:26px;padding:0 9px;font-size:0.78rem;">검색</button>
        </div>
      </div>
      <div class="search-stat" id="search-stat">예: 實腸散, 六味地黃元, 自汗, 足三里, (入門)</div>
      <div class="side-scroll" id="search-results"></div>
    </div>

    <!-- Tab 3: Bookmarks -->
    <div class="side-panel" id="panel-bm">
      <div class="search-stat">상단 🔖 버튼으로 현재 읽는 문(門)을 저장합니다.</div>
      <div class="side-scroll" id="bm-list"></div>
    </div>
  </aside>

  <!-- MAIN CONTENT -->
  <main class="main-wrap" id="main-wrap">
    <article class="reader" id="reader">
      <div class="book-banner">
        <div class="book-crumb" id="ch-crumb">동의보감(東醫寶鑑)</div>
        <h1 id="ch-title">동의보감(東醫寶鑑) 원문 정본</h1>
        __COUNTER_BAR__
        <div class="book-meta" id="ch-meta"></div>
      </div>
      <div class="notice-bar">
        본 자료는 허준(許浚) 撰 『동의보감(東醫寶鑑)』 원문 정본(전 25권 · 113편·문 · 조목 __TOTAL_H3__개 · 하위 조목·처방 __TOTAL_H4__개)을 개인 교육 및 학술 연구용으로 통합 구성한 웹 열람판입니다. 상업적 이용 및 무단 재배포를 금합니다.
      </div>
      <div id="ch-content"></div>
      <nav class="ch-nav">
        <button id="btn-prev">← 이전 문</button>
        <button id="btn-top">↑ 맨 위로</button>
        <button id="btn-next">다음 문 →</button>
      </nav>
    </article>
  </main>

  <!-- RIGHT IN-CHAPTER TOC -->
  <aside class="rtoc">
    <div class="rtoc-hdr">
      <span>문 내 조목·처방</span>
      <span id="rtoc-cnt" style="font-size:0.74rem;color:var(--fg-muted);"></span>
    </div>
    <div class="rtoc-list" id="rtoc-list"></div>
  </aside>
</div>

<script id="dbg-data" type="application/json">__JSON_DATA__</script>
<script>
(function() {
  'use strict';
  const DATA = JSON.parse(document.getElementById('dbg-data').textContent);
  const MACRO_META = __MACRO_META__;
  const byId = Object.fromEntries(DATA.map(c => [c.id, c]));
  let currentIdx = 0;
  let lastQuery = '';

  const els = {
    layout: document.getElementById('app-layout'),
    tocTree: document.getElementById('toc-tree'),
    tocFilter: document.getElementById('toc-filter'),
    searchQ: document.getElementById('search-q'),
    searchScope: document.getElementById('search-scope'),
    searchHeads: document.getElementById('search-heads-only'),
    searchStat: document.getElementById('search-stat'),
    searchResults: document.getElementById('search-results'),
    bmList: document.getElementById('bm-list'),
    mainWrap: document.getElementById('main-wrap'),
    chCrumb: document.getElementById('ch-crumb'),
    chTitle: document.getElementById('ch-title'),
    chMeta: document.getElementById('ch-meta'),
    chContent: document.getElementById('ch-content'),
    rtocList: document.getElementById('rtoc-list'),
    rtocCnt: document.getElementById('rtoc-cnt'),
    btnPrev: document.getElementById('btn-prev'),
    btnNext: document.getElementById('btn-next'),
    btnTop: document.getElementById('btn-top'),
    btnTheme: document.getElementById('btn-theme'),
    btnPlates: document.getElementById('btn-plates'),
    btnNotes: document.getElementById('btn-notes'),
    btnSide: document.getElementById('btn-side'),
    btnRtoc: document.getElementById('btn-rtoc'),
    btnBm: document.getElementById('btn-bm'),
  };

  function escHtml(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function formatInline(raw, highlightRe) {
    let s = escHtml(raw);
    // Bold **...**
    s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    // Inline code `...`
    s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
    // Plate markers 〔... · p.NNN〕
    s = s.replace(/〔([^〕]+)〕/g, '<span class="plate-tag">〔$1〕</span>');
    // Citation parentheses (入門), (靈樞), etc.
    s = s.replace(/\(([^()]{1,28})\)/g, '<span class="cite">($1)</span>');
    // Rare glyph placeholder 〓
    s = s.replace(/〓/g, '<span class="rare-glyph" title="원본 그림 벽자(僻字)">〓</span>');
    if (highlightRe) {
      // Highlight only in text nodes (outside tags)
      s = s.replace(/(<[^>]+>)|([^<]+)/g, function(m, tag, txt) {
        if (tag) return tag;
        return txt.replace(highlightRe, '<mark>$&</mark>');
      });
    }
    return s;
  }

  function renderMarkdown(md, highlightTerm) {
    const lines = md.split('\n');
    const out = [];
    const toc = [];
    let secIdx = 0;
    let inList = false;
    let inTable = false;
    let tableRows = [];
    let highlightRe = null;
    if (highlightTerm) {
      const escaped = highlightTerm.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      highlightRe = new RegExp(escaped, 'gi');
    }

    function flushList() {
      if (inList) { out.push('</ul>'); inList = false; }
    }
    function flushTable() {
      if (!inTable) return;
      let html = '<div class="md-table-wrap"><table class="md-table">';
      tableRows.forEach((row, idx) => {
        if (idx === 1 && row.every(c => /^:?-{2,}:?$/.test(c.trim()))) return;
        const tag = idx === 0 ? 'th' : 'td';
        html += '<tr>' + row.map(c => `<${tag}>${formatInline(c.trim(), highlightRe)}</${tag}>`).join('') + '</tr>';
      });
      html += '</table></div>';
      out.push(html);
      tableRows = [];
      inTable = false;
    }

    for (let i = 0; i < lines.length; i++) {
      const raw = lines[i];
      const line = raw.trim();
      if (!line) {
        flushList(); flushTable();
        continue;
      }
      if (line.startsWith('|') && line.endsWith('|')) {
        flushList();
        inTable = true;
        tableRows.push(line.slice(1, -1).split('|'));
        continue;
      } else {
        flushTable();
      }

      if (line.startsWith('- ')) {
        if (!inList) { out.push('<ul>'); inList = true; }
        out.push(`<li>${formatInline(line.slice(2), highlightRe)}</li>`);
        continue;
      } else {
        flushList();
      }

      if (line.startsWith('#### ')) {
        secIdx++;
        const id = `s-${secIdx}`;
        const txt = line.slice(5).trim();
        toc.push({ id, lv: 4, text: txt });
        out.push(`<h4 class="md-h4" id="${id}">${formatInline(txt, highlightRe)}</h4>`);
      } else if (line.startsWith('### ')) {
        secIdx++;
        const id = `s-${secIdx}`;
        const txt = line.slice(4).trim();
        toc.push({ id, lv: 3, text: txt });
        out.push(`<h3 class="md-h3" id="${id}">${formatInline(txt, highlightRe)}</h3>`);
      } else if (line.startsWith('## ')) {
        secIdx++;
        const id = `s-${secIdx}`;
        const txt = line.slice(3).trim();
        toc.push({ id, lv: 2, text: txt });
        out.push(`<h2 class="md-h2" id="${id}">${formatInline(txt, highlightRe)}</h2>`);
      } else if (line.startsWith('# ')) {
        const txt = line.slice(2).trim();
        out.push(`<h1 class="md-h1">${formatInline(txt, highlightRe)}</h1>`);
      } else if (line.startsWith('> ')) {
        out.push(`<div class="note-box">${formatInline(line.slice(2), highlightRe)}</div>`);
      } else {
        out.push(`<p>${formatInline(line, highlightRe)}</p>`);
      }
    }
    flushList(); flushTable();
    return { html: out.join('\n'), toc };
  }

  function buildSidebar(filterText) {
    const q = (filterText || '').trim().toLowerCase();
    const frag = document.createDocumentFragment();
    MACRO_META.forEach(([macroKey, macroLabel]) => {
      const items = DATA.filter(c => c.macro === macroKey && (!q ||
        c.title.toLowerCase().includes(q) ||
        c.vol.toLowerCase().includes(q) ||
        c.fullTitle.toLowerCase().includes(q) ||
        String(c.num).padStart(3, '0').includes(q)
      ));
      if (!items.length) return;
      const grp = document.createElement('div');
      grp.className = 'macro-group';
      const hdr = document.createElement('button');
      hdr.className = 'macro-hdr';
      hdr.innerHTML = `<span>${escHtml(macroLabel)}</span><span class="cnt">${items.length}</span>`;
      hdr.onclick = () => grp.classList.toggle('collapsed');
      grp.appendChild(hdr);

      const body = document.createElement('div');
      body.className = 'macro-body';
      let lastVol = '';
      items.forEach(c => {
        if (c.vol !== lastVol && macroKey !== '序·目錄' && macroKey !== '부록' && macroKey !== '鍼灸篇') {
          const vl = document.createElement('div');
          vl.className = 'vol-label';
          vl.textContent = c.vol;
          body.appendChild(vl);
          lastVol = c.vol;
        }
        const btn = document.createElement('button');
        btn.className = 'ch-btn' + (DATA[currentIdx] && DATA[currentIdx].id === c.id ? ' active' : '');
        btn.dataset.id = c.id;
        const cntTxt = c.h3 ? `${c.h3}` : '';
        btn.innerHTML = `<span class="ch-num">${String(c.num).padStart(3, '0')}</span><span class="ch-name">${escHtml(c.title)}</span><span class="ch-cnt">${cntTxt}</span>`;
        btn.onclick = () => {
          openChapter(c.num, null, '');
          if (window.innerWidth <= 820) els.layout.classList.add('mobile-side-closed');
        };
        body.appendChild(btn);
      });
      grp.appendChild(body);
      frag.appendChild(grp);
    });
    els.tocTree.innerHTML = '';
    els.tocTree.appendChild(frag);
  }

  function openChapter(idx, targetSecId, highlightTerm) {
    if (idx < 0 || idx >= DATA.length) return;
    currentIdx = idx;
    const ch = DATA[idx];

    els.chCrumb.textContent = `동의보감(東醫寶鑑) ▸ ${ch.macro} ▸ ${ch.vol}`;
    els.chTitle.textContent = ch.fullTitle;
    els.chMeta.textContent = ch.meta || `문 번호 ${String(ch.num).padStart(3, '0')} · 조목 ${ch.h3}개 · 하위 ${ch.h4}개`;

    const { html, toc } = renderMarkdown(ch.md, highlightTerm || '');
    els.chContent.innerHTML = html;

    // Right TOC
    els.rtocCnt.textContent = `${toc.length}항목`;
    if (toc.length) {
      els.rtocList.innerHTML = toc.map(t =>
        `<a class="rtoc-link ${t.lv === 4 ? 'lv4' : ''}" href="#${ch.id}/${t.id}" data-sec="${t.id}" title="${escHtml(t.text)}">${escHtml(t.text)}</a>`
      ).join('');
      els.rtocList.querySelectorAll('a').forEach(a => {
        a.onclick = (e) => {
          e.preventDefault();
          const el = document.getElementById(a.dataset.sec);
          if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
          history.replaceState(null, '', `#${ch.id}/${a.dataset.sec}`);
        };
      });
    } else {
      els.rtocList.innerHTML = '<div style="padding:10px;font-size:0.8rem;color:var(--fg-muted);">하위 조목이 없습니다.</div>';
    }

    // Active highlight in left TOC
    els.tocTree.querySelectorAll('.ch-btn').forEach(b => {
      b.classList.toggle('active', b.dataset.id === ch.id);
    });

    els.btnPrev.disabled = (idx === 0);
    els.btnNext.disabled = (idx === DATA.length - 1);
    els.btnPrev.textContent = idx > 0 ? `← ${DATA[idx - 1].title}` : '← 처음';
    els.btnNext.textContent = idx < DATA.length - 1 ? `${DATA[idx + 1].title} →` : '끝 →';

    const newHash = targetSecId ? `#${ch.id}/${targetSecId}` : `#${ch.id}`;
    if (location.hash !== newHash) history.replaceState(null, '', newHash);
    localStorage.setItem('dbg_last_ch', String(idx));

    if (targetSecId) {
      setTimeout(() => {
        const target = document.getElementById(targetSecId);
        if (target) target.scrollIntoView({ behavior: 'auto', block: 'start' });
        else els.mainWrap.scrollTop = 0;
      }, 20);
    } else if (highlightTerm) {
      setTimeout(() => {
        const firstMark = els.chContent.querySelector('mark');
        if (firstMark) firstMark.scrollIntoView({ behavior: 'auto', block: 'center' });
        else els.mainWrap.scrollTop = 0;
      }, 20);
    } else {
      els.mainWrap.scrollTop = 0;
    }
  }

  function runSearch() {
    const q = els.searchQ.value.trim();
    lastQuery = q;
    const scope = els.searchScope.value;
    const headsOnly = els.searchHeads.checked;
    if (!q) {
      els.searchStat.textContent = '검색어를 입력해 주세요 (예: 實腸散, 自汗, 足三里)';
      els.searchResults.innerHTML = '';
      return;
    }
    const qLow = q.toLowerCase();
    const escRe = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    const hits = [];
    const MAX_HITS = 250;

    for (const ch of DATA) {
      if (scope !== 'ALL' && ch.macro !== scope) continue;
      const lines = ch.md.split('\n');
      let curHead = ch.title;
      let curSecId = '';
      let secIdx = 0;

      for (let i = 0; i < lines.length; i++) {
        const ln = lines[i].trim();
        if (ln.startsWith('#### ') || ln.startsWith('### ') || ln.startsWith('## ')) {
          secIdx++;
          curSecId = `s-${secIdx}`;
          curHead = ln.replace(/^#{2,4}\s+/, '');
        }
        if (headsOnly && !(ln.startsWith('#### ') || ln.startsWith('### ') || ln.startsWith('## '))) continue;
        const pos = ln.toLowerCase().indexOf(qLow);
        if (pos !== -1) {
          const st = Math.max(0, pos - 28);
          const en = Math.min(ln.length, pos + q.length + 52);
          const snippet = (st > 0 ? '…' : '') + escHtml(ln.slice(st, en)).replace(escRe, '<mark>$&</mark>') + (en < ln.length ? '…' : '');
          hits.push({ num: ch.num, vol: ch.vol, title: ch.title, head: curHead, secId: curSecId, snippet });
          if (hits.length >= MAX_HITS) break;
        }
      }
      if (hits.length >= MAX_HITS) break;
    }

    els.searchStat.textContent = hits.length >= MAX_HITS
      ? `상위 ${MAX_HITS}건 표시 (편 필터나 '표제·처방만'으로 좁힐 수 있습니다)`
      : `총 ${hits.length}건 일치`;

    if (!hits.length) {
      els.searchResults.innerHTML = '<div style="padding:12px;font-size:0.84rem;color:var(--fg-muted);">일치하는 원문이 없습니다. 정자(번체)로 검색해 보세요.</div>';
      return;
    }

    const frag = document.createDocumentFragment();
    hits.forEach(h => {
      const btn = document.createElement('button');
      btn.className = 'sr-item';
      btn.innerHTML = `<div class="sr-head"><span>${escHtml(h.vol)} · ${escHtml(h.title)}</span><span>#${String(h.num).padStart(3,'0')}</span></div>`
                    + `<div class="sr-sub">${escHtml(h.head)}</div>`
                    + `<div class="sr-snip">${h.snippet}</div>`;
      btn.onclick = () => {
        openChapter(h.num, h.secId || null, q);
        if (window.innerWidth <= 820) els.layout.classList.add('mobile-side-closed');
      };
      frag.appendChild(btn);
    });
    els.searchResults.innerHTML = '';
    els.searchResults.appendChild(frag);
  }

  // Bookmarks
  function getBms() {
    try { return JSON.parse(localStorage.getItem('dbg_bookmarks') || '[]'); } catch { return []; }
  }
  function saveBms(arr) {
    localStorage.setItem('dbg_bookmarks', JSON.stringify(arr));
    renderBms();
  }
  function renderBms() {
    const arr = getBms();
    if (!arr.length) {
      els.bmList.innerHTML = '<div style="padding:12px;font-size:0.82rem;color:var(--fg-muted);">저장된 책갈피가 없습니다.</div>';
      return;
    }
    els.bmList.innerHTML = '';
    arr.forEach((b, idx) => {
      const div = document.createElement('div');
      div.className = 'bm-item';
      div.innerHTML = `<button class="bm-go"><b>${escHtml(b.vol)} · ${escHtml(b.title)}</b><div style="font-size:0.74rem;color:var(--fg-muted);">${escHtml(b.time)}</div></button><button class="bm-del" title="삭제">✕</button>`;
      div.querySelector('.bm-go').onclick = () => openChapter(b.num, null, '');
      div.querySelector('.bm-del').onclick = () => { arr.splice(idx, 1); saveBms(arr); };
      els.bmList.appendChild(div);
    });
  }

  // Tabs
  document.querySelectorAll('.side-tab').forEach(tab => {
    tab.onclick = () => {
      document.querySelectorAll('.side-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.side-panel').forEach(p => p.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById('panel-' + tab.dataset.tab).classList.add('active');
      if (tab.dataset.tab === 'search') els.searchQ.focus();
    };
  });

  // Controls
  els.tocFilter.addEventListener('input', () => buildSidebar(els.tocFilter.value));
  document.getElementById('btn-do-search').onclick = runSearch;
  els.searchQ.addEventListener('keydown', e => { if (e.key === 'Enter') runSearch(); });
  els.searchScope.addEventListener('change', () => { if (els.searchQ.value.trim()) runSearch(); });
  els.searchHeads.addEventListener('change', () => { if (els.searchQ.value.trim()) runSearch(); });

  els.btnPrev.onclick = () => openChapter(currentIdx - 1, null, '');
  els.btnNext.onclick = () => openChapter(currentIdx + 1, null, '');
  els.btnTop.onclick = () => els.mainWrap.scrollTo({ top: 0, behavior: 'smooth' });

  // Font size
  let fontSize = parseInt(localStorage.getItem('dbg_font') || '18', 10);
  function applyFont() {
    document.documentElement.style.setProperty('--reader-size', fontSize + 'px');
    localStorage.setItem('dbg_font', String(fontSize));
  }
  applyFont();
  document.getElementById('btn-font-dec').onclick = () => { fontSize = Math.max(14, fontSize - 2); applyFont(); };
  document.getElementById('btn-font-inc').onclick = () => { fontSize = Math.min(28, fontSize + 2); applyFont(); };

  // Theme
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    els.btnTheme.textContent = t === 'dark' ? '☀️' : '🌙';
    localStorage.setItem('dbg_theme', t);
  }
  applyTheme(localStorage.getItem('dbg_theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
  els.btnTheme.onclick = () => applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');

  // Toggle plates / notes
  els.btnPlates.onclick = () => {
    const off = document.body.classList.toggle('hide-plates');
    els.btnPlates.classList.toggle('active', !off);
  };
  els.btnNotes.onclick = () => {
    const off = document.body.classList.toggle('hide-notes');
    els.btnNotes.classList.toggle('active', !off);
  };

  // Sidebars toggle
  els.btnSide.onclick = () => {
    if (window.innerWidth <= 820) els.layout.classList.toggle('mobile-side-closed');
    else els.layout.classList.toggle('no-side');
  };
  els.btnRtoc.onclick = () => els.layout.classList.toggle('no-rtoc');
  if (window.innerWidth <= 820) els.layout.classList.add('mobile-side-closed');

  // Add bookmark
  els.btnBm.onclick = () => {
    const ch = DATA[currentIdx];
    const arr = getBms().filter(b => b.num !== ch.num);
    arr.unshift({ num: ch.num, vol: ch.vol, title: ch.title, time: new Date().toLocaleDateString('ko-KR') });
    saveBms(arr.slice(0, 40));
    els.btnBm.textContent = '✓';
    setTimeout(() => { els.btnBm.textContent = '🔖'; }, 900);
  };

  // Init from hash or last chapter
  function loadFromHash() {
    const h = decodeURIComponent((location.hash || '').replace(/^#/, ''));
    if (h) {
      const [cid, sid] = h.split('/');
      if (byId[cid]) {
        openChapter(byId[cid].num, sid || null, '');
        return;
      }
    }
    const saved = parseInt(localStorage.getItem('dbg_last_ch') || '0', 10);
    openChapter(isNaN(saved) || saved < 0 || saved >= DATA.length ? 0 : saved, null, '');
  }

  window.addEventListener('hashchange', loadFromHash);
  buildSidebar('');
  renderBms();
  loadFromHash();
})();
</script>
</body>
</html>
"""


def main():
    chapters, total_h3, total_h4 = load_chapters()
    json_str = json.dumps(chapters, ensure_ascii=False, separators=(",", ":")).replace("</script>", "<\\/script>")
    macro_json = json.dumps(MACRO_ORDER, ensure_ascii=False)

    targets = [
        (os.path.join(REPO_DIR, "donguibogam.html"), "auth.js", "./index.html", "donguibogam.html"),
        (os.path.join(REPO_DIR, "donguibogam", "index.html"), "../auth.js", "../index.html", "donguibogam/index.html"),
        (os.path.join(REPO_DIR, "동의보감", "동의보감_원문_통합.html"), "../auth.js", "../index.html", "donguibogam.html"),
    ]

    for dest, auth_js, home_href, counter_rel in targets:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        html = (
            HTML_TEMPLATE
            .replace("__AUTH_JS__", auth_js)
            .replace("__HOME_HREF__", home_href)
            .replace("__COUNTER_BAR__", make_counter(counter_rel))
            .replace("__TOTAL_H3__", f"{total_h3:,}")
            .replace("__TOTAL_H4__", f"{total_h4:,}")
            .replace("__JSON_DATA__", json_str)
            .replace("__MACRO_META__", macro_json)
        )
        with open(dest, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print(f"Wrote {dest} ({os.path.getsize(dest):,} bytes)")


if __name__ == "__main__":
    main()
