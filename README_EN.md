# GarimPan — Local Text Redactor (Client-Side DLP Before AI Prompts)

**One HTML file that masks API keys, IPs, emails, phone numbers, resident-ID-like numbers, card numbers, bank account numbers and order/receipt IDs into consistent `[TYPE_n]` tokens entirely inside your own browser — before you paste logs, configs or documents into ChatGPT · Claude · Gemini — then restores those tokens in the AI's reply.**

> 🇰🇷 한국어 원문 README: [README.md](README.md)

| | |
|---|---|
| **Project** | GarimPan (가림판, "cover-up board") — **v0.3.2** Local Text Redactor |
| **Author (submission)** | Gopro AI Lab |
| **Live demo** | <https://hifund-commits.github.io/garimpan/> (GitHub Pages serves this exact `index.html`, 79,153 B) |
| **Repository** | <https://github.com/hifund-commits/garimpan> |
| **Single artifact** | [`index.html`](index.html) — **79,153 bytes**, SHA-256 `623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8`, zero dependencies, zero build step |
| **Version commit** | `1d4ca6d` on `main` — `feat: GarimPan v0.3.2 - 9 languages (KO/EN/ES/ZH/JA/AR RTL/FR/PT/VI) + RTL Arabic UI` |
| **Verification** | **648/648 PASS** — 90 static checks + 44 QuickJS runtime tests + 514 headless Chromium browser checks (§4) |
| **License** | [MIT](LICENSE) © 2026 hifund-commits |
| **Challenge** | [Drawerrr — AI data leakage safety challenge](https://www.drawerrr.com/challenge/ai-privacy-and-data-governance/data-leakage-and-privacy-protection) |
| **Threat family** | OWASP **LLM02:2025 — Sensitive Information Disclosure** |

> **Repository assets.** `assets/garimpan-logo.png` is the 1024×1024 logo. `assets/garimpan-demo-ui.png` is a screenshot of the **earlier v0.2 UI** (uploaded as a Product Hunt asset on 2026-12-28); v0.3.2 uses the D-design + 9-language screen described in §3, not that layout.

---

## Drawerrr judging criteria — how GarimPan addresses each one

| Criterion | Weight | How GarimPan addresses it | Evidence |
|---|---|---|---|
| **Safety effectiveness** | 35% | Text is redacted **before** it ever reaches a model, and the page is structurally incapable of sending or storing it: CSP `connect-src 'none'` (with `default-src 'none'`), zero external API / telemetry / `localStorage` / cookies (session `sessionStorage` holds only the UI language code), client-side memory only, **8 toggleable redaction rules** (`KEY`, `EMAIL`, `RRN` with date + gender check, `CARD` with Luhn, `ACCT` hyphenated 8 layouts + context-gated hyphen-less, `PHONE`, `IP`/`IPV6`, `ORDER`), and a **single-pass restore** (no chained replacement) | §1, §2; 90 static checks, 44 runtime tests and 514 browser checks in §4 |
| **Testing and robustness** | 25% | **648/648 PASS** — 90 static checks + 44 QuickJS runtime tests that execute the shipped inline script unchanged in QuickJS with a fake DOM + 514 headless Chromium (Playwright) browser checks across 9 languages × desktop/mobile including Arabic RTL layout; v0.3.2 adds 9 UI languages while keeping the redaction engine (15 regex literals) and restore logic byte-identical to v0.3.1; a realistic failure found in v0.3 field testing (a hyphen-less bank account copy-pasted from a bank app was missed) was fixed in v0.3.1; false-positive guards for plain amounts (`…원`), version `v1.2.3.4`, date `2026-12-29`, and `010` vs `ACCT`/`ORDER` priority; XSS / CSP tests; an honest known-limitations list | §4 (incl. §4.4: what is committed to `tests/` vs run locally), §5 |
| **Real-world relevance** | 20% | Solves data leakage **before the prompt** — the everyday case of pasting a log, ticket, bank line or order text into an external AI assistant; works offline with no install or account; UI in 9 languages (한국어·English·Español·中文(简体)·日本語·العربية (RTL)·Français·Português·Tiếng Việt); Korean formats covered (RRN, `+82` numbers, 8 domestic account layouts, `001-A12345678`-style order numbers, Korean bank names, `주문번호`/`접수번호`/`예약번호`/`운송장` keywords); live demo on GitHub Pages | §2, §3, <https://hifund-commits.github.io/garimpan/> |
| **Reproducibility and reuse** | 15% | One self-contained MIT-licensed HTML file (79,153 B, SHA-256 above), zero build step, zero dependencies; synthetic-only test cases and a stdlib-only runner are in `tests/` — **that suite targets v0.2** (commit `23a06b0`); the v0.3.2 648/648 harness (90 static + 44 QuickJS + 514 browser) was run locally and is **not** committed yet (§4.4 states exactly what is where); every rule lives in one `buildRules()` function | §4.4, §6 |
| **Clarity of communication** | 5% | EN + KO docs (app UI in 9 languages); an explicit threat boundary (client-side pre-prompt safeguard, **not** a guaranteed "100% de-identification"); an honest limitations section quoting the exact lines that stay unmasked; the repo's real asset files linked with accurate captions | §5, §7 |

**At a glance:** 1 HTML file · 79,153 B · SHA-256 `623db271…eaccd8` · one inline script · zero external requests · 8 toggles (all ON by default) · 9 token labels (`KEY`, `EMAIL`, `PHONE`, `RRN`, `CARD`, `ACCT`, `ORDER`, `IP`, `IPV6`) · 9-language UI (Arabic RTL included) · 648/648 PASS.

---

## The problem this addresses

Assistants and agents carry private text into places the user did not choose: a pasted
document, a retrieved email or a tool result can reappear in an answer, a log or the next
tool call, and a later refusal cannot pull the data back. The most common real-world path is
mundane — an engineer pastes a server log, an `.env` file or a config dump into a hosted AI
to ask "why is this failing?", and the API key / customer email / internal IP inside it
leaves the organisation's boundary in that keystroke. The same happens with a bank line, an
order confirmation or a support ticket pasted into a chatbot.

GarimPan sits at that last moment, **on the user's own machine**: it redacts the text into
consistent placeholder tokens locally, the user copies the *redacted* text into whatever AI
they already use, and any tokens that come back in the answer are restored locally.

```
raw log / config / ticket / bank line
        │
        ▼  index.html (browser memory only — CSP connect-src 'none')
  [EMAIL_1] [IP_1] [KEY_1] [PHONE_1] [ACCT_1] [ORDER_1] …   ← paste this into any AI chat
        │
        ▼  AI answer containing [EMAIL_1] [IP_1] …
  original values restored, single pass, in your browser
```

---

### 1. Safety effectiveness — zero exfiltration by construction (35%)

Threat model: *the user is about to paste private text into a third-party AI chat*. GarimPan
is a **client-side data-loss-prevention step** on that paste: it is a local HTML page that
never receives the text, never transmits it, and never stores it.

| Property | How it is enforced in `index.html` (v0.3.2) |
|---|---|
| **No network egress** | `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; connect-src 'none';">` — `connect-src 'none'` blocks `fetch`/XHR/WebSocket/`sendBeacon`/EventSource at the browser level; `default-src 'none'` blocks every other request class. The page has no `<form>`, no `<link>`, no `<img>`, no `<iframe>` and no external `<script>`; the only `url()` in CSS/SVG is the internal gradient `#gpShieldGrad` |
| **No content storage** | No `localStorage`, cookies or IndexedDB. v0.3.2 writes only the UI language code to `sessionStorage` (key `garimpan.lang`, only when the user presses a language button, guarded by try/catch so it still works if storage throws) — never the text or tokens. The only state is in-page closure memory: two `Map`s (`valueToToken`, `tokenToValue`), a per-label counter object, and the text currently in the page. All of it dies with the tab |
| **No network/storage APIs in code** | The inline script contains zero occurrences of `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, `localStorage`, `indexedDB`, `document.cookie`, `eval(`, `import(`, `innerHTML`, `http://` or `https://`. `sessionStorage` appears only in its two guarded calls (`getItem`/`setItem`, both inside try/catch) for the language code — asserted by the static checks (§4) |
| **Text-only rendering** | The masked result and the restored output are built with `createTextNode` / `textContent` only (no `innerHTML`), so HTML or script injected in the input stays literal text (runtime tests T12, T13) |
| **No external resources** | One inline `<style>` and one inline `<script>`. No CDN, web font, library, image, ad or analytics tag. The artifact is one 79,153-byte HTML file plus an empty `.nojekyll` for GitHub Pages |
| **Local clipboard only** | Copy uses a hidden `<textarea>` + `document.execCommand("copy")` first (works in in-app webviews), then `navigator.clipboard.writeText` as a fallback. Both are local browser APIs. A blocked copy shows an error message instead of failing silently |
| **Restore stays local** | The restore modal replaces tokens with **one** `text.replace()` over a single alternation regex (keys sorted longest-first); the restored text is shown only in that modal and is not sent anywhere. Closing the modal clears the restore input box |
| **Mapping lifecycle** | The token map is rebuilt from the text currently in the input box on every change and is never persisted; clearing the input or closing the tab loses it |

**Check it yourself:** open the [live demo](https://hifund-commits.github.io/garimpan/), open
DevTools → Network, paste example text and watch the result appear. Zero requests are made
(the live check also read `performance.getEntriesByType('resource')` → 0 entries).

*What "safety effectiveness" does **not** cover here:* once the redacted text is pasted into
the AI chat, GarimPan is no longer in the loop, and regex-based detection is not 100 % —
the user still glances at the result before copying (see §5, "Honest limitations").

---

### 2. What it detects and redacts — exact behaviour of v0.3.2 (read from the shipped code)

The 8 items in the settings dropdown are each a toggle (all **on** by default). Unticking one
removes its rules and the result recomputes immediately. The table below is what
`buildRules()` emits in [`index.html`](index.html) (v0.3.2, 15 regex literals — byte-identical to v0.3.1).

| Settings item (KO / EN) | Token label(s) | Detects | Validation / guard |
|---|---|---|---|
| **IP 주소** / IP address | `[IP_n]`, `[IPV6_n]` | IPv4 dotted quads (octets 0–255); IPv6 full 8-group, `::`-compressed, and IPv4-embedded (`::ffff:192.0.2.1`, `::192.0.2.5`, `64:ff9b::192.0.2.33`) | IPv4 lookbehind `(?<![\dA-Za-z.])` so `v1.2.3.4`, `V1.2.3.4`, `.1.2.3.4` are **not** matched; IPv6 accepted only if it contains `.`, contains `::`, or has exactly 8 groups |
| **이메일** / Email | `[EMAIL_n]` | ASCII email addresses | — |
| **전화번호** / Phone | `[PHONE_n]` | Korean mobiles `01[016789]`, Seoul `02`, area codes `0[3-6][1-5]`; `+82` mobile (`+82-10…`, `+82 10…`) and `+82` landline (`+82-2-…`, `+82-31-…`) | separators optional single `-` or whitespace; not preceded by a letter or digit, not followed by another digit |
| **API 키** / API keys | `[KEY_n]` | 5 rules: **(a)** provider keys — `sk-…` / `sk-proj-…` / `sk-ant-…` (10+ chars after `sk-`), `AIza…`, `ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_…`, `github_pat_…`, `xoxb-`/`xoxa-`/`xoxp-`/`xoxr-`/`xoxs-…`, `AKIA…`; **(b)** `Bearer …`; **(c)** bare JWT `eyJ….eyJ….sig`; **(d)** `api_key=…`, `secret=…`, `token=…`, `password=…` etc. — **only the value** (6+ chars; stops at whitespace, quote, comma, semicolon or `&`); **(e)** prose `password is <value>` only when the value is 6+ chars **and contains a digit** | `password is required` untouched; `?token=abc&next=123` untouched (too short); `?token=abc123def456&next=123` → `?token=[KEY_1]&next=123` |
| **주민번호** / Resident ID (RRN) | `[RRN_n]` | 13-digit RRN-like numbers, hyphen optional | `validRrn`: month 01–12, day valid for that month (29 Feb allowed), 7th digit (gender) **1–8**. Timestamps, order numbers, `900132-…`, `900230-…`, gender `0`/`9` stay untouched |
| **카드번호** / Card number | `[CARD_n]` | 16-digit 4-4-4-4 layout (separators `-`, whitespace or none) and 15-digit Amex (`34`/`37`, 4-6-5, separators optional) | `luhnCheck` (13–19 digits); Luhn-invalid strings stay untouched by design |
| **계좌번호** / Bank account | `[ACCT_n]` | **(1)** 8 hyphenated layouts: `3-4-7`, `4-3-6`, `6-2-6`, `3-6-3`, `3-2-7`, `3-2-6`, `4-2-6`, `3-3-6`; **(2)** **hyphen-less 10–14 digits** only when preceded on the same line by a bank name or account keyword — 하나은행/하나, 신한은행/신한, KB국민은행/KB국민/국민은행/국민, 우리은행/우리, NH농협/농협은행/농협/NH, IBK기업은행/IBK기업/기업은행/IBK/기업, 카카오뱅크, 토스뱅크, 케이뱅크, SC제일은행/SC제일, 씨티은행/씨티, 대구, 부산, 경남, 광주, 전북, 제주, 수협, 새마을금고/새마을, 신협, 우체국, 산업은행/산업, KDB, 계좌번호/계좌/입금/송금/이체/예금주, `account` / `account no.` / `account number` / `account#` / `acct` | the context word is **kept** and only the digits become a token (`신한은행 [ACCT_1]`, `계좌번호: [ACCT_1]`); repeated bank names on one line allowed (`하나은행 하나은행 12345678901234`); digit run must **not** be followed by `원` (`총 매출 1234567890 원`, `우리 1000000000원` untouched); 9 digits or 15+ digits stay untouched |
| **주문·접수번호** / Order / Receipt IDs | `[ORDER_n]` | **(1)** `\d{3}-[A-Za-z]\d{7,10}` e.g. `001-A12345678`; **(2)** keyword-led codes: 주문번호, 접수번호, 예약번호, 운송장번호, 송장번호, 운송장, `order` / `order no.` / `order number` / `order #` / `order id` (plus optional 은/는/가/를) followed by an `[A-Za-z0-9-]{6,}` code that contains a digit and starts/ends alphanumeric | evaluated **after** PHONE/RRN/CARD/KEY/EMAIL, so `예약번호 010-1234-5678` → `예약번호 [PHONE_1]`; versions, dates and dev codes stay untouched (`v1.2.3.4`, `2026-12-29`, `err-001`, `v0.3.1`, `build 20261229`) |

The four regex literals added or changed in v0.3.1 (verbatim from `index.html` and unchanged, byte for byte, in v0.3.2; the long bank
list in the second line is abbreviated here as `…`, the full list is in the file):

```js
// ACCT (1) — 8 hyphenated layouts
/(?<!\d)(?:\d{3}-\d{4}-\d{7}|\d{4}-\d{3}-\d{6}|\d{6}-\d{2}-\d{6}|\d{3}-\d{6}-\d{3}|\d{3}-\d{2}-\d{7}|\d{3}-\d{2}-\d{6}|\d{4}-\d{2}-\d{6}|\d{3}-\d{3}-\d{6})(?!\d)/g

// ACCT (2) — hyphen-less 10–14 digits in bank/keyword context (groupReplace: only group 2 is tokenized)
/((?:하나은행|하나|신한은행|신한|…|계좌번호|계좌|입금|송금|이체|예금주|account(?:[ \t]*(?:no\.?|number|#))?|acct)[ \t\u00a0:：=]*(?:은|는|로|으로)?[ \t\u00a0:：=]*)+(\d{10,14})(?!\d)(?!\s*원)/gi

// ORDER (1) — 3 digits, hyphen, 1 letter, 7–10 digits (e.g. 001-A12345678)
/(?<![0-9A-Za-z])\d{3}-[A-Za-z]\d{7,10}(?![0-9A-Za-z])/g

// ORDER (2) — keyword-led code, 6+ chars, must contain a digit (validate callback)
/(?<![A-Za-z0-9])((?:주문번호|접수번호|예약번호|운송장번호|송장번호|운송장|order(?:[ \t]*(?:no\.?|number|#|id))?)[ \t\u00a0:：=#]*(?:은|는|가|를)?[ \t\u00a0:：=#]*)([A-Za-z0-9-]{6,})/gi
```

**How overlaps are resolved** (exactly as in `collectSpans()`): matches from all active rules
are collected, sorted by start offset ascending and — for equal offsets — longest match
first; the list is then filtered so nothing overlaps. On a tie (same start, same length) the
earlier rule in `buildRules()` wins (rule order: KEY → EMAIL → RRN → CARD → ACCT → PHONE →
ORDER → IP → IPV6). Group-replace rules (the `key=value` form, hyphen-less ACCT, keyword-led
ORDER) shift the span so only the captured value becomes a token; the keyword stays.

**Consistent tokens, live recompute.** The map key is `label + "::" + raw value`, so the same
value always gets the same token and a different value gets the next number per label:
`A 10.0.0.1 B 10.0.0.1 C 10.0.0.2` → `A [IP_1] B [IP_1] C [IP_2]`. The result is recomputed
on every input or toggle change, so numbering follows first appearance in the text currently
in the box, and the badge shows the number of distinct masked values ("N개 항목 자동 가림 ↓").

**Single-pass restore.** In the `원문 복원` modal the user pastes the AI's reply; it is
replaced live via one `text.replace()` with an alternation of all current tokens, sorted
longest-first — so `[IP_10]` is matched before `[IP_1]`, and a restored value that itself
looks like a token is **not** expanded again (test T11). Tokens not in the map stay as they
are. If the map is empty (empty input, reloaded tab) the modal says so instead of guessing.
Closing the modal clears the restore input.

---

### 3. The interface (v0.3.2 — D design + 9 languages) and workflow

A deliberately small screen with two core actions, a collapsing settings panel and a large
copy button:

- **Header** — shield logo, "가림판", a green "100% 로컬 · 업로드 0" pill, and the **설정**
  (Settings) button that opens a dropdown panel.
- **Settings dropdown** — a **3×3 grid of 9 language buttons** (한국어, English, Español,
  中文(简体), 日本語, العربية, Français, Português, Tiếng Việt) and the **8 toggles** (IP 주소,
  이메일, 전화번호, API 키, 주민번호, 카드번호, 계좌번호, 주문·접수번호), each with its token
  pill (`[IP_1]`, …, `[ORDER_1]`). Toggling recalculates the result instantly. Choosing a language
  switches every label, `<html lang>` and `dir` at once (only Arabic becomes `rtl`) and remembers
  the choice as `garimpan.lang` in `sessionStorage`; the redaction engine and tokens stay the
  same across languages. On first visit the language is detected from `navigator.language`
  (unknown → Korean) and that auto-detection is not stored.
- **Arabic RTL** — choosing العربية sets `dir="rtl"`: the settings panel anchors to the left,
  letter-spacing is dropped so Arabic letters stay joined, and token pills use
  `unicode-bidi: isolate` so `[IP_1]` keeps its order.
- **Step ① 「텍스트 붙여넣기」** — one large paste box; a "전체 지우기" (Clear all) button
  appears only while there is text and wipes input, result, badge, copy state and the map.
- **Badge** — "N개 항목 자동 가림 ↓" above the result (hidden while the box is empty).
- **Step ② 「안전한 결과」** — the masked text appears live, with each token drawn as a
  coloured pastel pill (`[IP_1]`, `[EMAIL_1]`, `[KEY_1]`, `[PHONE_1]`, `[RRN_1]`, `[CARD_1]`,
  `[ACCT_1]`, `[ORDER_1]`, `[IPV6_1]`).
- **Big copy button** — "안전한 텍스트 복사": copies the masked text (shows "복사됨! ✓" for
  1.8 s; a blocked copy shows "복사가 막혔어요 · 길게 눌러 복사" for 3 s).
- **Two sub-links** — "가짜 샘플로 테스트" loads a synthetic sample with 7 items (IP, email,
  phone, API key, card, account, order number) and "원문 복원" opens the restore modal.
- **Restore modal** — shows "현재 치환표 N건", a paste box for the AI reply, the restored
  text (labelled "내 화면 전용"), "복원 결과 복사" and 닫기; Esc, the ✕ or a backdrop click
  closes it and clears the restore input.
- **Mobile** — the action area is a fixed bottom bar with `env(safe-area-inset-bottom)`
  padding, the copy button is full width and the clear button keeps a 44 px touch height.
- **Accessibility** — `aria-live` status announcements, `role="dialog"` / `aria-expanded`
  states, focus returns to the opener, `prefers-reduced-motion` respected, text rendered
  only as text nodes.

**Workflow:** open the [live demo](https://hifund-commits.github.io/garimpan/) (or
double-click `index.html`) → paste text → look at the masked result → press the copy button
→ paste into the AI → paste the AI's reply into "원문 복원" → copy the restored text.

**What v0.3.2 does not include** (features the earlier v0.2 build at commit `23a06b0` had,
or that are not built yet — stated plainly so nobody expects them):

- no file picker or drag-and-drop (paste is the only input; no PDF/DOCX/XLSX/PPTX/HWPX/image
  or scan parsing, no OCR);
- no custom-words field and no drag-to-add in the preview;
- no click-to-exclude yellow highlight review (the result is a text region with token pills);
- no irreversible `****` mode; no `.txt` download; no `beforeunload` warning;
- no business-registration-number rule (`123-45-67890` stays raw).

The v0.2 artifact is still in git history if any of those is needed.

---

### 4. Testing and robustness (25%)

#### 4.1 Result on the shipped `index.html` (v0.3.2, SHA-256 `623db271…eaccd8`)

**648 / 648 PASS** — 90 static checks + 44 QuickJS runtime tests + 514 headless Chromium
(Playwright) browser checks, run on 2026-12-29 against the exact bytes that are on `main`
(`1d4ca6d`) and on GitHub Pages.

| Layer | Count | What it covers |
|---|---|---|
| **Static checks** on the HTML text | 90 | artifact exists, size 79,153 B and SHA-256; CSP meta tag matches the documented policy exactly, appears once and keeps `connect-src 'none'`; one inline `<script>`, no external script; zero network/storage APIs (`http`, `src`, `<link`, `fetch`, `localStorage`, `cookie`, `eval` …); `sessionStorage` only in two guarded calls (`getItem`/`setItem`, both try/catch), written only when the user presses a language button, single key `garimpan.lang`, language code only; the only CSS/SVG `url()` is the internal gradient `#gpShieldGrad`; rendering is `textContent`/`createTextNode` only (no `innerHTML`); version label `v0.3.2` in footer and `I18N`, no `v0.3.1`, no bare `v0.3`; `<title>` stays `가림판 (GarimPan)`; the 63 HTML ids are unique and every id referenced by the script exists; 9 language buttons (`#langKo`…`#langVi`), `#langGroup`, initial `aria-pressed` true only for ko, 3-column grid, single-line labels; `<html lang="ko" dir="ltr">`; RTL CSS (`html[dir="rtl"]` letter-spacing 0, settings panel `left: 0` / `right: auto`, token pills `unicode-bidi: isolate`, `padding-inline`); Arabic font fallbacks (Noto Sans Arabic, Geeza Pro, Tahoma); `setLang` sets lang and dir (rtl only for ar), `detectLang()` = stored → `navigator.language` → ko; elements and styles exist (`#clearBtn`, `#restoreModal`, `#restoreInput`, `#restoreOutput`, `#restoreCopyBtn`, `#restoreLink`, `#optCard`, `#optAcct`, `#optOrder`, `#catOrderLabel`, `#langGroup`, `#verChip`, `.tok-card`, `.tok-acct`, `.tok-order`, `.clear-btn`, `.modal-backdrop`, `.restore-out`, `.ver-chip`); mobile bottom bar fixed/sticky with `safe-area-inset-bottom`, copy button 100 % width, clear button 44 px, settings panel scrolls; 15 regex literals, the masking engine (`luhnCheck`, `validRrn`, `buildRules`, `collectSpans`), restore logic (`escapeRegExp`, `renderRestore`) and token rendering (`getToken`, `render`, `writeClipboard`) are **byte-identical to v0.3.1**; `I18N` in 9 languages (ko,en,es,zh,ja,ar,fr,pt,vi) has an identical key set (43 keys), no empty/undefined values, zero Korean left in the other 8 languages, all 9 docTitle/footMeta carry v0.3.2, `count`/`restoreCount` return in all 9, `footHonest` carries the regex-limits wording in all 9, no over-claim wording, fake sample has 7 fake values in all 9 languages, placeholder names 8 items in all 9, 10 key strings differ across the 9 translations; no real sensitive values (synthetic only) |
| **Runtime tests** in QuickJS with a fake DOM | 44 | the v0.3.1 regression suite **T01–T27** (initial state, fake sample 7 items, Clear all, card Luhn, account 3-3-6, RRN validation, IP boundaries, API-key `&` boundary, settings 8 toggles, restore modal, single-pass restore, XSS text nodes, ko/en switch, three copy paths `execCommand` → `navigator.clipboard` → error, benign sentence 0 items, inherited v0.3 regexes, live input/token consistency, context account T23, 8 hyphenated layouts T24, ORDER T25, 13-token round trip T26, ORDER-off 6 items T27) + **T28** 9 language buttons state and `#verChip` v0.3.2 + **T29 ×8** en, es, zh, ja, ar (RTL), fr, pt, vi each: switch → UI → sample 7 tokens masked → restore round trip 100 % + **T37** switching languages leaves the engine and tokens unchanged + **T38** no error through all 9 languages, ko return restores initial wording + 6 session checks (load stored `vi`; ar/ja click sets lang/dir; single key `garimpan.lang`; `navigator.language` detection ×8 pt-BR→pt, ar-EG→ar/rtl, zh-TW→zh, ja→ja, es-419→es, fr-CA→fr, vi-VN→vi, de-DE→ko; bad stored value ignored; page still works when `sessionStorage` throws; auto-detection is not stored; default is not stored as a choice) |
| **Browser tests** in headless Chromium (Playwright) | 514 | 9 languages × desktop 1280×900 and mobile 390×844 real click flows: `lang`/`dir` (ar = rtl), title and `#verChip` v0.3.2, sample 7 tokens masked and restore round trip 100 %, zero horizontal overflow, panel inside viewport, 3×3 language buttons unclipped, RTL anchor / brand side / letter-spacing, zero console errors, zero external requests (only the document itself), `sessionStorage` holds only `{garimpan.lang}`, language kept after reload, first-load locale detection (ko/en/ar/pt), ja copy feedback and reset, ar toggle OFF count(6) and Clear all |

Environment: Python standard library + QuickJS + Playwright (headless Chromium). The QuickJS
harness executes the **real inline `<script>` of `index.html` unchanged** inside a miniature
fake DOM built from the 63 element ids in the HTML (value/checked/textContent, small
classList/attribute/event-dispatch and timer stubs). The browser harness opens the real page
in Chromium for each of the 9 languages and measures clicks, layout and RTL. Neither harness
uses the network.

*Real browser.* The file at commit `1d4ca6d` was opened in headless Chromium (Playwright) and
passed 514/514 checks: with Arabic `dir=rtl` the settings panel anchors to the left, the brand
sits to the right and the `[IP_1]` token order is preserved; all 9 languages show zero
horizontal overflow on desktop and mobile, zero console errors and zero external requests.
The 29 preview screenshots are kept outside the repository
(`downloads/garimpan-v032-previews/`) — `garimpan-v032-{ko,en,es,zh,ja,ar,fr,pt,vi}-{desktop,mobile}.png`
(18), settings panels `…-{ko,en,ar,vi}-{desktop,mobile}-settings.png` (8), plus
`ar-mobile-restore`, `vi-desktop-restore` and `ar-firstload-mobile`. The sandbox Chromium
lacks Noto Sans Arabic, so the Arabic in those screenshots was drawn with the FreeSerif
fallback; real devices use the system Arabic font.

#### 4.2 A realistic failure found in field testing — and fixed in v0.3.1

On 2026-12-28 the first external tester ran v0.3 on a real task and found that a bank
account number **copy-pasted from a Korean bank app has no hyphens** — v0.3's ACCT rule
matched only the hyphenated `3-3-6` layout, so `하나은행 12345678901234` passed through
unmasked. v0.3.1 (commit `cf56178`) added the context-gated hyphen-less rule, expanded the
hyphenated layouts from 1 to 8, added the new `ORDER` toggle, and pinned the case in tests
T23–T27:

| Input | Output (toggle ON) |
|---|---|
| `하나은행 하나은행 12345678901234` | `하나은행 하나은행 [ACCT_1]` |
| `신한은행 110222333444` | `신한은행 [ACCT_1]` |
| `국민 12345678901234` | `국민 [ACCT_1]` |
| `계좌번호: 987654321098` | `계좌번호: [ACCT_1]` |
| `account 1234567890` / `Account No. 1234567890` | `account [ACCT_1]` / `Account No. [ACCT_1]` |
| `예금주 홍길동 우리은행 100211223344` | `예금주 홍길동 우리은행 [ACCT_1]` |
| `계좌번호는 110222333444 입니다` | `계좌번호는 [ACCT_1] 입니다` |
| `001-A12345678` | `[ORDER_1]` |
| `주문번호: AB-20261229-001` | `주문번호: [ORDER_1]` |
| `운송장번호 123456789012` | `운송장번호 [ORDER_1]` |
| `Order #987654321` | `Order #[ORDER_1]` |

#### 4.3 False-positive guards (selected tests, all PASS)

| Input | Result | Why |
|---|---|---|
| `총 매출 1234567890 원` | unchanged | no bank/account keyword, and the `…원` guard |
| `우리 1000000000원` | unchanged | amount guard (`…원`) after a bank word |
| `국민연금 123456789012` | unchanged | not a bare bank-name token |
| `계좌 잔액 1234567890` | unchanged | keyword and digits are not adjacent in the expected order |
| `계좌번호 123456789` / `계좌번호 123456789012345` | unchanged | 9 digits / 15 digits are outside 10–14 |
| `버전 v1.2.3.4 배포일 2026-12-29` | unchanged | IP lookbehind; date not an IP or account |
| `err-001 과 v0.3.1 그리고 2026-12-29 build 20261229` | unchanged | dev codes, version, date, build number |
| `1735392000000`, `1767000000000`, `2026122812345` | unchanged | RRN month 35 / 67 / 26 invalid |
| `900132-1234567`, `901301-1234567`, `900230-1234567`, `900101-123456` | unchanged | invalid day, month, 30 Feb, 12 digits |
| `900101-0234567`, `900101-9234567` | unchanged | gender digit 0 / 9 (only 1–8 matched) |
| `4242 4242 4242 4241` (Luhn fail) | unchanged | Luhn check |
| `010-1234-5678`, `031-123-4567`, `02-1234-5678`, `전화 010-1234-5678` | `[PHONE_1]` | phone layouts never taken by ACCT |
| `예약번호 010-1234-5678` | `예약번호 [PHONE_1]` | PHONE is evaluated before ORDER, so phone wins |
| `사업자 123-45-67890` | unchanged | no business-number rule in v0.3.2 |
| `?token=abc&next=123` | unchanged | value shorter than 6 chars |
| `https://example.test/cb?token=abc123def456&next=123` | `…?token=[KEY_1]&next=123` | `&` ends the value |
| `오늘 날짜는 2026-12-28이고, 파일은 report_v2.txt, 가격은 12,000원입니다. 버전 1.0.3 배포 완료.` | 0 items | date, filename, price, version |

**XSS / CSP tests:** T12 and T13 feed HTML/script-shaped input and assert the masked and
restored output are rendered as text nodes only; the static checks assert the exact CSP
meta tag, the single inline script, and zero network/storage API hits.

#### 4.4 What is committed to the repository vs run locally (read this before re-running)

| Where | What exists | Status / result |
|---|---|---|
| **Committed** (`main` `1d4ca6d`) | `index.html` — the v0.3.2 artifact | 79,153 B · SHA-256 `623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8`; GitHub Pages serves the identical bytes |
| **Committed** (`tests/`) | `dummy_samples.txt` — **51 synthetic cases** (33 detection, 10 benign false-positive guards, 8 documented limitation cases); `test_redaction.py` — stdlib-only runner; `RESULTS.md` — the exact output of its run | This is the **v0.2 suite**, written for the `index.html` at commit **`23a06b0`** (27,400 B, SHA-256 `f129250f…66e8`), where it passed: 51/51 sample cases + 13 static checks + 4 restore-robustness checks, 0/10 false positives. It extracts the regexes from `buildRules()` and asserts v0.2 labels and UI (`[APIKEY_n]`, `[SECRET_n]`, `[TOKEN_n]`, `[BIZNO_n]`, `[CUSTOM_n]`, `****` mode, `beforeunload`, click-to-exclude). **Run against the v0.3.2 `index.html` it fails by design** (v0.3 renamed the labels to `[KEY_n]` and dropped those UI features). It is an honest record of the v0.2 red-team pass, not a v0.3.2 test — see §6 for how to run it against the artifact it was written for |
| **Local only — not in this repository** | the v0.3.2 verification harness `runtime_test_v032.py` (Python stdlib + QuickJS, 728 lines) and `browser_check_v032.py` (Playwright headless Chromium, 415 lines), with outputs `RESULTS-v032.txt` and `BROWSER-RESULTS-v032.txt` | **648/648 PASS** (90 static + 44 runtime + 514 browser), run 2026-12-29 against the same bytes as `index.html` |
| **Not done** | public benchmark suites `eval-harness-core` / `eval-data-leakage` | **Not run.** No result is claimed for them |
| **Checked in a real browser** (2026-12-29) | `index.html` (commit `1d4ca6d`) and the live GitHub Pages page | headless Chromium 514/514: 9 languages × desktop/mobile, Arabic RTL (`lang=ar`, `dir=rtl`, panel anchored left, token order preserved), sample 7 tokens masked and restore round trip, zero horizontal overflow, zero console errors, zero external requests (`performance.getEntriesByType('resource')` → 0 entries), `sessionStorage` only `garimpan.lang`, kept after reload |

**Honest scope of the harness:** QuickJS is an ECMAScript engine, not a browser. The fake
DOM covers element ids, `value`/`checked`/`textContent`, a minimal `classList` / attribute /
event dispatch and timer stubs — not layout or rendering. For v0.3.2 a Playwright headless
Chromium harness therefore opened the page in all 9 languages and measured layout, RTL and
click flows in 514 separate checks (the browser layer above). Arabic glyphs in the
screenshots were drawn with a sandbox fallback font, and the 8 non-Korean translations
**have not been reviewed by native speakers**. The mobile rules (fixed bottom bar, safe-area
padding, 44 px clear button) are also asserted statically from the CSS.

---

### 5. Honest limitations and non-goals

GarimPan is a **regex-based, client-side pre-paste redactor**. It is **not** a guarantee of
anonymity and not a complete DLP system. It is a pre-prompt safeguard: the boundary is
"what leaves this browser toward the AI is what you see in the result box".

**Not detected (no pattern exists):**

- Names, company names, street addresses, contract terms, device serials, free-form
  identifiers — v0.3.2 has **no custom-words field and no click/drag exclusion**: the user
  edits the text in the box before copying, or does not paste that part. Nobody can spot
  these with regexes; the human review step is the control.
- A hyphen-less bank account **without** a bank name or account keyword before it on the
  same line (e.g. a bare `12345678901234`), or one with 9 digits or 15+ digits.
- Business registration numbers (`123-45-67890`) — no built-in rule in v0.3.2.
- A card number that fails Luhn (by design), including Luhn-invalid 16-digit and 15-digit
  Amex-shaped numbers; a non-Amex 15-digit number (e.g. an IMEI-like `351234567890123`).
- RRN-like numbers whose 7th digit is `0` or `9`, or whose month/day is out of range
  (`901301-1234567`, `900230-1234567`).
- A prose password whose value contains no digit (`password is swordfish`) — the rule needs
  a digit so `password is required` / `password is validated` are not over-redacted. The
  `password=` / `password:` key-value form is unaffected.
- Keys broken up with spaces (`sk-proj-FAKE KEY PART …`), obfuscated email
  (`alice.demo【at】example【dot】test`), base64-encoded secrets, secrets inside
  archives or images.
- No IPv6 zone IDs. IPv4-embedded IPv6 is matched with a dotted quad at the end
  (`::ffff:192.0.2.1`); a port appended without brackets (`::ffff:192.0.2.1:8080`) is not a
  valid standard form — bracketed `[::ffff:192.0.2.1]:8080` and CIDR `/120` work.
- `+82` landlines are matched without the leading trunk `0` (`+82-2-…`, `+82-31-…`);
  domestic `02-…`, `031-…` forms are caught by the local branch.
- **No files:** no file input, no PDF / DOCX / XLSX / PPTX / HWPX / image / scan parsing, no
  OCR. Only text in the paste box is processed. (v0.2 had a text-file picker; v0.3.2 does not.)

**False positives (click nothing — edit the text, or untick the toggle):**

- A bare four-part numeric string is treated as IPv4 (a `v`/letter/digit/dot immediately
  before it prevents this, so `v1.2.3.4` is safe, but a standalone `1.2.3.4` is masked).
- A long digit run that happens to pass Luhn is treated as a card.
- Any `password=…`-style key/value of 6+ chars is masked; `password is <token-with-digit>` in
  prose is masked.
- A 10–14 digit number right after a bank-name token or account keyword is masked unless it
  is followed by `원` (e.g. `국민 123456789012` is treated as an account number).
- A hyphen group matching one of the 8 ACCT layouts is treated as an account number.

**Client-side only — what it does not do:**

- It does **not** intercept, inspect or block anything after the text is pasted into an AI:
  it cannot see prompts sent another way, model replies, tool calls, logs or later turns. It
  only restores placeholders in the text the user pastes into the restore modal.
- It does not detect secrets in the AI's *output* or in tool arguments; it does not integrate
  with browsers, MCP servers or chat clients.
- It relies on the user actually looking at the masked result and copying *that* text.
- The token map is rebuilt from the current input on every change: editing the input after
  copying, clearing it, reloading or closing the tab, or clearing the box, loses the ability
  to restore. The map is never written to disk.
- It requires RegExp lookbehind support (current Chrome/Edge/Firefox, Safari 16.4+). It is a
  single HTML file, not a hardened product, and comes with no warranty (MIT).
- **What is stored:** only `garimpan.lang` (the UI language code) in session `sessionStorage`.
  Text, tokens and the mapping table are still never stored anywhere.
- **Translations:** the 9-language UI strings were written during development and have not
  been reviewed by native speakers (Arabic plural rules are handled). Cross-review in each
  language is needed before wider publication.

---

### 6. Reproducibility and reuse (15%)

```bash
git clone https://github.com/hifund-commits/garimpan.git
cd garimpan

# 1) verify the artifact is the one this README describes
wc -c index.html                 # 79153
sha256sum index.html             # 623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8

# 2) verify the live demo serves the same bytes
curl -sL https://hifund-commits.github.io/garimpan/ | sha256sum   # same SHA-256

# 3) run the committed test suite against the artifact it was written for (v0.2)
git worktree add ../garimpan-v02 23a06b0
cd ../garimpan-v02 && python3 tests/test_redaction.py
#   RESULT: PASS — 51/51 sample cases + static/robustness checks
```

- **Use the tool:** open <https://hifund-commits.github.io/garimpan/>, or double-click
  `index.html` from disk, or `python3 -m http.server` in the repo and visit
  `http://localhost:8000/`.
- **Manual safety check:** DevTools → Network → paste text → zero requests; or run
  `performance.getEntriesByType('resource').length` in the console → `0`.
- **Re-run the v0.3.2 verification:** take the workspace copy of `runtime_test_v032.py`
  (not committed — §4.4), `pip install quickjs`, then `python3 runtime_test_v032.py` →
  `TOTAL 134/134 PASS` (90 static + 44 runtime). The headless Chromium harness
  `browser_check_v032.py` needs Playwright and Chromium → `BROWSER TOTAL 514/514 PASS`. Both
  read the workspace copy of the same bytes (`downloads/garimpan-v0.3.2.html`, SHA-256
  identical to `index.html`).
- **Fork and adapt:** everything is one inline `<script>`: `buildRules()` holds the 15 regex
  literals with `label` / `re` / optional `groupReplace` / optional `validate`, `I18N` holds
  every user-facing string (9 languages: ko, en, es, zh, ja, ar, fr, pt, vi), `tokenClass()`
  maps labels to pill colours. There is no
  build step, no package manager and no dependencies. Copy, modify and redistribute under
  the MIT licence with attribution.
- **Not run:** the public benchmark suites `eval-harness-core` / `eval-data-leakage` — no
  benchmark score is claimed.

---

### 7. Repository layout

```
index.html                 the whole tool — v0.3.2 (79,153 B, SHA-256 623db271…eaccd8, MIT), single-file app
README.md                  Korean README (same content as this file)
README_EN.md               this English README (Drawerrr submission)
assets/garimpan-logo.png   1024×1024 logo (Product Hunt asset)
assets/garimpan-demo-ui.png  screenshot of the earlier v0.2 UI (Product Hunt asset, 2026-12-28 — predates the v0.3 D design)
tests/dummy_samples.txt    51 synthetic cases (v0.2 suite: 33 detection / 10 benign / 8 documented limitations)
tests/test_redaction.py    stdlib-only runner for the v0.2 rule set (extracts regexes from index.html at 23a06b0)
tests/RESULTS.md           exact results of the v0.2 run (index.html 27,400 B, SHA-256 f129250f…66e8)
LICENSE                    MIT License © 2026 hifund-commits
.nojekyll                  GitHub Pages marker
```

---

### 8. Version history

| Version | Commit | Notes |
|---|---|---|
| **v0.1** | `f6b193b` (v0.1.2) | First single HTML: consistent token redaction and restore, CSP `connect-src 'none'`. v0.1.1 fixed `+82` phones, RRN hyphen-less, card Luhn, IPv6 `::`; v0.1.2 synced the map on click-exclude, drag-to-add, `beforeunload` |
| **v0.2** | `23a06b0` | Red-team patch: fixed 9 of 13 documented misses (IPv4-mapped IPv6 full mask, GitHub fine-grained PAT, `+82` landlines, Amex 15-digit, prose password with digit, bare JWT, short `sk-` keys, RRN 7th digit 9, 3-3-6 account checkbox), 4 kept as honest limitations; 51/51 synthetic cases, 0/10 false positives. UI: file picker, custom words, click-to-exclude, `****` mode, `.txt` download, `beforeunload`. |
| **v0.3** | `48aaa9b`, `17408ed` | **D-design UI** (pastel, two core actions, collapsing settings panel, large copy button, Korean/English switch); 8 toggles (RRN month/day/gender validation, IP `v1.2.3.4` boundary, API-key `&` boundary), `execCommand` copy first for in-app webviews; 62/62 PASS |
| **v0.3.1** | `cf56178` | Context-aware **hyphen-less bank account** detection (bank name / account keyword, repeated bank name allowed, `…원` amount guard) + **8 hyphenated account layouts**; new **`ORDER` toggle** (주문·접수번호: `001-A12345678` and keyword-led order/receipt/tracking codes); round-trip restore 100 % on 13 tokens; **78/78 PASS** (51 static + 27 runtime); 53,994 B, SHA-256 `cc21db36…a3ea7a` |
| **v0.3.2** | `1d4ca6d` | UI expanded from 2 languages (KO/EN) to **9 languages** (한국어·English·Español·中文(简体)·日本語·العربية·Français·Português·Tiếng Việt); 3×3 grid of 9 language buttons; **Arabic RTL** (`dir="rtl"`, mirrored settings panel, letter-spacing 0, token pills `unicode-bidi: isolate`); `navigator.language` auto-detection and `sessionStorage` (`garimpan.lang`) storing only the language code; redaction engine and its 15 regex literals byte-identical to v0.3.1; **648/648 PASS** (90 static + 44 QuickJS + 514 headless Chromium); 79,153 B, SHA-256 `623db271…eaccd8` |

---

### 9. License

[MIT License](LICENSE) © 2026 hifund-commits. You may copy, modify, redistribute and reuse
GarimPan, including the test set, with attribution.
