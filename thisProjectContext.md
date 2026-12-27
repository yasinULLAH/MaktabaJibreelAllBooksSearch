# thisProjectContext.md — Maktabatullah (All Books Quadlingual Search Engine)

> Hand-over context for an AI assistant. Read fully before changing anything.
> Author/owner: **Yasin Ullah** (Pakistan). License: MIT. Repo: `github.com/yasinULLAH/MaktabaJibreelAllBooksSearch`.
> Local path: `C:\phpserver\www\MaktabaJibreelAllBooksSearch` (served by local PHP/Apache; the app itself is purely static).

---

## 1. What this project is

**Maktabatullah (مکتبة الله)** is an offline-first, backend-free, single-page **quadlingual (Urdu + English + Roman Urdu + Arabic)** research engine for the full Maktaba Jibreel library — Fatawa, Fiqh, Aqaid, Sirah, Tareekh, Quranic studies, Lughaat and 620+ classical fiqh books. It indexes **~2.45 million topic records across 18 corpora** and searches them in milliseconds with an **Urdu regex-style operator language**, automatic synonym expansion, diacritic-insensitive matching, **English→Urdu bilingual query expansion**, and **direct matching in all four languages** (Urdu, English, Roman Urdu, Arabic).

Shipped as: **PWA**, **Android APKs** (native WebView: self-updating **Live** + fully bundled **Offline**), **Windows portable EXE** (Electron). All work fully offline.

Key facts:
- **No backend. No PHP. No MySQL/SQL database.** No server code, no accounts, no analytics. (Despite living in `www`, nothing is server-side.)
- UI default is **Urdu, RTL**, with a **6-mode display-language system** (`both`, `ur`, `en`, `roman`, `ar`, `all`) that switches both the interface (full UI i18n via `UI_I18N` + `data-i18n` attributes) and the record display language everywhere (results, TOC, books directory, bookmarks, recent, share, export).
- Tech: Vanilla JavaScript + jQuery (barely used) + localForage + Service Worker + native Android WebView + Electron + GitHub Actions.
- The whole app (HTML + CSS + JS, ~17,000+ lines, ~745 KB) lives in **`index.html`**.
- PDFs are **not** shipped (copyright). Only the index is.

### User rules to respect when editing (from the owner)
- **Never add code comments** unless explicitly asked.
- **Never run automated browser testing**; the owner tests manually.
- MySQL exists on the machine (root/root) but is **not used by this project**.
- Prefer complete, drop-in-ready edits; single-file architecture is intentional.

---

## 2. File / folder map

```
MaktabaJibreelAllBooksSearch/
├── index.html                 ~745 KB  ENTIRE APP: markup, CSS, all JS (search engine, UI, modals, tools)
├── help.html                  16 KB    Standalone Urdu operator & shortcut guide
├── vid.html                   10 KB    Video player page for video index entries
├── sw.js                      4 KB     Service worker, CACHE_NAME 'maktabatullah-vX.Y.Z' (bumped by CI)
├── manifest.json / manifest.webmanifest   identical PWA manifests (ur, rtl, standalone, theme #065f38)
├── 18 .AM data sources — ALL QUADLINGUAL (UTF-8): each record line is
│     <a href="...">اردو | English | Roman Urdu | العربية</a>
│   dataRef.AM.part1..part10 (390 MB), All.AM.part1..part7 (259 MB), data.AM.part1..part3 (106 MB),
│   and 15 single files: aqaid, arabi, Aslah, dNizami, deoband, dua, funoon, jtr,
│   khatmeNabuwat, lughat, quran, rasail, seerat, tareekh, zuban
├── eng_ur_db.js               225 KB  English→Urdu term pairs (~9,973), global string `a`
├── fatawa_eng.js              7 KB    window.FATAWA_ENG_MAP: English phrase → Urdu query map
├── fatawa.js                  14 KB   341 definitions / 334 unique Urdu synonym groups, function synonoms()
├── drive_pages_map.js         68 MB   window.MAKTAB_DRIVE_PAGES: per-book Google Drive page-image IDs
├── jquery.min.js, localforage.js      vendored libs
├── icon.png / icon-192.png / icon-512.png   app icons
├── .htaccess                  maps .webmanifest → application/manifest+json, .json → application/json
├── README.md                  full bilingual technical+user docs
├── CLIENT-README.md           plain-Urdu non-technical handbook
├── FEATURES.md                feature/module report
├── thisProjectContext.md      this file
├── scripts/
│   ├── stage-assets.js        stages runtime files for APK/EXE builds (validates dataRef.AM.part1..10)
│   ├── make-quadlingual-parts.js  rebuilt the 18 sources from the corpus project (idempotent; split part files)
│   └── quad-parts-report.json exact part sizes from the last split run
├── unicode_data/              optional full-text Unicode packs (catalog.js / library.js / packs/)
├── android/                   native WebView project (Gradle 8.7, AGP 8.5.2, JDK 17; largeHeap=true)
├── desktop/                   Electron project (main.js, package.json)
├── .github/workflows/build-release.yml   CI: builds both APK flavors + EXE, publishes GitHub release
└── .gitignore                 ignores the three big full .AM files (parts are committed instead)
```

`index.html` script loading order: inline redirect (collapses `//` in path) → `jquery.min.js` → `localforage.js` → `eng_ur_db.js?v=4` → `fatawa.js?v=4` → `fatawa_eng.js?v=4` → inline `<style>` → body → main inline `<script>`. `drive_pages_map.js` is loaded lazily/optionally.

---

## 3. Datasets (full structure)

### 3.1 Quadlingual `.AM` sources — primary corpora
- Source of truth: sister repo **`urdu-english-fiqh-corpus`** (`quadlingual_corpora/*.AM`), locally at `C:\phpserver\www\urdu-english-fiqh-corpus`.
- Every record line (UTF-8, CRLF) has up to 4 ` | `-separated segments:
  ```html
  <a href="../PDF/BOOK.pdf#page=12">فہرست : کتاب صفحہ: 2 | Table of Contents : Book | Fihrist : kitaab | الفهرس : الكتاب</a>
  ```
  Segment rules: seg0 = Urdu (`topic : book صفحہ: N` for the 3 comprehensive corpora; topic-only for the 15 category corpora), seg1 = English, seg2 = Roman Urdu, seg3 = Arabic. Lines with 2-3 segments are script-detected (Latin→en/roman, Arabic→ar); lines with 1 or >4 segments (embedded pipes, e.g. jtr YouTube titles) keep the whole visible text as the Urdu/raw segment — exactly the pre-upgrade behavior.
- href styles vary: `../PDF/...` double-quoted (dataRef/data/All), `file://D:/soft/MaktabaJibreel/PDF/...` single-quoted (13 category corpora), deoband HTML links. The parser accepts all styles **and mid-line anchors** (deoband date-prefixed lines).
- `buildCorpusIndex` joins wrapped unclosed `<a …` lines across lines/chunks (`state.pendingAnchor`), recovering ~600 previously-broken Aslah/khatmeNabuwat records.
- `parseRecordLine` produces per record: `raw/rawEn/rawRoman/rawAr`, `topic/topicEn/topicRoman/topicAr`, `topicNorm/topicEnNorm`, `norm` (normalized UR + lowercased EN + lowercased Roman + normalized AR, space-joined), `page`, `href`, `bookIdx`.
- `finalizeCorpusIndex` picks modal `titleEn` / `titleRoman` / `titleAr` per book (count maps on the book object, released after finalize).
- Parts are byte-splits on line boundaries (loader inserts `\n` only if a chunk doesn't end with one; the split script guarantees clean boundaries).
- **Staged loading** (`MAKTAB_DATA_VERSION = "5"`, `MAKTAB_QUICK_BUDGET = 100 MB`): the first ~100 MB (dataRef parts 1–2) downloads, indexes and opens the app; the remaining parts then load **in the background**, each chunk persisting to IndexedDB under `am:<url>` the moment it arrives and its records appending to the live corpus (books, stats and search coverage grow visibly). A slim header pill shows background progress (`bgLoadPill`), pauses with a countdown on connection loss, auto-resumes on `online`, and offers a manual **Resume** button after repeated failures.
- **Resumable cache**: every chunk is cached independently; a small manifest in `localStorage` (`maktab_am_manifest_v1` — `{v, sources, chunks:{url:{chars}}}`) tracks what is saved. Relaunch with everything cached → **zero network requests**. Kill the app / lose the network mid-load → next launch reads the saved parts instantly and fetches only the missing ones. `?v=<DATA_VERSION>` cache-busters keep HTTP caches honest; bumping `MAKTAB_DATA_VERSION` wipes all chunk caches (`wipeAmChunkCache`, also removes the legacy combined `QuranData`).
- Cache flag: `maktab_db = "5"` (invalidates all pre-staged caches); `maktab_loaded_sources` records the selected set; the legacy `QuranData` path is kept only for locally-attached `.AM` files (`onCorpusReady(text, "local")`).

### 3.2 `eng_ur_db.js` — English→Urdu dictionary
Global variable `a` = one huge string with `\` line continuations; entries `english/alt-اردو|`. ~9,973 terms. Parsed by `initDictionaries()` into `state.engSingleMap`, `state.engPhrases` (longest-first), `state.engRawPairs`, `state.engAllEntries`. Used by `translateEnglishQuery` for the **alt clauses** of bilingual search (the primary clauses still match English text directly in `norm`).

### 3.3 `fatawa_eng.js` / `fatawa.js`
`window.FATAWA_ENG_MAP` phrase map merged into engPhrases; `synonoms()` Urdu synonym groups parsed from `String.prototype.rp` call text into `state.synonymGroups`.

### 3.4 `drive_pages_map.js` (68 MB)
`window.MAKTAB_DRIVE_PAGES = { "book.pdf": { "f": "<Drive folder id>", "p": ["<page1 id>", ...] } }` — pre-rendered page JPEGs when `maktab_drive_images ≠ "0"`.

### 3.5 External Q&A / "MJB" dataset (remote)
Sister repo `yasinULLAH/Maktaba-Jibreel-Andriod-Version-With-Books-and-info` (`fatawa_fiqh_viewer/data/`): Q&A index + Unicode book texts + category pack chunks. Resolvers: jsDelivr CDN → raw.githubusercontent → GitHub LFS media → sibling folder. Cached in IndexedDB (`MaktabatullahMjb/mjb_cache`). Togglable via `maktab_qa_enabled`.

---

## 4. "Database" / persistence layer (client side only)

### 4.1 IndexedDB via localForage
| Store | Key | Content |
|---|---|---|
| `MaktabatullahJibreel` / `quran_data` | `QuranData` | raw combined `.AM` text cache (set after first download) |
| `MaktabatullahMjb` / `mjb_cache` | various | Q&A index and book texts |

### 4.2 localStorage keys
| Key | Purpose |
|---|---|
| `maktab_db` | `"5"` = staged quadlingual cache valid (`"4"`/`"3"` → wipe + refetch) |
| `maktab_am_manifest_v1` | chunk manifest `{v, sources, chunks}` tracking every saved `.AM` part (per-chunk resume) |
| `maktab_loaded_sources` | JSON array of selected source files |
| `maktab_data_sources` | persisted source picker selection (default `["dataRef.AM"]`) |
| `maktab_display_lang` | `both` (default UR+EN) / `ur` / `en` / `roman` / `ar` / `all` |
| `maktab_theme`, `maktab_font_size`, `maktab_font_family` | appearance (15–28px; Jameel/Noto/Calibri/System) |
| `maktab_toggles_v1` | JSON of 6 search toggles (`dpsrch`, `engsrch`, `ch`, `od`, `exactMode`, `liveSearch`) |
| `maktab_page_size` | 25/50/100/200 (default 50) |
| `maktab_pdf_base` | PDF base path (default `../PDF/`) |
| `maktab_drive_images` | `"0"` disables Drive page images |
| `maktab_qa_enabled` | `"0"` disables Q&A dataset |
| `maktab_bookmarks_v2` | bookmarks `{kind, id, raw, rawEn, rawRoman, rawAr, topic, topicEn, book, bookEn, bookRoman, bookAr, page, href, category, note}` — matched by id **with href+page fallback** so old bookmarks survive data updates |
| `maktab_recent_v1`, `maktab_history_v2`, `maktab_last_read_v1` | history stores (recent entries carry rawEn/rawRoman/rawAr/bookEn) |
| `maktab_z_*` | Zakat calculator settings |
| `searchT` | legacy |

Backup/Restore = JSON export (`version: 3`; imports v2 & v3).

---

## 5. Application architecture (`index.html`)

### 5.1 Global `state`
`corpus[]`, `rawLines[]`, `indexCursor/indexDone/indexTimer/pendingAnchor`, `books[]`, `bookByPdf`, MJB/QA maps & caches, `displayLang`, `synonymGroups`, `engSingleMap`, `engPhrases`, `engAllEntries`, `allMatches`, `filteredMatches`, `renderedCount`, `pageBatchSize`, `activeBookIdx/activeBookCat`, `activeTocBookIdx/Page`, `bookmarks`, `recentViewed`, `history`, `localPdfFiles`, `lastQueryMeta`, `lastFilterRegs`, `searchCache`, `pdfViewer`, `pendingSearch`.

### 5.2 Runtime flow
1. `DOMContentLoaded` → theme/typography → bookmarks/history → `initDictionaries()` → `applyDisplayLang(saved, false, false)` → `bindEvents()` (binds `[data-lang-btn]` pills + `#displayLangSelect`) → load data.
2. Data load (staged): quick phase fetches/pulls-from-cache the first ~100 MB (per-chunk progress overlay, per-chunk persist to IndexedDB `am:<url>`), assembles and indexes it — **the app opens**; `startBackgroundDataFill` then fetches/reads the remaining parts one by one (pill progress, live corpus appends via `appendChunkText` → `processIndexChunk` → `finalizeCorpusIndex`), pausing with countdown on connection loss and auto-resuming on `online` / manual Resume. Chunk manifest (`maktab_am_manifest_v1`) makes every relaunch resume-aware; a fully cached corpus relaunches with zero network requests.
3. Search: `compileSearchSpec()` produces **primary clauses** (the typed query — matches any language in `norm`) and, for Latin queries, **altClauses** (Urdu translation). `executeSearchScan` runs the fast single-literal path (lowercase Latin literals allowed against `norm`) or the regex path via `matchRecordDetailed` (returns `hitMode` ur/en/both/tr + merged highlight regs). Scoring boosts topic hits in Urdu (`topicNorm`) and English (`topicEnNorm`), word-boundary and bilingual double-hit bonuses.
4. Results render batched; every render surface reads `getDisplayLang()`.

### 5.3 Display language system
- `UI_I18N` = `{ both, ur, en, roman, ar }` dictionaries (~250 keys each; function values for parameterized strings). `uiText(key)` / `uiTextFn(key)` with fallback to `both`.
- Static markup carries `data-i18n` / `data-i18n-placeholder` / `data-i18n-title` / `data-i18n-fn`(+`data-i18n-arg`) attributes; `applyI18nDom()` walks them.
- `applyDisplayLang(lang, persist, rerender)` sets `data-lang-mode` + `dir` (ltr for en/roman) + `lang` on `<html>`, syncs the pill buttons + settings select, rewires all static text, re-renders open views.
- Header: 6 pill buttons (UR/EN · اردو · EN · رومن · عربی · سب). Settings: `#displayLangSelect` with the same 6 options.
- `buildRecordTitleHtml(rec, matchItem, ignoreDia)` renders the result title per mode: `both` = Urdu + English sub-line; `all` = all four stacked; single modes show that language with Urdu fallback. CSS classes `.result-en-line`, `.result-roman-line`, `.result-ar-line`, `html[data-lang-mode="en|roman"]` font/direction overrides.
- `pickBookDisplayTitle(book, rec, lang)` resolves the book title per language (modal `titleEn/titleRoman/titleAr`).
- Language-aware: result rows, TOC modal (incl. filter over `topicEnNorm`), books directory (search across all 4 titles), bookmarks (search + display), recent, per-book breakdown, copy citation, share, TXT/CSV/HTML export (quadlingual CSV columns), sort by book/short title.

### 5.4 Key functions (by area)
- **Utilities**: `showToast`, `showError`, `escapeHtml`, `escapeRegex`, `safeStorageSet`, `copyTextReliable`, `shareTextNativeOrWhatsApp`, `downloadBlob`, `yieldToMain`.
- **Normalization**: `stripDiacritics`, `normalizeChar`, `normalizeText`, `buildTextWithIndexMap`, `wrapWordBoundary`; `NORM_MAP` unifies Arabic-script letters (works for Urdu **and** Arabic); `DIACRITICS_ZW_RE` also strips tatweel (U+0640).
- **Parser**: `isLatinText`, `isArabicScriptText`, `splitMultilingualSegments`, `splitSegmentTopicBook`, `parseRecordLine`, `isUnclosedAnchorLine`, `processIndexChunk` (joining), `finalizeCorpusIndex` (modal titles), `pickModalTitle`.
- **Dictionaries/translation**: `initDictionaries`, `lookupEnglishWord`, `translateEnglishQuery`.
- **Query compiler**: `convertUrduRegexToken` → `splitTopLevelClauses` → `tokenizeClauseItems` → `compilePhraseItem` → `compileExpression` → `matchCompiledClauses` → `compileSearchSpec` → `matchRecordAgainstSpec` / `matchRecordDetailed` / `getRecordMatchTarget`.
- **Fast scan**: `patternToLiteral`/`patternToAlternatives`/`extractPatternLiteral` (lowercase-Latin aware), `collectSpecLiterals`/`collectClauseListLiterals`, `buildLeafFastPlan`, `scoreFastHit`, `computeMatchScore`, `isWordBoundaryAt`, `executeSearchScan`.
- **i18n**: `UI_I18N`, `getDisplayLang`, `uiText`, `uiTextFn`, `applyI18nDom`, `applyDisplayLang`, `recordSegmentText`, `buildRecordTitleHtml`, `pickBookDisplayTitle`.
- **Books/PDF**: books directory, TOC modal, breakdown modal, PDF modal with page nav + Drive-image viewer + missing-PDF actions.
- **Lists**: bookmarks modal (categories, notes, export), recent, backup/restore, history.
- **Fiqh tools** (Tools modal): Zakat (+karat helper), Ushr, Fitrana/Fidya/Kaffara, Shar'i weights, Hijri↔Gregorian + Hawl, Mirath calculator.
- **Input/UX**: `syncInputDirection`, Urdu virtual keyboard, voice search, mobile gestures/back button, PWA install, network pill.
- **Export**: `exportResults` (TXT/CSV/HTML/print, language-aware).

### 5.5 UI modules
Header/brand + lang switcher · search card + operator drawer + Urdu keyboard · recent searches · home stats + random highlights · results (badges, quadlingual highlight, load-more, sort/filter, breakdown) · books directory with categories · PDF viewer · Q&A/Unicode reader · bookmarks · recently viewed · backup/restore · settings (data sources, cache, packs, backup) · themes · mobile bottom tab bar · help modal · fiqh tools · keyboard shortcuts · toasts.

---

## 6. Search query language (Urdu operators)

Unchanged from the bilingual era — see `help.html`. Semantics: clauses OR; tokens within a clause AND (any order optional); exact mode escapes literal; **English input compiles to primary clauses (match EN/ROMAN text) + Urdu-translation alt clauses (match UR/AR text)**; matching is case-insensitive; highlights come from the matching clause set.

---

## 7. Build, packaging & deployment

- **Run locally**: any static server. Must be served over HTTP(S) (not `file://`) for XHR/service worker.
- **Staging**: `node scripts/stage-assets.js <dest>` copies runtime files + all `.AM` files + `dataRef|All|data .AM.part*`; validates `dataRef.AM.part1..part10` exist. Keep in sync with `sw.js` assets and `index.html` script tags.
- **Android**: `android/` native WebView (bundled offline flavor embeds all staged assets incl. the 390 MB dataRef parts — APK ≈ 750 MB; `largeHeap="true"` is set for the bigger in-memory index). Live flavor opens GitHub Pages.
- **Windows**: `desktop/` Electron portable EXE.
- **CI/CD**: `.github/workflows/build-release.yml` on push to `main` → APK + EXE + GitHub Release; CI bumps `version.json` + `sw.js` CACHE_NAME.
- **Regenerating data**: run `node scripts/make-quadlingual-parts.js` after updating the corpus repo's `quadlingual_corpora/`; it re-copies the 15 small files and re-splits dataRef (10 parts), All (7 parts), data (3 parts), then update the sizes in `DATA_SOURCES` (index.html) and `quad-parts-report.json`. **Also bump `MAKTAB_DATA_VERSION` in index.html** so every client wipes its chunk cache and re-downloads.
- **Update caveat**: after changing cached assets, bump CACHE_NAME in `sw.js` (CI does this per release) and the `?v=` query on the dictionary script tags if they change.

---

## 8. Conventions & pitfalls for future development

1. **Single-file app**: edit `index.html` in place; keep ES5-ish style; no comments.
2. All new user-visible strings must go through `uiText()` (dynamic) or `data-i18n` attributes (static) **in all five dicts** (`both`, `ur`, `en`, `roman`, `ar`) — missing keys silently fall back to Urdu.
3. Performance: full dataRef ≈ 834k records with quadlingual `norm` (~1 GB heap); chunk size 35,000; batched rendering; `yieldToMain()` for long loops.
4. Always `escapeHtml` injected text and `escapeRegex` literals.
5. Operator characters are Arabic-script punctuation — files are UTF-8; Windows PowerShell shows mojibake (use Node scripts or the edit tool for such text).
6. `.AM` files are 0.3–390 MB — never load them wholesale into tooling; sample or stream.
7. Dataset line format (4 ` | ` segments) must be preserved or the parser falls back to raw-only for that line.
8. Persisted settings keys are part of backup format (v3) — keep backward compatibility.
9. PDFs are expected at `../PDF/` (configurable via `maktab_pdf_base` or local folder attach).
10. Large generated data files (`drive_pages_map.js`, `quad-parts-report.json`) are machine-generated; don't hand-edit.
11. Docs to update when features change: `README.md`, `CLIENT-README.md`, `FEATURES.md`, `help.html`, `thisProjectContext.md`.
12. A local `.freebuff` sync agent may restore deleted big files (`dataRef.AM`, `All.AM`, `data.AM`); the app ignores them (it loads parts), but re-delete if they reappear.

---

## 9. Quick-start prompts

- "Add a new operator to the query compiler" → touch `convertUrduRegexToken`, `help.html`, README §6.
- "Add a new calculator" → Tools modal markup + `openToolsModal` + new `update…Calculator`; add all strings to the 5 dicts.
- "Add English terms" → append `eng/alt-اردو|` entries to `eng_ur_db.js` or keys to `fatawa_eng.js`.
- "Add books to the index" → regenerate quadlingual corpus in the corpus repo, run `scripts/make-quadlingual-parts.js`, update `DATA_SOURCES` sizes.
- "Add a UI string" → add the key to all 5 `UI_I18N` dicts; static markup gets `data-i18n="key"`, dynamic JS uses `uiText("key")` / `uiTextFn("key")(...)`.
- "Release" → push to `main`; CI builds APK/EXE.
