# thisProjectContext.md — Maktabatullah (Fatawa & Fiqh Search Engine)

> Hand-over context for an AI assistant (Gemini). Read fully before changing anything.
> Author/owner: **Yasin Ullah** (Pakistan). License: MIT. Repo: `github.com/yasinULLAH/fatawa-and-fiqh`.
> Local path: `C:\phpserver\www\fatawa-and-fiqh` (served by local PHP/Apache; the app itself is purely static).

---

## 1. What this project is

**Maktabatullah (مکتبۃ اللہ)** is an offline-first, backend-free, single-page research engine for Islamic Fatawa, Fiqh, Tafsir and Lughat. It indexes **~221,900 topic records from ~620 classical Urdu/Arabic book PDFs** and searches them in milliseconds with an **Urdu regex-style operator language**, automatic synonym expansion, diacritic-insensitive matching and English→Urdu query translation.

Shipped as: **PWA**, **Android APK** (Capacitor 7), **Windows portable EXE** (Electron 40). All work fully offline.

Key facts:
- **No backend. No PHP. No MySQL/SQL database.** No server code, no accounts, no analytics. (Despite living in `www`, nothing is server-side.)
- UI is **Urdu, RTL** (`<html lang="ur" dir="rtl">`), with bilingual (Urdu/English) docs.
- Tech: Vanilla JavaScript + jQuery (barely used) + localForage + Service Worker + Capacitor + Electron + GitHub Actions.
- The whole app (HTML + CSS + JS, ~13,100+ lines, ~534 KB) lives in **`index.html`**.
- PDFs are **not** shipped (copyright). Only the index is.

### User rules to respect when editing (from the owner)
- **Never add code comments** unless explicitly asked.
- **Never run automated browser testing**; the owner tests manually.
- MySQL exists on the machine (root/root) but is **not used by this project**.
- Prefer complete, drop-in-ready edits; single-file architecture is intentional.

---

## 2. File / folder map

```
fatawa-and-fiqh/
├── index.html                 534 KB  ENTIRE APP: markup, CSS, all JS (search engine, UI, modals, tools)
├── help.html                  14 KB   Standalone Urdu operator & shortcut guide
├── vid.html                   10 KB   Video player page for video/YouTube index entries
├── sw.js                      3.7 KB  Service worker, CACHE_NAME 'maktabatullah-v13'
├── manifest.json / manifest.webmanifest   identical PWA manifests (ur, rtl, standalone, theme #065f38)
├── data.AM                    41.6 MB MAIN DATASET: 221,900 topic records (text, UTF-8, CRLF)
├── data-sample.txt            7 KB    Short sample/description of data.AM format
├── eng_ur_db.js               225 KB  English→Urdu term pairs (~9,973), global string `a`
├── fatawa_eng.js              11 KB   window.FATAWA_ENG_MAP: English phrase → Urdu query map
├── fatawa.js                  11 KB   341 definitions / 334 unique Urdu synonym groups, function synonoms() using inp.rp("a-b-c")
├── drive_pages_map.js         8.5 MB  window.MAKTAB_DRIVE_PAGES: per-book Google Drive page-image IDs
├── jquery.min.js, localforage.js      vendored libs
├── icon.png / icon-192.png / icon-512.png   app icons
├── .htaccess                  maps .webmanifest → application/manifest+json, .json → application/json
├── README.md (100 KB)         full bilingual technical+user docs
├── CLIENT-README.md (72 KB)   plain-Urdu non-technical handbook
├── FEATURES.md (38 KB)        feature/module report
├── docs/WHATSAPP-MESSAGE.md   share message text
├── metadata/
│   ├── pdfchatbot_metadata.json            (2.9 MB) per-book Drive folder + page image pattern
│   └── pdfrendering_detailed_summary.json  (1.8 MB) per-book render job status
├── PDF/some.txt               placeholder (real PDFs NOT in repo)
├── build/
│   ├── scripts/stage-web.js   copies runtime files into a staging dir for APK/EXE
│   ├── android/               Capacitor project (package.json, capacitor.config.json, scripts/patch-android.js)
│   └── electron/              Electron project (main.js, package.json, build-resources/icon.png)
├── .github/workflows/build-release.yml    CI: builds APK + EXE, publishes GitHub release
└── .gitignore                 ignores build outputs, keystores/signing, node_modules, logs
```

`index.html` script loading order: inline redirect (collapses `//` in path) → `jquery.min.js` → `localforage.js` → `eng_ur_db.js?v=4` → `fatawa.js?v=4` → `fatawa_eng.js?v=4` → inline `<style>` → body → main inline `<script>` (starts ~line 4359). `drive_pages_map.js` is loaded lazily/optionally.

---

## 3. Datasets (full structure)

### 3.1 `data.AM` — primary corpus
- UTF-8 text, 41,601,935 bytes, one record per line (CRLF). **221,900 records, 620 books.**
- Exact line shape:
  ```html
  <a href="../PDF/BOOK_NAME.pdf#page=12">topic : book title صفحہ: 12</a>
  ```
  Real examples:
  ```
  <a href="../PDF/ASLI_ZEENAT.pdf#page=2">فہرست : اصلی زینت صفحہ: 2</a>
  <a href="../PDF/AAJ_KA_SABAQ.pdf#page=355">قبر : آج کا سبق صفحہ: 355</a>
  ```
- `href` → relative PDF path + `#page=N`. Visible text → `topic : book title صفحہ: N`.
- Parser also accepts plain-text lines, strips other HTML, and supports `--1--` as alternate record separator (falls back to `\n`).
- Order is **not** sorted; records of different books are interleaved.
- At index time records are grouped by PDF filename into book objects; each record gets: `topic`, `bookTitle`, `page`, `href`, `raw`, `norm` (diacritics removed + letters unified), `bookIdx`, `kind` (`"am"` for this corpus). Books are sorted by title.
- Filename in `href` is also used as the English search key (`!QAMOOS` finds the Qamoos PDF).
- Custom `.AM` file can be loaded from Settings (file picker).

### 3.2 `eng_ur_db.js` — English→Urdu dictionary
Global variable `a` = one huge string with `\` line continuations. Entries separated by `|`, each `english/alt english-اردو/متبادل/متبادل`:
```
how to prayer/how to pray-نماز کس/کیس/طریق|
mosque/masjid-مسجد|
sunnah-سنت|
```
~9,973 terms. Parsed by `initDictionaries()` into `state.engSingleMap`, `state.engPhrases` (longest-first), `state.engRawPairs`, `state.engAllEntries`.

### 3.3 `fatawa_eng.js` — phrase map
`window.FATAWA_ENG_MAP = { "how to perform wudu": "وضو کا طریق", ... }`. Merged into engPhrases/`fatawaEngEntries` (badge-labeled in explorer).

### 3.4 `fatawa.js` — Urdu synonym groups
Function `synonoms()` with lines like `inp = inp.rp("فرج-شرمگاہ-اندام نہانی")` — each call is one group of hyphen-separated synonyms (341 definitions / 334 unique groups). A trailing `٪` on a term means whole-word match only. Parsed into `state.synonymGroups` / `synNormGroups`. Note: code is parsed as text/pattern, not executed with a real `inp`.

### 3.5 `drive_pages_map.js` (8.5 MB)
`window.MAKTAB_DRIVE_PAGES = { "book.pdf": { "f": "<Drive folder id>", "p": ["<page1 file id>", "<page2 file id>", ...] }, ... }`.
Used when setting `maktab_drive_images` ≠ `"0"` to show pre-rendered page JPEGs from Google Drive instead of a PDF viewer.

### 3.6 `metadata/*.json`
Keyed by book id (e.g. `"1000WAQIAT"`):
- `pdfchatbot_metadata.json`: `{ book_title, pdf_filename, access_pattern: "rendered_pages/<id>/page_{page_number}.jpg", example_page_1, shared_folder_link, instruction }`
- `pdfrendering_detailed_summary.json`: `{ pdf_name, local_drive_path: "/content/drive/MyDrive/maktaba_jibreel_pdfs/rendered_pages/<id>", status: "COMPLETED", shared_folder_link }`
These are Google-Colab pipeline outputs (PDF→JPG pages uploaded to Drive); not read by the app at runtime.

### 3.7 External Q&A / "MJB" dataset (remote)
Sister repo **`yasinULLAH/Maktaba-Jibreel-Andriod-Version-With-Books-and-info`** (`fatawa_fiqh_viewer/data/`) provides a Q&A index (`kind: "qa"` records: سوال و جواب) and Unicode book texts. `index.html` tries, in order: jsDelivr CDN (`MJB_CDN_BASE`), `raw.githubusercontent.com` (`MJB_RAW_BASE`), GitHub LFS media (`MJB_LFS_BASE`), and a sibling folder `../Maktaba Jibreel Andriod Version With Books and info/fatawa_fiqh_viewer/data/`. Detects Git-LFS pointer files. Cached in IndexedDB via `localforage.createInstance({name:"MaktabatullahMjb", storeName:"mjb_cache"})`. Merged into the corpus (`state.qaMerged`); togglable via `maktab_qa_enabled` (`"0"` = off). `state.qaIndexData`, `state.mjbIndexData`, `state.qaBookCache`, `state.mjbBookCache` hold it. Includes a "deep Q&A search" (`state.deepQaSearch`, cancellable) and a Q&A reader modal (`state.qaModalState`).

---

## 4. "Database" / persistence layer (client side only)

### 4.1 IndexedDB via localForage
| Store | Key | Content |
|---|---|---|
| app-scoped localForage instance `MaktabatullahJibreel` / store `quran_data` | `QuranData` | raw selected `.AM` text cache (set after first download) |
| `MaktabatullahMjb` / `mjb_cache` | various | Q&A index and book texts |

### 4.2 localStorage keys
| Key | Purpose |
|---|---|
| `maktab_db` | `"3"` = `QuranData` cache valid; missing → refetch selected `.AM` sources |
| `maktab_theme` | `light` / `sepia` / `dark` |
| `maktab_font_size` | 15–28 (default 20) |
| `maktab_font_family` | Jameel / Noto / Calibri / System (synced to help.html, vid.html) |
| `maktab_toggles_v1` | JSON of 6 search toggles (synonyms, anyOrder, ignoreDiacritics, exactMode, engDirect, …) |
| `maktab_page_size` | 25/50/100/200 (default 50) |
| `maktab_pdf_base` | PDF base path (default `../PDF/`) |
| `maktab_video_base` | video base path |
| `maktab_drive_images` | `"0"` disables Drive page images |
| `maktab_qa_enabled` | `"0"` disables Q&A dataset |
| `maktab_bookmarks_v2` | JSON array of bookmarks `{kind:"am"|"qa", topic, book, page, href, category, note, qaId?, ...}` |
| `maktab_custom_bm_cats` | user bookmark categories (default category `"عام"`) |
| `maktab_recent_v1` | recently viewed (max 40) |
| `maktab_history_v2` | search history (max 30) |
| `maktab_last_read_v1` | last-read entry |
| `maktab_z_gold_rate`, `maktab_z_silver_rate`, `maktab_z_unit` (default `tola`), `maktab_z_method`, `maktab_z_nisab_std` | Zakat calculator settings |
| `searchT` | legacy |

Backup/Restore = JSON export (`version: 3`; imports v2 & v3) of bookmarks, recent, history, toggles, settings.

### 4.3 Caches
- Cache API: `maktabatullah-v13` (shell + static assets). `.AM` and `.pdf` always go to network/filesystem.
- In-memory: `state.searchCache` (Map), fuzzy vocabulary (`fuzzyVocab`, "did you mean" `dymCache`).

---

## 5. Application architecture (`index.html`)

### 5.1 Global `state` (line ~4393)
`corpus[]`, `rawLines`, `indexCursor/indexDone/indexTimer`, `books[]`, `bookByPdf`, MJB/QA maps & caches, `synonymGroups`, `engSingleMap`, `engPhrases`, `engAllEntries`, `allMatches`, `filteredMatches`, `renderedCount`, `pageBatchSize`, `activeBookIdx/activeBookCat`, `activeTocBookIdx/Page`, `bookmarks`, `recentViewed`, `history`, `localPdfFiles` + `localPdfObjectUrls` (user-attached local PDFs), `lastQueryMeta`, `lastFilterRegs`, `searchCache`, `pdfViewer`, `pendingSearch`.

### 5.2 Runtime flow
1. `DOMContentLoaded` → theme/typography → load bookmarks & history → `initDictionaries()` → `bindEvents()` → load data.
2. Data load: selected `.AM` sources (default `dataRef.AM`) are fetched sequentially with per-file progress; combined text cached in the app-scoped IndexedDB instance under `QuranData`, with `localStorage.maktab_db="3"` and `localStorage.maktab_loaded_sources` recording the selected set. Cache is invalidated when the selected source set changes.
3. `buildCorpusIndex` splits lines → `processIndexChunk(35000)` async batches (sync via `ensureCorpusIndexedSync()` when a `?q=` URL search must run immediately) → finalize books/counters.
4. Search: `compileSearchSpec()` → scan corpus with `matchRecordAgainstSpec()` → `allMatches` → sort/filter → batched render (`renderedCount`) → export/print/bookmark.
5. Q&A dataset loads in the background and merges into results.
6. Service worker network-first for HTML/JS (auto-update, one reload on takeover), cache-first for static assets.

URL params: `?q=<query>`; `?tab=books|bookmarks|tools` (PWA shortcuts).

### 5.3 Key functions (by area)
- **Utilities**: `showToast`, `showError`, `escapeHtml`, `escapeRegex`, `safeStorageSet`, `copyTextReliable`, `shareTextNativeOrWhatsApp`, `downloadBlob`, `yieldToMain`.
- **Normalization**: `stripDiacritics`, `normalizeChar`, `normalizeText(text, ignoreDiacritics, …)`, `buildTextWithIndexMap` (maps normalized→original positions for highlighting), `wrapWordBoundary`.
- **Dictionaries/translation**: `initDictionaries`, `lookupEnglishWord`, `translateEnglishQuery` (phrases longest-first → word map → stopword drop → strip leftover Latin), `translateEnglishToUrdu`.
- **Synonyms**: `expandTokenWithSynonyms`, `buildSynonymAltRegex`, `synonymTermMatches`.
- **Query compiler**: `convertUrduRegexToken` (per-token operators) → `splitTopLevelClauses` → `tokenizeClauseItems` (token/group/phrase, negation) → `compilePhraseItem` → `compileExpression` → `matchCompiledClauses` → `compileSearchSpec(raw, options)` (modes: exact, engDirect, synonyms, anyOrder, ignoreDiacritics) → `matchRecordAgainstSpec`.
- **Data/index**: `buildCorpusIndex`, `processIndexChunk`, `ensureCorpusIndexedSync`, MJB loaders (`parseMjbJsPayload`, base resolvers).
- **Books/PDF**: books directory, TOC modal (`openBookTocModal`), `renderBookBreakdownModal`, PDF modal with `navigatePdfPage`, local PDF folder mapping, Drive-image viewer.
- **Lists**: `renderRecentModalList`, `renderBookmarksModal`, `exportBookmarks(format)`, history.
- **Explorers**: `renderSynExplorer`, `renderEngExplorer` (limit 300), `renderEngTranslator`.
- **Fiqh tools** (Tools modal, `openToolsModal`): Zakat (`updateZakatCalculator`, karat rows), Ushr (`updateUshrCalculator`), Fitrana/Fidya (`updateFkCalculator`), Shar'i weights converter (`updateShariahWeightsConverter`), Hijri↔Gregorian (`gregorianToHijriTool`, `hijriToGregorianTool`, `kuwaitiGregorianToHijri`, `runGToHAndAge`, `runHToG`), Hawl calculator (`runHawlCalc`), **Inheritance/Mirath calculator** (`MirasFraction`, `calculateMirasExact`, `runMirasCalculator`, with hajb/exclusion logic and awl/radd).
- **Settings/theme**: `applyTheme`, `applyTypography`, `saveTogglesState/loadTogglesState`, `loadPageBatchSize`, `updateDbInfoBox`, `clearAppCacheAndReload`.
- **Input/UX**: `syncInputDirection` (auto RTL/LTR), `initUrduVirtualKeyboard`, `initVoiceSearch`, `initMobileGesturesAndBackButton` (mobile back button / swipe), `initCalculatorShareButtons`, `initProductionEnhancements`, `applyChromeOffsets`, `syncNetworkPill`, PWA install (`updatePwaInstallUi`, `triggerPwaInstall`).
- **Export**: `exportResults` (TXT/CSV/HTML/print).

### 5.4 UI modules
Header/brand bar · search card + operator drawer · recent searches · home/empty state · results (badges, highlight, load-more, sort/filter, per-book breakdown) · books directory with categories · PDF viewer · Q&A viewer · bookmarks (categories, notes, export) · recently viewed · backup/restore · settings · themes (light/sepia/dark) · mobile bottom tab bar · help modal · video modal · fiqh glossary / synonym explorer / English explorer / tools calculators · keyboard shortcuts · toasts & error boundaries.

---

## 6. Search query language (Urdu operators)

| Symbol | Meaning | Regex |
|---|---|---|
| `۔` | zero or more chars | `.{0,}?` |
| `،` | one or more chars | `.+?` |
| `'` | optional single char | `.?` |
| `؎` or `ْ` | exactly one char | `.` |
| `؟` | 0–2 chars | `.{0,2}` |
| `؛` | previous token optional | `(?:x){0,1}` |
| `ٓ` (madd) | optional char between every letter | `.?` |
| `/` | OR between words | alternation |
| `&` or `|` | OR between clauses | clause split |
| `٪` or `%` | whole word only | lookarounds |
| `٭` | start of text | `^` |
| `x:y` | either letter | `[xy]` |
| `1۔3` | distance 1–3 chars | `.{1,3}` |
| `!` (prefix) | English-direct mode (match PDF filename; synonyms off) | mode switch |
| `( )` | grouping (nestable) | group |
| `"..."` | exact consecutive phrase | `\s+` |
| `-term` | exclude term/group (NOT) | negative clause |

Semantics: clauses OR; tokens within a clause AND (any order if "any order" on, else joined with `.*` in typed order). Exact mode escapes the whole query as a literal. Synonyms are added only to tokens with no other operator. English input is auto-translated unless English-direct. Matching is case-insensitive; highlight regexes come from the matching clause.

---

## 7. Build, packaging & deployment

- **Run locally**: any static server (`python -m http.server`, `npx serve`, or the existing `www` Apache/PHP). Must be served over HTTP(S) (not `file://`) for XHR/service worker.
- **Staging**: `node build/scripts/stage-web.js <dest>` copies `RUNTIME_FILES` (index.html, help.html, vid.html, sw.js, both manifests, jquery, localforage, fatawa.js, fatawa_eng.js, eng_ur_db.js, drive_pages_map.js, data.AM, 3 icons) and fails if `data.AM` < 10 MB. **Keep this list in sync with `sw.js` assets and `index.html` script tags.**
- **Android**: `build/android` — Capacitor 7; `patch-android.js` sets immersive fullscreen; release signed with repo secrets `ANDROID_KEYSTORE_BASE64/_PASSWORD`, `ANDROID_KEY_ALIAS/_PASSWORD` (falls back to debug APK). `versionCode` = workflow run number. `data.AM` bundled in `assets/public`.
- **Windows**: `build/electron` — Electron 40.10.6 + electron-builder 26.18.1; appId `com.maktabatullah.fatawa`; portable x64 `Maktabatullah-Windows-Portable.exe`; `main.js` serves `process.resourcesPath/web` from a loopback-only HTTP server (`127.0.0.1`, random port) and also looks for a `PDF` folder in resources.
- **CI/CD**: `.github/workflows/build-release.yml` on every push to `main`: compute next `vX.Y.Z` tag → Android job (Ubuntu, JDK 21) → Windows job → release job (SHA256SUMS.txt, bilingual notes, GitHub Release). Nothing is built locally.
- **Update caveat**: when changing cached assets, bump `CACHE_NAME` in `sw.js` and the `?v=` query on `eng_ur_db.js/fatawa.js/fatawa_eng.js` script tags.
- **GitHub Pages** deployment is also supported.

---

## 8. Conventions & pitfalls for future development

1. **Single-file app**: edit `index.html` in place; do not split without being asked. Use `var`/function-style consistent with existing code (ES5-ish, IIFE-style scope).
2. **No comments** in code (owner rule).
3. All user-facing text is **Urdu**; keep RTL layout and Jameel Noori Nastaleeq-style font stacks working in light/sepia/dark.
4. Performance: ~222k records in memory; index in chunks of 35,000; avoid per-record DOM work; render results in batches; use `yieldToMain()` for long loops.
5. Always use `escapeHtml` for injected text and `escapeRegex` for literals.
6. Operator characters are Arabic-script punctuation (`۔ ، ؎ ؟ ؛ ٭ ٪ ٓ`), not ASCII — be careful with encoding (files are UTF-8; Windows PowerShell may display mojibake).
7. `data.AM` is 41 MB — never load it into tooling wholesale; use sampling.
8. Dataset line format must be preserved exactly or the parser/book grouping breaks.
9. Persisted settings keys are part of backup format (v3) — keep backward compatibility (v2 import).
10. PDFs are expected at `../PDF/` relative to the app (configurable via `maktab_pdf_base`, or attach a local folder in Settings).
11. Large generated data files (`drive_pages_map.js`, `metadata/*.json`) are machine-generated; don't hand-edit.
12. Docs to update when features change: `README.md`, `CLIENT-README.md`, `FEATURES.md`, and `help.html`.

---

## 9. Quick-start prompts for Gemini

- "Using thisProjectContext.md, add a new operator to the query compiler" → touch `convertUrduRegexToken`, `help.html`, README §6.
- "Add a new calculator" → Tools modal markup + `openToolsModal` + new `update…Calculator` function in `index.html`.
- "Add synonyms" → add `inp = inp.rp("a-b-c")` lines to `fatawa.js`.
- "Add English terms" → append `eng/alt-اردو|` entries to `eng_ur_db.js` or keys to `fatawa_eng.js`.
- "Add books to the index" → append correctly formatted lines to `data.AM`; ensure the PDF exists in the PDF folder.
- "Release" → push to `main`; CI builds APK/EXE.
