# 🕋 Maktabatullah — All Books Search
## 📊 Comprehensive Feature & Module Report

**Application:** Maktabatullah / Maktaba Jibreel Advanced Search Engine
**Type:** Offline-first, static, single-page research application (PWA)
**Version:** 5 (service worker `maktabatullah-v14`, data flag `db = "3"`)
**Author:** Yasin Ullah — Bannu Software Solutions
**Platforms:** Desktop and mobile browsers (Chrome, Edge, Firefox, Safari); installable PWA; **Android APK** and **Windows portable EXE** built by GitHub Actions
**Backend:** None — 100% client-side

> This report documents every module, capability, interaction and data flow present in the current build, including the additions made after the original release: the rewritten recursive operator engine, six persisted search toggles, live search suggestions, boolean exclusion (`-`), exact phrase quotes, results-by-book breakdown, books directory with categories/sorting and per-book TOC, upgraded PDF viewer (page navigation, same-page topics panel, 404 fallback), local PDF attachment, categorized bookmarks with notes and recently viewed history, Fiqh glossary/synonym explorer & Zakat calculator (`Alt+T`), versioned JSON backup/restore (`version: 3`), themes and four typography families including Calibri, service-worker offline shell, mobile tab bar, help page and upgraded video player, plus transitive Urdu synonym closure, inflection/prefix-aware synonym lookup, curated Roman Urdu & English inflection translation with typo correction, and verified "did you mean" alternatives for few- or zero-result searches.

**At a glance**

| Metric | Value |
|---|---|
| Indexed topic records | **221,900** |
| Referenced book volumes | **620** |
| Data file size | **41,601,935 bytes (~41.6 MB)** |
| Urdu synonym groups | **334 unique groups / 341 definitions / 793 linked terms** |
| English → Urdu dictionary | **~9,900 term pairs** + Roman Urdu map + Islamic phrase map |
| Search operators | **16 one-tap chips** plus extended forms (`x:y`, distance ranges, `"phrase"`, `-exclude`, `()` grouping) |
| Search toggles | **6** (persisted in `maktab_toggles_v1`) |
| Result batch size | **25 / 50 / 100 / 200 rows** (configurable, auto-load + manual) |
| Export formats | **4** (TXT, CSV, HTML, Print/PDF) + Bookmark TXT/HTML/JSON |
| Backup format | Versioned JSON (`version: 3`) |
| Storage | `localStorage` (settings/toggles/bookmarks/recent/history) + localForage `QuranData` |

---

## 📦 Distribution & Auto-Builds

| Deliverable | Direct link | Notes |
|---|---|---|
| 🤖 **Android Live APK (Recommended)** | [Maktabatullah-live.apk](https://github.com/yasinULLAH/MaktabaJibreelAllBooksSearch/releases/latest/download/Maktabatullah-live.apk) | Thin self-updating shell pointing at GitHub Pages PWA; reused when Android shell is unchanged |
| 🤖 **Android Offline APK** | [Latest release (`Maktabatullah-v<ver>-offline.apk`)](https://github.com/yasinULLAH/MaktabaJibreelAllBooksSearch/releases/latest) | Pure Android SDK WebView, immersive fullscreen, all `.AM` indexes + `drive_pages_map.js` + Unicode catalog bundled via `https://appassets.androidplatform.net/` |
| 🪟 **Windows portable EXE** | [Maktabatullah-portable.exe](https://github.com/yasinULLAH/MaktabaJibreelAllBooksSearch/releases/latest/download/Maktabatullah-portable.exe) | Single offline portable file, no installer, starts fullscreen (`F11` toggles) |
| 🌐 **Web / PWA** | [yasinullah.github.io/MaktabaJibreelAllBooksSearch](https://yasinullah.github.io/MaktabaJibreelAllBooksSearch/) | Auto-updating PWA |
| 🏷️ **Latest release** | [Releases page](https://github.com/yasinULLAH/MaktabaJibreelAllBooksSearch/releases/latest) | Version, changelog, `SHA256SUMS.txt` |
| ⚙️ **Build workflow** | [`.github/workflows/build-release.yml`](.github/workflows/build-release.yml) | Runs on every push to `main` |

**How the pipeline works**

1. **Versioning** — the next semantic version is derived from the newest `vX.Y.Z` tag (`v1.0.0` → `v1.0.1` …). Android `versionCode` = workflow run number.
2. **Android** — Ubuntu runner: JDK 17 + Gradle 8.7 + Android SDK 34, pure Android SDK dual-flavor project (`bundled` + `live`, empty `dependencies {}`), V1/V2/V3 release signing, verified with `zipalign -c 4`, `apksigner verify --verbose --print-certs`, and SHA-256 digest check.
3. **Windows** — `windows-latest`: Electron 33 + `electron-builder` `portable` target serving bundled offline assets from a loopback-only HTTP server; optional `PDF/` and `unicode_data/packs/` folders next to the EXE are served automatically.
4. **Release** — publishes both APKs, `Maktabatullah-portable.exe`, `SHA256SUMS.txt`, bilingual notes, and bumps `version.json` + `sw.js` `CACHE_NAME`.

**Signing:** both APKs are signed with the same permanent RSA 2048 keystore stored only in repository secrets (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`), so each variant updates cleanly over its own older versions. Because `live` uses package ID `com.maktabatullah.allbooks.live`, both APKs can coexist side by side and their saved data is not shared.

---

## 🧩 Module & Feature Matrix

| 📋 Module & Features | ✨ Key Capabilities | 🔐 Access & Data Behaviour |
|---|---|---|
| **🔍 Core Search Engine**<br>✅ 221,900-record in-memory index<br>✅ Recursive multi-clause boolean matching & `-exclude`<br>✅ Live search suggestions dropdown<br>✅ Smart "did you mean" / alternatives panel for few or zero results<br>✅ Case-insensitive evaluation<br>✅ Search timing in milliseconds + translation preview<br>✅ Empty-state and error handling<br>✅ `?q=` deep-link search & Share Link button<br>✅ Configurable incremental rendering (25/50/100/200) | ⚡ Millisecond scans across the full corpus<br>📊 `Total Result` + elapsed-time + translated-query readout<br>🧠 Recursive clause/group/token AST with AND-inside/OR-between/NOT semantics<br>💡 Keyboard-navigable autocomplete from history, starter topics, synonyms & English terms<br>🔗 Any `index.html?q=…` or help link pre-fills and runs a query; Share button copies URL<br>♻️ Search state retained for sort/filter/breakdown/export | 🔐 Fully client-side; no query leaves the device<br>🧾 Unbalanced groups or invalid patterns reported in a readable Urdu banner<br>💾 No network call per search<br>👁️ Results limited to what the local index contains |
| **✍️ Urdu Operator Language**<br>✅ `۔` zero-or-more characters<br>✅ `،` one-or-more characters<br>✅ `'` optional single character<br>✅ `؎` / `ْ` exactly one character<br>✅ `؟` zero-to-two characters<br>✅ `؛` previous token optional<br>✅ `ٓ` optional letter between characters<br>✅ `/` OR between words<br>✅ `&` (or pipe) OR between phrases<br>✅ `-` exclusion (NOT)<br>✅ `"..."` exact sequential phrase<br>✅ `٪` / `%` whole-word match (leading or trailing)<br>✅ `٭` start anchor<br>✅ `x:y` either-character class<br>✅ `1۔3` distance range<br>✅ `!` English/PDF shortcut<br>✅ `()` recursive grouping | 🧠 Regex power without regex syntax<br>🔤 Natural Urdu punctuation doubles as operators<br>🎯 Root, partial-spelling, optional-letter, exclusion, exact phrase and distance searches<br>🧩 Multi-clause union & nested group queries (works with Any Order ON or OFF)<br>📚 16 in-app operator chips with tooltips<br>🧪 Clickable sample queries in help & `help.html` | 🔐 Operators only affect the local query compiler<br>🛡️ Stray ASCII regex chars (`+`, `.`, `?`, `[`) safely escaped; literal mode bypasses operators<br>⚠️ Malformed groups surface a readable Urdu error<br>👁️ `!` in main search switches the English toggle visually; secondary filter keeps main toggles intact |
| **🔄 Urdu Synonym Expansion**<br>✅ 341 synonym definitions<br>✅ 334 unique groups / 793 linked terms<br>✅ Union-find transitive synonym closure<br>✅ Urdu inflection, prefix & Arabic article handling<br>✅ Fiqhi terminology (نماز/صلوۃ، حیض/ماہواری، زکات/زکوۃ)<br>✅ Compound-word matching<br>✅ Short-term exact-match guard<br>✅ Whole-word synonyms supported<br>✅ Deduplicated alternatives<br>✅ Searchable Synonym Explorer (`Alt+T`) | 🧠 Automatic semantic broadening<br>📖 Builds a transitive synonym graph from `inp.rp(...)` groups at startup & exposes them in the Glossary modal<br>🔁 Same synonym never added twice<br>✂️ Disabled automatically in English-direct mode<br>🚫 Ignored in exact mode, exclusions, and on operator-bearing tokens | 🔐 Local dictionary only<br>💾 No external calls<br>👁️ User can disable with one toggle<br>📊 Group count displayed on the home dashboard |
| **🇬🇧 English → Urdu & English-Direct Search**<br>✅ ~9,900 bilingual term pairs<br>✅ Curated Roman Urdu spellings & function words<br>✅ English inflection forms & fuzzy typo correction<br>✅ Islamic phrase map (`how to pray`, `sajdah sahw`, `islamic banking`, `eid prayer`, `fitrana`)<br>✅ Longest-phrase-first replacement<br>✅ Multi-sense `/` & multi-word `/` phrase alternatives<br>✅ English stopword filtering<br>✅ PDF filename search & highlight in direct mode<br>✅ `!` prefix shortcut<br>✅ Searchable English–Urdu Fiqh Glossary (`Alt+T`) | 🌐 English/Roman-Urdu queries automatically converted to Urdu with translation & correction summary in `queryMeta`<br>📚 English book/PDF names searchable & highlighted (`!QAMOOS`)<br>🔀 Synonyms and English modes mutually exclusive<br>🧹 Zero-width chars & punctuation sanitized; untranslated Latin text removed safely<br>🈯 Fallback: if nothing translates, returns zero results clearly | 🔐 Dictionary loaded from local JS files<br>💾 No translation service or API<br>👁️ Toggle state visible, persisted, and mutually enforced<br>🧾 Dictionary regex metacharacters sanitized before compilation |
| **🕌 Diacritics & Letter Normalization**<br>✅ Arabic/Urdu harakat stripping + zero-width cleanup<br>✅ `آ/أ/إ/ٱ → ا`<br>✅ `ي/ى/ئ → ی`<br>✅ `ہ/ھ/ة/ۃ/ه → ہ`<br>✅ `ك → ک`, `ؤ → و`<br>✅ Index map back to original text (supports both diacritics ON & OFF)<br>✅ Whole-word highlight expansion | 🔤 Spelling variants no longer hide results<br>📖 Both corpus and query normalized consistently<br>🎯 Highlights land on the correct original letters whether **اعراب نظرانداز** is ON or OFF<br>🔍 Optional via **اعراب نظرانداز**<br>📐 Handles diacritics inside matched words | 🔐 On-device normalization<br>🧾 Original text preserved for display/export<br>👁️ Toggle lets purists search and highlight the raw diacritic form<br>💾 No mutation of `data.AM` |
| **🎛️ Search Modes & Toggles**<br>✅ Synonyms (default on)<br>✅ English search (default off)<br>✅ Ignore diacritics (default on)<br>✅ Ignore word order (default on)<br>✅ Character-by-character literal mode<br>✅ Live/debounced search<br>✅ Persisted toggle preferences (`maktab_toggles_v1`)<br>✅ Book-scope selection & Results-by-Book breakdown<br>✅ Enter-to-search & Back-to-Top button<br>✅ Clear-input control | 🧠 Six independent behaviours, visually active/inactive and saved across reloads<br>⏱️ 280 ms debounce for live mode<br>📌 Any-order = all tokens/groups somewhere; strict = in typed order<br>🔒 Exact mode bypasses operators/translation<br>🖱️ One-click book scoping & per-book match breakdown | 🔐 Preferences persisted locally and included in v3 backup<br>👁️ Enabling synonyms disables English, and vice versa<br>⚠️ Live search can be heavy on very old devices<br>🧾 Toggles re-run the current query immediately |
| **📄 Results & Highlighting**<br>✅ Sequence numbers<br>✅ Yellow query highlights<br>✅ Green secondary-filter highlights<br>✅ Overlap merging<br>✅ Urdu word-boundary expansion<br>✅ Book link + page tag + PDF tag (in English mode)<br>✅ Open / TOC / Copy citation / Bookmark actions<br>✅ Empty-state guidance & Book Breakdown modal | 🖍️ Context-aware highlights that mark the whole word<br>📚 One-click "only this book" from a result or from Results-by-Book breakdown<br>📋 Citation copy: `topic — book، صفحہ N`<br>⭐ Bookmark state reflected and synced across views<br>📱 Touch-friendly action buttons | 🔐 All rendered text HTML-escaped<br>🛡️ Prevents markup injection from data<br>🧾 Up to 60 highlight ranges per regex per record<br>👁️ Actions available without leaving the list |
| **♾️ Incremental Paging**<br>✅ Configurable batch size (25 / 50 / 100 / 200)<br>✅ "مزید دکھایئے (X / Y)" button<br>✅ Auto-load near page bottom<br>✅ Preserves scroll position<br>✅ Works with sort, filter & book view | ⚡ Fast first paint even with thousands of matches<br>🖱️ Manual or automatic continuation<br>📊 Progress counter in the button<br>🔄 Re-render resets cleanly on new search | 🔐 No server pagination; preference saved in `maktab_page_size`<br>💾 Entire result set stays in memory for export<br>👁️ Loading stops when all results are shown |
| **🧹 Secondary Result Filter**<br>✅ Filters only current matches<br>✅ Same operator syntax (with grouping & `-exclude`)<br>✅ Green highlight layer<br>✅ `X (از Y)` count<br>✅ Inline clear (`×`) restores full set<br>✅ `Alt+F` shortcut | 🎯 Two-stage research: broad search → narrow refinement<br>⚡ No corpus re-scan<br>🖍️ Distinguishes refinement hits visually<br>📉 Instantly reduces large result lists without mutating main search toggles | 🔐 Local only<br>🧾 Invalid filter shows an error, original set retained<br>👁️ Input disabled until results exist<br>💾 Filter clears automatically on a new empty query |
| **↕️ Sorting**<br>✅ Original index order<br>✅ Book title (Urdu collation)<br>✅ Page number<br>✅ Shortest raw title | 📚 Group by book for systematic reading<br>📄 Page order for page-by-page work<br>✂️ Short titles for quick scanning<br>🔁 Sort applies to current filtered set | 🔐 Client-side array sorting (null-book safe)<br>💾 No data mutation<br>👁️ Dropdown is always visible with results |
| **📤 Export & Print**<br>✅ TXT list<br>✅ CSV (UTF-8 BOM)<br>✅ Standalone HTML report<br>✅ Print / Save as PDF<br>✅ Print-optimized stylesheet<br>✅ Toast confirmation<br>✅ Empty-set guard | 📊 CSV columns: Topic, Book, Page, PDF<br>🖨️ Hides nav, actions, modals, back-to-top and tab bar when printing<br>📄 Prevents result rows from splitting across pages<br>💾 One-click Blob download<br>📱 Mobile print where supported | 🔐 Export only what is currently visible/filtered<br>🧾 HTML output escaped<br>📝 No server upload<br>⚠️ Shows a toast if there is nothing to export |
| **🕘 Search History & Recently Viewed**<br>✅ Recent-query chips<br>✅ Click to re-run<br>✅ Remove one (×)<br>✅ Right-click / long-press delete<br>✅ Clear all & 25–30 item cap<br>✅ Legacy history migration<br>✅ Recently Viewed rulings tab (`maktab_recent_v1`, 40 items) | 🔁 Fast repetition of daily queries & instant reopen of recently read rulings<br>🧹 Individual or bulk cleanup<br>💾 Persisted per browser<br>📦 Included in v3 backups<br>🔄 Legacy `searchT` format imported once | 🔐 Stored in `localStorage` only<br>👁️ Visible only to this browser profile<br>🗑️ Clearing site data removes it unless backed up |
| **🏠 Home Dashboard**<br>✅ Four live statistics<br>✅ 10 starter topic chips<br>✅ 18 random highlights<br>✅ Shuffle button<br>✅ Corpus/book counters in header<br>✅ Responsive stat grid | 📊 Total issues, books, synonym groups, English terms<br>⚡ One-click entry into common topics<br>🎲 Discovery of unfamiliar rulings<br>🔄 New random set on demand | 🔐 Counts derived from local data<br>👁️ Stats update after indexing<br>💾 No personal data displayed |
| **📚 Books Directory**<br>✅ All 620 books<br>✅ Category filter chips (فتاویٰ، فقہ، عبادات، نکاح، معاملات)<br>✅ Book sorting (alphabetical / most / least entries)<br>✅ Per-book topic counts & PDF filename sub-label<br>✅ Search by Urdu title or PDF filename<br>✅ Normalized matching<br>✅ Two-pane desktop layout & mobile-friendly list | 🔎 Instant book lookup & category browsing<br>🔤 Spelling-insensitive search & disambiguation for shared titles<br>📖 Select a book to load its TOC<br>🔢 Entry counts guide research<br>🎯 Direct path to book-scoped search | 🔐 Local index only<br>👁️ `Alt+L`, header button, picker, or mobile tab<br>💾 No book file access required to browse |
| **📑 Per-Book Table of Contents**<br>✅ Page-sorted entries<br>✅ Topic + page tags<br>✅ TOC-specific search<br>✅ Open entry from TOC<br>✅ Highlight and scroll to current page<br>✅ "Search only this book" action (also lists all book topics when query is empty) | 📖 Read a book's structure without opening it<br>🎯 Jump directly to a topic<br>📌 Current page kept in view<br>🧭 Filter the whole search to this volume | 🔐 Local only<br>👁️ Highlights the referenced page<br>💾 TOC regenerated from the index on demand |
| **🎯 Book-Scoped Search & Breakdown**<br>✅ Active-filter strip<br>✅ Book title display<br>✅ Clear (×) control<br>✅ Applies to all next searches<br>✅ Accessible from results, directory, TOC, and Results-by-Book modal | 🔬 Deep-dive into one volume or compare match distribution across books<br>🚫 Excludes unrelated books<br>⚡ Instant narrowing<br>🧹 One click to restore global search | 🔐 Session-scoped filter<br>👁️ Visible strip prevents confusion<br>💾 Cleared on reload |
| **📄 PDF Viewer**<br>✅ Embedded iframe at `#page=N`<br>✅ Page `-` / `+` & direct page jump<br>✅ In-viewer Bookmark toggle<br>✅ Same-page & adjacent topics panel (`صفحے کے مسائل`)<br>✅ 404 / missing-PDF fallback overlay with local folder picker<br>✅ Book title + page in header<br>✅ Fullscreen mode & Open in new tab<br>✅ Jump to book TOC & Dismissible notice | 📖 Read the referenced page with page controls and adjacent topic index<br>🖥️ Fullscreen for long reading<br>🔗 New tab for external tools<br>🧭 Instant fallback to same-page topics or local PDF attachment when server PDFs are absent<br>ℹ️ Explains loading source | 🔐 No file upload<br>🧾 Resolved path shown to user; same-origin `HEAD` check detects missing files cleanly<br>💾 Closing resets the frame and exits fullscreen<br>⚠️ Missing PDFs degrade gracefully to local attach / TOC / page topics |
| **💻 Local PDF Attachment**<br>✅ Directory picker (`webkitdirectory`) from Settings or PDF Viewer<br>✅ Case-insensitive filename map<br>✅ Object-URL loading with automatic `revokeObjectURL` cleanup<br>✅ Attached-file counter<br>✅ No copying/uploading<br>✅ Overrides base path when matched | 📂 Use copyrighted PDFs without hosting them<br>⚡ Instant local page loads<br>🔒 Files stay on the device<br>🔄 Re-attach per session without memory leaks | 🔐 Browser-granted read access only<br>🧾 Nothing transmitted or stored permanently<br>👁️ Status line reports count<br>⚠️ Mapping ends with the session |
| **🎬 Video / YouTube Entries**<br>✅ Detects `youtube.com` & `youtu.be` result links<br>✅ Opens centered popup player (`vid.html`)<br>✅ Title passed to player & Theme/Font synced<br>✅ "Watch on YouTube" + inline YouTube embed toggle<br>✅ Local video file picker (`<input type="file" accept="video/*">`)<br>✅ Speed control 1x–2x + keyboard shortcuts (`Space`, `←`/`→`, `F`)<br>✅ Configurable local video folder & error guidance | 🎥 Handles multimedia index entries online or offline<br>🎛️ 1x, 1.25x, 1.5x, 1.8x, 2x<br>📂 Plays local `.mp4` files even over `http://` / `https://` via file picker<br>💾 Remembers video base path<br>↩️ Return-to-search button | 🔐 Uses public YouTube links<br>🧾 Local path stored in `localStorage` (`maktab_video_base`)<br>🌐 YouTube requires internet<br>⚠️ File picker bypasses browser `file:///` cross-origin blocks |
| **⭐ Bookmarks & Collections**<br>✅ Toggle from any result or PDF viewer<br>✅ Star state (☆/★) synced across views<br>✅ Header + mobile badges<br>✅ Bookmark categories (`عام`, `عبادات`, `معاملات`, `نکاح و طلاق`, `تحقیق`) + filter<br>✅ Search bookmarks + copy citation<br>✅ Open original page & Delete/Clear all with confirmation<br>✅ JSON / TXT / HTML export | 🔖 Build an organized personal research library<br>💾 Survives reloads<br>🔍 Find saved items by text, book, category, or note<br>📤 Portable JSON, TXT & HTML<br>🧾 Preserves topic/book/pdf/page/href/category/timestamp | 🔐 `localStorage` (`maktab_bookmarks_v2`)<br>👁️ Per browser profile only<br>🗑️ Clear-all asks for confirmation<br>📦 Included in full v3 backup |
| **📝 Personal Notes**<br>✅ Per-bookmark note field<br>✅ Debounced auto-save on input & change<br>✅ Toast confirmation<br>✅ Included in bookmark search<br>✅ Exported with bookmarks (JSON/TXT/HTML) & backup | ✍️ Record why a citation matters<br>🔎 Retrieve notes later<br>📚 Combine citation + commentary<br>💾 No length limit enforced beyond browser storage | 🔐 Notes never leave the device<br>👁️ Only visible in the bookmarks dialog<br>📦 Backed up in JSON |
| **🕌 Fiqh Glossary, Synonym Explorer & Zakat Calculator**<br>✅ Searchable 334 Urdu Synonym Groups<br>✅ Searchable English–Urdu Fiqh Glossary (`FATAWA_ENG_MAP` + `eng_ur_db.js`)<br>✅ One-click search from any term<br>✅ Live Zakat Calculator (2.5% + Nisab check)<br>✅ Shar'i Measures & Weights reference table (`Alt+T`) | 📖 Explore hidden synonym & translation dictionaries interactively<br>🧮 Calculate Zakat across gold, silver, cash, trade goods & deductible debts<br>📏 Quick Hanafi reference for Nisab, Qasr distance, Sadaqah al-Fitr & Mahr Fatimi | 🔐 100% client-side calculation & local dictionary lookup<br>💾 No personal financial data stored or sent<br>👁️ Accessible from topbar & `Alt+T` |
| **💾 Backup & Restore**<br>✅ Versioned JSON (`version: 3`, backward-compatible with v2)<br>✅ Bookmarks + categories + notes<br>✅ Search history + Recently Viewed<br>✅ Search toggles + page size<br>✅ Theme, font size, font family (incl. Calibri), PDF & video base paths<br>✅ Validated import & error on malformed JSON | 📦 One-file migration between devices<br>🕒 Human-readable snapshot<br>🔄 Partial restore of valid sections with input sanitization<br>✅ Toast success feedback<br>🛡️ Invalid files rejected safely | 🔐 User-initiated download only<br>🧾 No cloud, account or sync<br>⚠️ Does not include `data.AM` or PDFs<br>💾 Local attachment not persisted |
| **⚙️ Settings Hub**<br>✅ PDF base path + reset<br>✅ Local PDF folder picker<br>✅ Theme selector<br>✅ Font-size slider (15–28 px)<br>✅ Four-font family selector (incl. Calibri)<br>✅ Reset all preferences button<br>✅ Live DB + storage usage readout<br>✅ Clear cache & reload / Reload `data.AM` / Load custom `.AM`<br>✅ Backup/restore | 🎛️ Central configuration for all preferences<br>🔁 Recover from stale caches<br>📂 Swap datasets without code changes<br>📊 See corpus size & storage estimate at a glance<br>♻️ Refresh data or reset preferences on demand | 🔐 Admin/user-controlled local settings<br>🧾 Destructive actions confirm first<br>👁️ Values persist across sessions<br>⚠️ Cache clear unregisters service workers |
| **🎨 Themes & Typography**<br>✅ Light theme<br>✅ Sepia study theme<br>✅ Dark theme<br>✅ One-click theme cycling button<br>✅ Meta theme-color sync<br>✅ Font-size control<br>✅ Four font families (`Jameel Noori Nastaleeq`, `Noto Nastaliq Urdu`, `Calibri`, `System UI`)<br>✅ RTL layout & `dir="auto"` inputs<br>✅ Font family synced to `help.html` & `vid.html` | 🌗 Day/night reading comfort<br>👁️ Larger text for accessibility<br>📖 Nastaliq, Calibri, or clean System UI fonts persisted across reloads<br>📱 Mobile status-bar color matches theme<br>🖨️ Print forces high-contrast white/black | 🔐 Preferences in `localStorage` (`maktab_font_family`, etc.)<br>👁️ Applied on load across pages<br>🧾 CSS variables only, no remote fonts required<br>💾 Restored from backups |
| **📱 Responsive & Mobile UI**<br>✅ Bottom tab bar (search/books/bookmarks/settings)<br>✅ Active-tab highlighting<br>✅ Bookmark badge<br>✅ Bottom-sheet dialogs with drag handle<br>✅ Book picker & Tools accessible on mobile<br>✅ Wrapping toolbars & Notch-safe viewport<br>✅ Touch-friendly targets | 📲 App-like phone experience<br>🧭 One-thumb navigation<br>👁️ Desktop nav hides on small screens<br>🔄 Dialog ↔ tab state sync<br>📐 Grids collapse gracefully | 🔐 Same local data on phone and desktop (per device)<br>👁️ Full feature parity on mobile<br>💾 PWA install supported |
| **📲 PWA & Offline Shell**<br>✅ Web app manifest (`lang: "ur"`, `dir: "rtl"`)<br>✅ `224×222` `icon.png`<br>✅ Standalone display<br>✅ Theme/background colors<br>✅ Service worker precache (`maktabatullah-v14`)<br>✅ Network-first app shell with `{ ignoreSearch: true }` offline match<br>✅ Cache-first static assets<br>✅ Old-cache cleanup & `skipWaiting` + `clients.claim`<br>✅ Single reload on update & `.am`/`.pdf` excluded | 🌐 Works offline after first load<br>🏠 Installable home-screen app<br>⚡ Fast repeat launches<br>🔄 Updates propagate automatically<br>🎯 Large data handled separately via localForage<br>🔒 Registration only in secure contexts | 🔐 HTTPS/localhost required for SW<br>🧾 Shell assets cached locally<br>💾 Corpus cached under `QuranData`<br>⚠️ PDFs are never cached by the SW |
| **⏳ First-Load Data Pipeline**<br>✅ XHR download with progress<br>✅ MB + percentage display<br>✅ 41,601,935-byte fallback total<br>✅ Monotonic progress bar<br>✅ 99% cap until parsing<br>✅ localForage write (`QuranData`)<br>✅ `db = "3"` cache flag<br>✅ Retry action<br>✅ Local-file fallback<br>✅ Chunked indexing (35k records) | 📊 Clear feedback on a large first load<br>⚡ Subsequent loads skip the network<br>🧠 In-memory index built in batches<br>🛟 Recoverable from missing/blocked data<br>📂 Works with a user-supplied `.AM` | 🔐 Data file stays local after download<br>🧾 No credentials or tracking<br>💾 Browser storage usage ~42 MB<br>⚠️ Private mode may discard the cache |
| **🧠 Corpus Indexer**<br>✅ Line and `--1--` splitting<br>✅ Anchor/HTML parsing<br>✅ Topic/book/page extraction<br>✅ PDF filename extraction<br>✅ Book grouping<br>✅ Title sorting<br>✅ Normalized search text<br>✅ Page-hash parsing<br>✅ Plain-text fallback<br>✅ Synchronous mode for deep links | 🏗️ Turns a 41 MB text file into a queryable model<br>📚 Builds 620 book objects<br>🔗 Keeps href/page for navigation<br>⚡ Async indexing keeps UI responsive<br>🎯 Deep-linked searches index immediately | 🔐 Entirely local parsing<br>🧾 Malformed lines skipped safely<br>💾 Index lives in memory per session<br>⚠️ Large corpora consume RAM |
| **🆘 Error Handling & Feedback**<br>✅ Toast notifications<br>✅ Red error banner<br>✅ Info banner style<br>✅ Regex error messages<br>✅ Load-failure panel<br>✅ Retry + file pickers<br>✅ Confirmation dialogs<br>✅ Empty states<br>✅ Invalid-backup detection | 💬 Immediate, non-blocking feedback<br>🛟 Multiple recovery paths<br>🧭 Clear next-step guidance<br>🔔 2.4-second toasts<br>⚠️ Destructive actions gated | 🔐 Errors never expose stack traces to users<br>🧾 Messages are user-readable Urdu<br>👁️ Banners dismiss on the next successful action |
| **🔤 RTL, Urdu & Accessibility**<br>✅ `lang="ur" dir="rtl"`<br>✅ Nastaliq typography<br>✅ Auto-direction inputs<br>✅ LTR paths/code<br>✅ Keyboard shortcuts<br>✅ Visible focusable controls<br>✅ Semantic buttons and labels<br>✅ High-contrast print mode<br>✅ Adjustable text size | 🇵🇰 Native Urdu reading experience<br>⌨️ `/`, `Ctrl+K`, `Alt+F/L/B`, `Esc`, `Enter`<br>📐 Correct punctuation direction<br>👁️ Larger fonts for low vision<br>🖨️ Legible printed output | 🔐 No special permissions<br>👁️ Shortcuts disabled inside text fields where appropriate<br>📱 Touch alternatives for all shortcuts<br>💾 Preferences persisted |
| **📖 Help & Onboarding**<br>✅ In-app help modal<br>✅ Full operator table<br>✅ Clickable sample queries<br>✅ Standalone `help.html`<br>✅ YouTube tutorial link<br>✅ Toggle explanations<br>✅ Shortcut list<br>✅ `?q=` demo links | 🎓 Learn operators by trying them<br>🔗 Shareable examples<br>🧭 Separate full guide page<br>📺 Video learning path<br>🆕 Low-training onboarding | 🔐 Static local pages<br>👁️ Help modal preserves current search<br>🌐 YouTube link opens externally |
| **🗃️ Data Integrity & Privacy**<br>✅ No backend or accounts<br>✅ No analytics/tracking<br>✅ No cookies for tracking<br>✅ HTML escaping on render<br>✅ Escaped regex literals<br>✅ Local-only storage<br>✅ User-controlled export<br>✅ Confirmation for deletion | 🔒 Research privacy by design<br>🛡️ Output encoding mitigates injection<br>📦 Portable, transparent JSON data<br>🧹 User can clear everything from settings/browser<br>🌐 Only YouTube links leave the device | 🔐 Data resides in the user's browser/profile<br>👁️ No third party can read history/bookmarks<br>⚠️ Clearing site data is irreversible without backup<br>📄 PDFs remain wherever the user stores them |
| **⚡ Performance & Reliability**<br>✅ Pre-built in-memory index<br>✅ 50-row render batches<br>✅ Debounced live search<br>✅ 60-match highlight guard<br>✅ Chunked indexing<br>✅ Cached corpus via localForage<br>✅ Cached app shell via SW<br>✅ Object URLs for local PDFs<br>✅ No per-keystroke network calls | 🚀 Fast repeat searches<br>📱 Responsive UI during indexing<br>🧠 Controlled memory growth<br>♻️ Instant reopen after first load<br>🔋 Fewer network requests | 🔐 Cache is same-origin only<br>🧾 Stale-cache recovery via settings<br>💾 Storage quota applies<br>⚠️ First search after each load waits for indexing |
| **🌐 Deployment & Portability**<br>✅ Static hosting ready<br>✅ GitHub Pages compatible<br>✅ Localhost testing<br>✅ `file://` fallback with manual data picker<br>✅ Shareable `?q=` URLs<br>✅ Custom dataset support<br>✅ No build step<br>✅ No dependencies to install | 📦 Copy files and run<br>☁️ Deploy on any static host<br>🔗 Deep-link teaching material<br>🧩 Swap datasets without code changes<br>🧑‍💻 Easy maintenance | 🔐 HTTPS recommended for PWA<br>🧾 No server configuration or secrets<br>💾 PDF folder optional and external<br>⚠️ Copyrighted PDFs should not be published |

---

## 🆕 Additional Modules & Recent Additions

| Module | Key Capabilities | Behaviour |
|---|---|---|
| **🌍 Quadlingual Corpus + Display Languages (Dec 2026)**<br>✅ All 18 `.AM` corpora upgraded to 4 language segments (Urdu \| English \| Roman Urdu \| Arabic) — ~2.45M records, line-for-line compatible with the previous parser<br>✅ Direct multilingual search: English, Roman Urdu, Arabic and Urdu queries match their own language segments; English queries additionally expand through the Urdu dictionary as fallback clauses<br>✅ 6 display-language modes (`both` UR+EN default, `ur`, `en`, `roman`, `ar`, `all`) for results, TOC, books directory, bookmarks, recent, citation, share and exports<br>✅ Full UI i18n (`UI_I18N` dicts × 5 + `data-i18n` attribute pipeline) with RTL/LTR switching<br>✅ Modal book titles in 4 languages (per-book modal vote)<br>✅ Header language pills + Settings selector, persisted in `maktab_display_lang`<br>✅ Parser hardening: single-quoted hrefs, mid-line anchors (Deoband), wrapped-anchor joining, tatweel-insensitive Arabic normalization<br>✅ **Staged loading:** ~100 MB quick-start (app opens fast) + background part-by-part fill with live corpus growth, per-chunk IndexedDB persistence, resumable manifest, connection-loss countdown + auto-resume on `online`, manual Resume button, zero-request relaunch when fully cached | 🌐 One corpus, four languages<br>🔍 Query in any language, jump to the same PDF page<br>👥 Accessible to Urdu, English, Roman-Urdu and Arabic readers<br>⚡ Fast first open, resilient to offline/browser-close mid-load<br>💾 Old caches auto-invalidated (`maktab_db=5`); bookmarks preserved via href+page fallback | 🔐 Data from sister repo `urdu-english-fiqh-corpus` (CC-BY 4.0)<br>📦 dataRef 10 parts / All 7 parts / data 3 parts (line-boundary splits)<br>⚠️ ~2% untranslated lines display as before<br>🛠️ Regenerate with `scripts/make-quadlingual-parts.js` + bump `MAKTAB_DATA_VERSION` |
| **🌐 Full UI Internationalization (i18n) (Dec 2026)**<br>✅ `UI_I18N` dictionaries × 5 (both/ur/en/roman/ar), ~300 keys each<br>✅ `data-i18n` / `data-i18n-placeholder` / `data-i18n-title` / `data-i18n-fn` attribute pipeline for static markup<br>✅ `uiText(key)` / `uiTextFn(key)(...)` for dynamic strings (toasts, counters, row builders)<br>✅ Full translations of header, search card, all modals, all 6 fiqh calculators (Zakat incl. karat helper, Ushr, Fidya/Kaffara/Fitrana, Hijri/Hawl, Mirath, Shar'i weights), settings, backup, PDF/QA/Unicode readers<br>✅ Function-valued keys for parameterized strings (counts, warnings, sums) | 🗣️ The entire interface switches language with one tap<br>🧭 Missing keys fall back to Urdu silently<br>♿ Pill states carry `role=status` + `aria-live=polite` + hover titles | 🔐 Same dictionary system as the fatawa-and-fiqh reference app, extended to 5 dicts |
| **⚡ Staged Loading & Offline Resilience (Dec 2026)**<br>✅ ~100 MB quick-start set (dataRef parts 1-2) opens the app; overlay progress covers download **and** index build<br>✅ Background fill: remaining parts load one-by-one, each persisted to IndexedDB (`am:<url>`) on arrival and appended to the live corpus (books/stats/search coverage grow in real time)<br>✅ Header progress pill: parts + percent + MB, hover tooltip, countdown on connection loss, auto-retry, auto-resume on `online`, manual **Resume** button<br>✅ 45 s stall watchdog aborts frozen transfers; browser close loses nothing<br>✅ Resumable manifest `maktab_am_manifest_v1` (localStorage) + per-chunk validation by stored length<br>✅ Silent restore: longest cached prefix reads in parallel, one index build, **zero network** when fully cached; partial cache restores instantly and fetches only the missing parts<br>✅ `assembleLinesAsync` splits parts across timer ticks (no main-thread stalls); index chunks 15k for smooth frames | ⚡ Fast first open, resilient to offline/browser-close mid-load<br>🔁 Retry always resumes from saved parts, never from scratch<br>📊 `updateDbInfoBox` shows partial-data info | 🔐 Cache version `maktab_db=5` / `MAKTAB_DATA_VERSION=5` with `?v=` HTTP cache busters; legacy combined `QuranData` wiped on upgrade; `sw.js` no longer caches `.AM.part*` responses (double-storage fix) |
| **🛠️ Data Tooling (Dec 2026)**<br>✅ `scripts/make-quadlingual-parts.js` re-copies the 15 category corpora and byte-splits dataRef (10), All (7), data (3) on line boundaries from the sister corpus repo<br>✅ `scripts/quad-parts-report.json` records exact part sizes for `DATA_SOURCES`<br>✅ `scripts/stage-assets.js` validates `dataRef.AM.part1..10` and stages every `.AM`/`.part*` automatically | 🔁 One-command corpus refresh after updating `urdu-english-fiqh-corpus`<br>📏 ≤40 MiB parts stay under the GitHub 100 MB file limit | ⚠️ After regenerating, bump `MAKTAB_DATA_VERSION` so clients wipe and re-download || **🧾 Maktaba Jibreel Q&A & Unicode Books**<br>✅ Remote Q&A index (`kind: "qa"`) + Unicode book texts<br>✅ jsDelivr / GitHub raw / LFS / local sibling base resolution<br>✅ Git-LFS pointer detection<br>✅ Cached in `MaktabatullahMjb` IndexedDB store<br>✅ Merged into corpus with `kind` field<br>✅ Q&A reader modal with page navigation<br>✅ Toggle via `maktab_qa_enabled` | 🌐 Extends corpus beyond the 620 AM volumes<br>📦 Offline after first fetch<br>🔍 Searchable alongside AM records<br>📖 Read full Q&A entries | 🔐 Remote fetch only; cached locally<br>👁️ Toggle in settings/info box<br>⚠️ Requires internet for first fetch |
| **📚 Unicode Category Packs & Complete Catalog**<br>✅ 3,439 Unicode books in 15 category packs<br>✅ Full 5,181-book library manifest (lazy load)<br>✅ Default light packs (aqeedah, duas, contemporary) auto-load<br>✅ Remaining packs opt-in via Settings pack manager<br>✅ Import `.js` pack chunks or custom base URL<br>✅ On-demand chunk fetch when opening a book<br>✅ 8 MB bounded chunks, assembled multi-part books<br>✅ Books directory pack filter + pack badges | 🗂️ All major categories (Quran, Hadith, Fatawa, Seerah, Arabic, Periodicals, etc.)<br>📦 Category data stays out of first load<br>📖 Read full Unicode books offline after pack load<br>🏛️ Library-only scanned books listed from manifest | 🔐 `unicode_data/catalog.js` + `library.js`<br>💾 Cached as `chunk:<pack>:<n>` in IndexedDB<br>⚙️ Build with `scripts/build_unicode_packs.py`<br>🌐 Optional packs can be served from `unicode_data/packs/`, imported manually, or loaded from a custom base URL<br>🧹 Service worker skips `/unicode_data/` |
| **🖼️ Google Drive Rendered Page Images**<br>✅ `drive_pages_map.js` per-book page image IDs<br>✅ Viewer shows page JPEG instead of PDF<br>✅ Fallback to PDF when image missing | 📄 Read pages without hosting PDFs<br>⚡ Fast image loading<br>🔁 Seamless fallback | 🔐 Public Drive links<br>👁️ Toggle via `maktab_drive_images` |
| **🎤 Voice Search**<br>✅ Microphone button<br>✅ Speech recognition fills search box | 🗣️ Hands-free Urdu/English input<br>📱 Mobile-friendly | ⚠️ Browser support dependent |
| **⌨️ Urdu Virtual Keyboard**<br>✅ On-screen Urdu layout | 🔤 Type Urdu without Urdu keyboard | 🔐 Local only |
| **📖 Last-Read Resume**<br>✅ Saves last opened ruling (`maktab_last_read_v1`) | ⚡ Quick reopen of recent reading | 💾 Per browser |
| **📲 PWA Shortcuts**<br>✅ `?tab=books|bookmarks|tools` deep links | 🚀 Open directly on a tab | 🔐 Manifest shortcuts |
| **📱 Mobile Gestures & Back Button**<br>✅ Swipe/back handling for sheets & dialogs | 👆 Native-like phone UX | 📱 Mobile only |
| **🌐 Network Status Pill**<br>✅ Online/offline indicator | 📶 Connection awareness | 🔐 Client-side |
| **⬇️ PWA Install Prompt**<br>✅ In-app install button | 🏠 One-tap install | ⚠️ Secure context required |
| **🧠 Relevance Ranking & Result Cache**<br>✅ Ranked results<br>✅ `state.searchCache` for repeated queries<br>✅ Typo suggestions | ⚡ Faster repeat searches<br>💡 "Did you mean" fixes | 💾 In-memory |
| **🧮 Additional Fiqh Calculators**<br>✅ Ushr, Fitrana/Fidya, Shar'i weights converter, Hijri↔Gregorian, Hawl, Inheritance/Mirath | 📏 Broader fiqh toolkit<br>🧮 Client-side math | 🔐 No data stored |
| **🖥️ Fullscreen Tools & App Fullscreen**<br>✅ Fullscreen tools modal<br>✅ App fullscreen toggle | 🖥️ Immersive reading | 🌐 Fullscreen API |
| **🔍 PDF Viewer Zoom**<br>✅ Zoom in/out controls | 🔎 Closer reading | 🔐 Client-side |
| **↔️ Auto RTL/LTR Input**<br>✅ `syncInputDirection` | 🌐 Script-aware input | 🔐 Client-side |

---

## 🏆 System Highlights

| 🌟 Category | 🎯 Key Achievements |
|---|---|
| **🔍 Search Intelligence** | A custom Urdu operator language with 12 one-tap symbols plus extended forms, boolean clauses, synonym expansion, English translation, diacritic normalization, strict/any-order modes, literal mode and live search — all compiled and evaluated in the browser. |
| **📚 Corpus Scale** | 221,899 indexed topics across 620 volumes, grouped into a searchable book model with per-book tables of contents and page-level navigation. |
| **📖 Reading Workflow** | Results → book page → in-app PDF viewer → TOC → next topic, with local copyrighted PDFs attachable without any upload. |
| **🗂️ Research Management** | Bookmarks with personal notes, searchable saved items, JSON export, and a complete versioned backup of bookmarks, notes, history and settings. |
| **📱 Accessibility & Language** | Urdu-first RTL interface, three themes, adjustable 15–28 px result text, three font families, mobile tab navigation, keyboard shortcuts, and plain-Urdu help. |
| **🌐 Offline Reliability** | Service-worker app shell plus a 41.6 MB corpus cached in localForage; after the first load, searching continues without internet. |
| **🔒 Privacy by Design** | No backend, no accounts, no analytics, no tracking. All queries, bookmarks, notes and settings stay on the user's device. |
| **🧩 Maintainability** | Entire application in one HTML file plus focused helpers, no build pipeline, no package install, dataset swappable at runtime. |

---

## 🔄 End-to-End Workflows

| Workflow | Steps | Modules Involved |
|---|---|---|
| **First launch** | Open app → progress overlay (MB/%) → corpus cached → index built → home stats appear | PWA shell, data pipeline, indexer, dashboard |
| **Everyday research** | Type query → choose toggles → search → scan highlights → open PDF page | Search engine, toggles, results, PDF viewer |
| **Precision search** | Enable/disable order → add operators (`۔`, `٪`, `٭`, `؛`) → search → refine | Operator engine, results, secondary filter |
| **Book deep dive** | Open books directory → find book → view TOC → "search only this book" → search → clear scope | Directory, TOC, book-scope filter, search |
| **Save & cite** | Bookmark result → open bookmarks → add note → copy citation → export JSON | Bookmarks, notes, clipboard, export |
| **Print/Share** | Search → filter/sort → export TXT/CSV/HTML or print | Filter, sort, export, print stylesheet |
| **Device migration** | Settings → backup download → new device → restore → verify | Backup/restore, settings |
| **Offline use** | Load once → install PWA → disconnect → search → attach local PDFs | SW, localForage, local PDF attachment |
| **Dataset swap** | Settings → load `.AM` file → reindex → search | Data pipeline, indexer, settings |
| **Troubleshooting** | Check banner → clear cache/reload → reload data → restore backup | Error handling, settings, backup |

---

## 🗂️ Technical Inventory

| File | Role |
|---|---|
| `index.html` | Full application: markup, CSS themes, search compiler, indexer, viewer, bookmarks, glossary/Zakat tools, settings, PWA registration |
| `data.AM` | UTF-8 topic index — 221,900 records, 620 PDFs, 41.6 MB |
| `eng_ur_db.js` | Global `a` string with ~9,900 English–Urdu pairs |
| `fatawa_eng.js` | `window.FATAWA_ENG_MAP` Islamic phrase dictionary |
| `fatawa.js` | 341 `inp.rp(...)` definitions (334 unique groups / 793 linked terms) |
| `drive_pages_map.js` | Optional Google Drive rendered page-image IDs per book |
| `metadata/*.json` | Per-book rendered-page pipeline metadata (not read at runtime) |
| `localforage.js` | Large client-side storage wrapper (`QuranData`) |
| `jquery.min.js` | Loaded with the shell (legacy support) |
| `help.html` | Standalone Urdu operator/shortcut guide with `?q=` demos & synced font preference |
| `vid.html` | Video player (title, YouTube button & inline embed, local video file picker, speed, theme/font sync, shortcuts) |
| `sw.js` | Service worker `maktabatullah-v14` (precache + `ignoreSearch` offline match + runtime strategies) |
| `manifest.webmanifest` | PWA metadata (RTL Urdu, standalone, colors, `224×222` icon) |
| `icon.png` | Application icon (`224×222`) |
| `PDF/some.txt` | Placeholder — PDFs are not distributed |

**Persistent keys:** `maktab_theme`, `maktab_font_size`, `maktab_font_family`, `maktab_toggles_v1`, `maktab_page_size`, `maktab_pdf_base`, `maktab_video_base`, `maktab_drive_images`, `maktab_qa_enabled`, `maktab_bookmarks_v2`, `maktab_custom_bm_cats`, `maktab_recent_v1`, `maktab_history_v2`, `maktab_last_read_v1`, `maktab_z_gold_rate`, `maktab_z_silver_rate`, `maktab_z_unit`, `maktab_z_method`, `maktab_z_nisab_std`, `searchT` (legacy), `db`; localForage: `QuranData`, `MaktabatullahMjb` (`mjb_cache`).

**Browser APIs used:** XMLHttpRequest, FileReader, Blob + object URLs, LocalStorage, IndexedDB (via localForage), Cache API, Service Worker, Clipboard API, Fullscreen API, `webkitdirectory`, URLSearchParams.

---

## ⚠️ Scope, Assumptions & Limitations

| Item | Detail |
|---|---|
| **Search scope** | Topic/heading index only — not full-text search inside PDF pages. |
| **PDF availability** | Not bundled for copyright reasons; users must place PDFs at the configured path or attach a local folder. |
| **First load** | Requires ~42 MB transfer and storage; subsequent loads use the local cache. |
| **Backup scope** | Bookmarks, notes, history and settings only; excludes `data.AM`, PDFs and the active local-folder mapping. |
| **Device scope** | Per browser/profile; no cloud sync, accounts or multi-user permissions. |
| **Offline scope** | App shell and corpus work offline; YouTube links and remote PDFs require internet. |
| **Browser support** | Best in current Chrome, Edge, Firefox and Safari; older engines may lack lookbehind regex, directory picking, fullscreen or service workers. |
| **Mobile PDFs** | Rendering depends on the mobile browser's built-in PDF support. |
| **Data ownership** | Users control all local data; clearing site data removes it unless exported. |
| **Legal** | MIT-licensed application code; the book collection and PDFs remain subject to their owners' rights. |

---

## ✅ Quality Checklist (implemented)

- [x] Complete offline shell with versioned cache
- [x] Full-corpus search with timing feedback
- [x] 16 one-tap operator chips plus extended forms (`-exclude`, `"phrase"`, `()` grouping, `x:y`, `1۔3`), with in-app reference and live examples
- [x] Live search suggestions dropdown, Results-by-Book breakdown, and `?q=` Share Search Link button
- [x] Synonyms, English translation and diacritic-preserving normalization & highlighting
- [x] Multi-clause AND/OR/NOT logic and whole-word anchors
- [x] Book directory with categories & sorting, per-book TOC and book-scoped search
- [x] In-app PDF viewer with page `-`/`+`/jump, bookmark button, same-page topics panel, 404 fallback, fullscreen, new tab and TOC actions
- [x] Local PDF attachment without upload and clean object-URL revocation
- [x] Categorized bookmarks with searchable auto-saving personal notes, citation copy, JSON/TXT/HTML exports, and Recently Viewed history
- [x] Fiqh Glossary, Synonym Explorer & interactive Zakat / Shar'i Measures calculator (`Alt+T`)
- [x] JSON backup/restore (`version: 3`) with validation and reset-preferences control
- [x] Three themes, adjustable font size, configurable batch size (25–200), and four font families including Calibri
- [x] Responsive mobile tab bar and bottom-sheet dialogs
- [x] Print-optimized output and four export formats
- [x] Error banners, toasts, confirmations and empty states
- [x] HTML escaping and literal-mode regex escaping
- [x] Deep-linkable queries via `?q=`
- [x] Custom dataset loading and cache recovery controls
- [x] Plain-Urdu client guide and full technical documentation

---

<div align="center">

### 👨‍💻 Created By

**Yasin Ullah** — Bannu Software Solutions
📱 WhatsApp: **0336-1593533**

*Building innovative educational technology solutions for Pakistan and beyond*

</div>
