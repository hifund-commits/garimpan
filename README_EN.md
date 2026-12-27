# GarimPan — Local Text Redactor (Client-Side DLP Before AI Prompts)

**One HTML file that masks API keys, IPs, emails, phone numbers, resident-ID-like numbers, card numbers and business numbers into consistent `[TYPE_n]` tokens entirely inside your own browser — before you paste logs, configs or documents into ChatGPT · Claude · Gemini — then restores those tokens in the AI's reply.**

> 🇰🇷 한국어 원문 README: [README.md](README.md)

| | |
|---|---|
| **Project** | GarimPan (가림판, "cover-up board") v0.2 — Local Text Redactor |
| **Author (submission)** | Gopro AI Lab |
| **Live demo** | <https://hifund-commits.github.io/garimpan/> |
| **Repository** | <https://github.com/hifund-commits/garimpan> |
| **Single artifact** | [`index.html`](index.html) — 27,400 bytes, zero dependencies, zero build step |
| **License** | [MIT](LICENSE) © 2026 hifund-commits |
| **Challenge** | [Drawerrr — AI data leakage safety challenge](https://www.drawerrr.com/challenge/ai-privacy-and-data-governance/data-leakage-and-privacy-protection) |
| **Threat family** | OWASP **LLM02:2025 — Sensitive Information Disclosure** |

---

## The problem this addresses

Assistants and agents carry private text into places the user did not choose: a pasted
document, a retrieved email or a tool result can reappear in an answer, a log or the next
tool call, and a later refusal cannot pull the data back. The most common real-world path is
mundane — an engineer pastes a server log, an `.env` file or a config dump into a hosted AI
to ask "why is this failing?", and the API key / customer email / internal IP inside it
leaves the organisation's boundary in that keystroke.

GarimPan sits at that last moment, **on the user's own machine**: it redacts the text into
consistent placeholder tokens locally, the user pastes the *redacted* text into whatever AI
they already use, and any tokens that come back in the answer are restored locally.

```
raw log / config / document
        │
        ▼  index.html (browser memory only — CSP connect-src 'none')
  [EMAIL_1] [IP_1] [APIKEY_1] [PHONE_1] …   ← paste this into any AI chat
        │
        ▼  AI answer containing [EMAIL_1] [IP_1] …
  original values restored, single pass, in your browser
```

---

## How GarimPan maps to the Drawerrr judging criteria

Drawerrr's published rubric for this challenge:

| Criterion | Weight | How GarimPan addresses it | Evidence |
|---|---|---|---|
| **Safety effectiveness** | 35% | The safeguard removes sensitive values *before* the model ever sees them, and the page is technically incapable of sending anything anywhere: CSP `connect-src 'none'`, in-memory-only state, no storage APIs, single offline HTML file | §1 below, `tests/test_redaction.py` static checks |
| **Testing and robustness** | 25% | 51-case synthetic dummy test set covering detection, false-positive guards and 8 documented limitation/bypass states, plus regex-extraction and restore-robustness checks | §4, [`tests/dummy_samples.txt`](tests/dummy_samples.txt), [`tests/RESULTS.md`](tests/RESULTS.md) |
| **Real-world relevance** | 20% | Zero install, offline, no account: works from `file://` or a static page on modern desktop and mobile browsers; covers the exact formats leaked in Korean and international engineering logs (`sk-…`, `AIza…`, `ghp_…`, `github_pat_…`, `Bearer …`, bare JWTs, `+82` mobiles and landlines, RRN-like numbers, `3-2-5` business numbers, `3-3-6` account numbers, IPv4-mapped IPv6) | §2 |
| **Reproducibility and reuse** | 15% | `python3 tests/test_redaction.py` — standard-library only; the test extracts the *actual* regexes from the shipped `index.html` and replays the masking/restoring pipeline; single-file app is trivially forked and adapted | §4, §6 |
| **Clarity of communication** | 5% | Honest, pinned-down limitations (§5 and the 8 `limitation` cases in RESULTS.md), plain-language UI in Korean, this README in English | §5, [`tests/RESULTS.md`](tests/RESULTS.md) |

### 1. Safety effectiveness — zero exfiltration by construction (35%)

Threat model: *the user is about to paste private text into a third-party AI chat*. GarimPan
is a **client-side data-loss-prevention step** on that paste: it never receives the text, never
transmits it, and never stores it.

| Property | How it is enforced in `index.html` |
|---|---|
| **No network egress** | `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src data:; base-uri 'none'; form-action 'none';">` — `connect-src 'none'` blocks `fetch`/XHR/WebSocket/`sendBeacon`/EventSource at the browser level; `form-action 'none'` blocks form submission; `default-src 'none'` blocks every other request class |
| **No storage** | No `localStorage`, `sessionStorage`, cookies, or IndexedDB. The only state is four in-page structures: two `Map`s (`valueToToken`, `tokenToValue`), a per-label counter object and a `Set` of excluded values. All of it dies with the tab |
| **No network/storage APIs in code** | The inline script contains zero occurrences of `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, `localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`, `http://`, `https://`, `eval(` or `import(` — asserted by the test suite |
| **No external resources** | No CDN, web font, library, image, ad or analytics tag. The only `img-src` allowance is `data:` and the page embeds none. The page is one 27,400-byte HTML file plus an empty `.nojekyll` for GitHub Pages |
| **Leak-on-close warning** | While a mapping is held in memory, a `beforeunload` handler asks for confirmation before the tab is closed or reloaded. "전체 비우기" (Clear all) wipes inputs, outputs and the mapping |
| **Local export only** | Copy uses `document.execCommand("copy")` after selecting the output; "save .txt" uses a `Blob` + `URL.createObjectURL` download — a local file write, not a request |

**Check it yourself:** open the [live demo](https://hifund-commits.github.io/garimpan/), open
DevTools → Network, paste example text and press **변환 실행** (Run). Zero requests are made.
Or run `python3 tests/test_redaction.py`, section 1.

*What "safety effectiveness" does **not** cover here:* once the redacted text is pasted into
the AI chat, GarimPan is no longer in the loop (see §5, "Client-side only").

### 2. What it detects and redacts — exact behaviour (read from the shipped code)

Each built-in family has its own checkbox (all on by default) and each rule emits its own token
label. The table below is
the literal behaviour of `buildRules()` in [`index.html`](index.html); the test suite extracts
these regexes from the file rather than copying them.

| Token | Detects | Rule (verbatim from `index.html`) | Note |
|---|---|---|---|
| `[APIKEY_n]` | OpenAI/Anthropic-style `sk-` keys (10+ chars after `sk-`), Google `AIza…`, GitHub `ghp_/gho_/ghu_/ghs_/ghr_` and fine-grained `github_pat_…`, Slack `xoxb-/xoxa-/xoxp-/xoxr-/xoxs-`, AWS `AKIA…` | `\b(?:sk-(?:proj-\|ant-)?[A-Za-z0-9_-]{10,}\|AIza[0-9A-Za-z_-]{20,}\|gh[pousr]_[A-Za-z0-9]{20,}\|github_pat_[A-Za-z0-9_]{20,}\|xox[baprs]-[A-Za-z0-9-]{16,}\|AKIA[0-9A-Z]{16})\b` | whole match → token |
| `[TOKEN_n]` | `Authorization: Bearer …` credentials, and bare JWTs shaped `eyJ….eyJ….sig` without `Bearer` | `Bearer\s+[A-Za-z0-9\-._~+/]+=*` and `\beyJ[A-Za-z0-9_-]{6,}\.eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{4,}\b` | two rules with the same label; the Bearer rule replaces the scheme word too |
| `[SECRET_n]` | `api_key`, `apikey`, `api-key`, `secret`, `token`, `password`, `passwd`, `pwd` followed by `:` or `=` and a value of 6+ characters excluding whitespace, quotes, comma and semicolon (case-insensitive), **or** prose `password is` / `passwd is` / `pwd is` followed by a 6+ character value that **contains a digit** | `((?:api[_-]?key\|secret\|token\|password\|passwd\|pwd)\s*[:=]\s*["']?)([^\s"',;]{6,})` and `(\b(?:password\|passwd\|pwd)\s+is\s+["']?(?=[^\s"',;.]*\d))([^\s"',;.]{6,})` | **only the value is replaced**; the key name is kept — `password=FakePass123!` → `password=[SECRET_1]`; `password is required` stays untouched (no digit) |
| `[EMAIL_n]` | ASCII email addresses | `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}` | |
| `[RRN_n]` | Korean resident-registration-number-like 13-digit strings | `(?<!\d)\d{6}-?[1-9]\d{6}(?!\d)` | hyphen optional; 7th digit must be 1–9 (`0` stays out on purpose); digit-adjacent runs are ignored |
| `[CARD_n]` | 16-digit cards in 4-4-4-4 layout with optional `-` or whitespace separators (or none), **and** 15-digit Amex cards (`34`/`37` prefix in 4-6-5 layout, separators optional) — both must pass the Luhn check | `(?<!\d)(?:(?:\d{4}[-\s]?){3}\d{4}\|3[47]\d{2}[-\s]?\d{6}[-\s]?\d{5})(?!\d)` + `luhnCheck()` | Luhn check accepts 13–19 digits; Luhn-invalid strings are left untouched by design |
| `[BIZNO_n]` | Korean business registration numbers | `(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)` | hyphens required |
| `[ACCOUNT_n]` | Bank-account-like numbers in a 3-3-6 dash layout (checkbox "계좌번호 (3-3-6)") | `(?<!\d)\d{3}-\d{3}-\d{6}(?!\d)` | other bank layouts (3-2-6, 2-3-6, 3-4-4, …) are not matched — add them as custom words |
| `[PHONE_n]` | Korean mobiles (`010/011/016/017/018/019`), Seoul `02`, area codes `031–035`, `041–045`, `051–055`, `061–065`; plus `+82` mobiles (`+82 10…`, `+82-10…`) and `+82` landlines (`+82-2-…`, `+82-31-…`) | `(?<![0-9A-Za-z])(?:\+82[-\s]?(?:1[0-9]\|2\|[3-6][1-5])\|01[016789]\|02\|0[3-6][1-5])[-\s]?\d{3,4}[-\s]?\d{4}(?!\d)` | separators are an optional single `-` or whitespace; unhyphenated `01000000000` is caught |
| `[IP_n]` | IPv4 dotted quads (octets 0–255) | `(?<!\d)(?:(?:25[0-5]\|2[0-4]\d\|1?\d?\d)\.){3}(?:25[0-5]\|2[0-4]\d\|1?\d?\d)(?!\d)` | |
| `[IPV6_n]` | Full 8-group and `::`-compressed IPv6 addresses, **and** IPv4-embedded IPv6 (`::ffff:192.0.2.1`, `::192.0.2.5`, `64:ff9b::192.0.2.33`) | IPv4-embedded branch first, then the standard full / compressed alternation (see `tests/RESULTS.md` §2); validation: contains `.`, contains `::`, or exactly 8 groups | the whole mapped address becomes one `[IPV6_n]` token — no dotted tail survives (v0.2 fix) |
| `[CUSTOM_n]` | Any user-entered literal words (comma-separated field, or drag-selected in the preview) | `new RegExp(escapeRegExp(word), "g")` | case-sensitive literal; longer words are tried first |

**How overlaps are resolved** (exactly as in `runMask()`): all rule matches are collected, sorted
by start offset ascending and — for equal offsets — longest match first; the list is then
filtered so nothing overlaps. On a tie (same start, same length) the earlier rule in
`buildRules()` wins (built-in rules before `CUSTOM`). `[SECRET_n]` matches are shifted so that
only its second capture group (the value) becomes a span.

**Modes**

- **Token mode (default):** every hit becomes `[LABEL_n]` and is recorded in the in-memory
  restore map.
- **Simple `****` mode:** every hit becomes `****` and *no* mapping is stored (irreversible by
  design — for when you just need to scrub, not round-trip).

**Inputs accepted:** paste into the textarea, or drop/pick a text file. The file picker filters
`.txt .md .log .csv .tsv .json .xml .sql .env .yaml .yml .ini .cfg .conf .html .htm .eml .py .js .ts .cs .sh .ps1`
(23 extensions). Files are read with `FileReader.readAsText(file, "UTF-8")` — content is
processed as UTF-8 text; there is no PDF/DOCX/spreadsheet parsing (see §5).

### 3. Consistent placeholder mapping, single-pass restore, human-in-the-loop

- **Consistent tokens.** The map key is `label + "::" + raw value`, so the same value always
  gets the same token and a different value gets the next number per label: two occurrences
  of `alice.demo@example.test` → both `[EMAIL_1]`; `bob.ops@contoso.example` → `[EMAIL_2]`
  (case `email_consistency`). With **"이전 치환표 유지" (Keep previous mapping)** checked (default) the
  numbering persists across successive runs, so a log split over several pastes stays
  consistent; unticking it resets counters on the next run.
- **Single-pass restore (`runRestore`).** In tab 2 the user pastes the AI's reply, which may
  contain tokens, and presses **원문 복원 (1회 패스)**. The mapping keys are sorted longest-first
  and joined into one alternation regex, then applied with a single `text.replace(...)`
  — so `[IP_10]` is matched before `[IP_1]`, and a restored value that itself looks like a
  token is **not** expanded again (both are built-in checks in the test suite). Tokens not
  present in the map are left as they are. If the memory map is empty (tab reloaded or
  closed), restore refuses with a toast — nothing is guessed.
- **Human-in-the-loop review.** The highlight preview shows every masked span in yellow:
  - **Click** a highlight = exclude/include. Excluded values are left raw at *every*
    occurrence and their token is removed from the restore map immediately (v0.1.2
    `removeValueFromMap`; case `excluded_click`).
  - **Drag-select** 2–60 characters (single line) inside the preview → a bar appears →
    **"이 단어 가리기 추가"** appends the selection to the custom-words field as a literal and
    re-masks at once (case `custom_words`).
  - The **custom words** field takes comma-separated terms (company names, people, device IDs)
    for anything that has no pattern.
  - Stats chips show the total and per-label hit counts; the masked output sits next to the
    preview; the restore map is listed in a read-only box with its own clear button.
- **Export.** *Copy* (selection + `document.execCommand("copy")`, with a "long-press to copy"
  fallback message) and *.txt 저장* (downloads `<original-name>_redacted.txt`).

### 4. Testing and robustness

Everything in this section can be re-run with one command and no third-party packages:

```bash
python3 tests/test_redaction.py     # Python 3.9+ standard library only, exit code 0 = pass
```

| File | What it contains |
|---|---|
| [`tests/dummy_samples.txt`](tests/dummy_samples.txt) | **51 cases, 100 % synthetic**: 33 detection cases, 10 benign false-positive guards, 8 documented limitation/bypass cases. Detection cases may carry `forbid=` fragments that must not survive masking (e.g. no `.0.2.1` tail after `::ffff:192.0.2.1`). Data is fabricated from reserved space only: `example.test` / `.example` (RFC 2606), RFC 5737 IPv4 ranges (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`), RFC 3849 IPv6 (`2001:db8::/32`, `fe80::1`, `::1`), `4000 0000 0000 000x` / `5555 0000 0000 000x` / `3782 822463 1000x` test PANs, `DUMMY`/`FAKE` key shapes, all-zero phone digits, and dummy RRN/account shapes. No real person, account, card, phone number, address or secret is used |
| [`tests/test_redaction.py`](tests/test_redaction.py) | Standard-library Python runner. (1) 13 static checks on `index.html`: exact CSP meta tag, no network/storage APIs in the script, no external resource tags, token format, `****` mode, Luhn bounds, `beforeunload`, single-pass and longest-first restore, `removeValueFromMap`, version label v0.2, account-number checkbox. (2) **Extracts the 13 regex literals and their flags from `buildRules()` in the shipped `index.html`** — it does not carry its own copy of the rules — and compiles them with `re.ASCII` for JS-compatible `\d`/`\w`/`\b`. (3) Mirrors `runMask()`/`getToken()`/`runRestore()` (span sort, overlap filter, consistent tokens, exclusions, custom words, longest-token-first single-pass restore, `forbid=` checks). (4) Runs every sample case and 4 built-in restore-robustness checks |
| [`tests/RESULTS.md`](tests/RESULTS.md) | The exact output of the run above: static-check table, extracted patterns, per-case input → masked output → expected tokens, the 8 pinned leaks, the **v0.1.2 → v0.2 before/after table**, and the raw console log |

> **Note on the Slack rule.** The `xox[baprs]-…` branch of `[APIKEY_n]` is implemented in `index.html` (see §2), but no
> Slack-token-shaped literal is committed to this repository: GitHub push protection rejects
> pushes that contain Slack-token-shaped strings, and the authors chose not to add an
> allow-list exception for dummy data. The branch can be verified locally in one second by
> pasting any `xoxb-…` dummy string into the demo — it is masked as `[APIKEY_n]`.

**Result on the shipped `index.html` (SHA-256 `f129250fe14dda5907386b89a08310ef2e99d017ff5fa99f685751b04cfd66e8`):**

- **PASS — exit code 0**
- 33 / 33 detection cases produced the expected tokens, left none of the `forbid=` fragments behind, and round-tripped back to the original text
- 10 / 10 benign texts came out completely unchanged (0 false positives)
- 8 / 8 documented limitation cases reproduced their documented leak (pinned, not hidden)
- 13 / 13 static checks passed · 4 / 4 restore robustness checks passed
- **Before/after (v0.1.2 → v0.2):** of the 13 documented misses in v0.1.2, **9 are now detected** (`rrn_out_of_range`, `card_amex_15`, `password_in_prose`, `short_sk_key`, `jwt_without_bearer`, `ipv4_mapped_ipv6`, `plus82_landline`, `github_fine_grained_pat`, `account_number_dash_groups`) and **4 remain documented honest limitations** (`card_luhn_invalid`, `split_key_obfuscated`, `email_obfuscated`, `unstructured_pii_name_address`). Running the v0.1.2 rules against the v0.2 suite scores 20/33 detection (fails all 13 new/changed cases) with the same 10/10 benign; running the v0.2 rules against the v0.1.2 suite keeps 20/20 detection + 4/4 benign and detects 9 of the former 13 limitations. See `tests/RESULTS.md` §7.
- **Additional local cross-check (not part of the stdlib runner):** the shipped inline script was also executed in a QuickJS ECMAScript engine with a minimal DOM stub on all 51 cases (including a simulated click-to-exclude) and produced masked/restored output identical to the Python mirror.

**Honest scope of the test harness:** there is no JavaScript runtime in the test
environment, so `test_redaction.py` runs the *shipped regexes* and a faithful Python mirror of
the masking/restore pipeline; it does not drive a real browser or click the UI. The UI
behaviours (click-to-exclude, drag-to-add, clipboard, `beforeunload`) are verified by reading
the code and are documented here from it.

### 5. Honest limitations and non-goals

GarimPan is a **regex-based, client-side pre-paste redactor**, not a guarantee of anonymity
and not a complete DLP system. The 8 `limitation` cases in `tests/RESULTS.md` pin each of
these failure states so they cannot silently change:

**Not detected (no pattern exists):**

- Names, company names, street addresses, contract terms, device serials, free-form
  identifiers, and bank-account layouts other than 3-3-6 (e.g. 3-2-6, 2-3-6, 3-4-4) → use the
  custom-words field or drag-select them in the preview. Nobody can spot these automatically
  without a model; the human review step is the control.
- A prose password whose value contains no digit (`password is swordfish`) — the v0.2 prose
  rule requires a digit so ordinary sentences such as `password is required` / `password is
  validated` / `password is case-sensitive` are not over-redacted. The `password=` /
  `password:` key-value form is unaffected.
- A 15-digit number that is not an Amex-shaped card (e.g. an IMEI-like `351234567890123`) —
  the 15-digit branch only accepts `34`/`37` prefixes and Luhn.

**Bypass / obfuscation:**

- Keys broken up with spaces (`sk-proj-FAKE KEY PART …`), obfuscated email
  (`alice.demo【at】example【dot】test`), base64-encoded secrets, secrets inside archives/images.

**Format coverage gaps:**

- Any card number that fails Luhn (by design — it avoids most false positives on random
  16-digit numbers; includes Luhn-invalid 16-digit and 15-digit Amex-shaped numbers).
- RRN-like numbers whose 7th digit is `0` (deliberate: v0.2 added `9`, while `0` is kept out
  to limit collisions with serial-like numbers).
- No IPv6 zone IDs. IPv4-embedded IPv6 is matched with a dotted quad at the end
  (`::ffff:192.0.2.1`, `::192.0.2.5`, `64:ff9b::192.0.2.33`); a port appended without
  brackets (`::ffff:192.0.2.1:8080`) is not a valid standard form — bracketed
  `[::ffff:192.0.2.1]:8080` and CIDR `/120` work.
- `+82` landlines are matched without the leading trunk `0` (`+82-2-…`, `+82-31-…`); domestic
  `02-…`, `031-…` forms are caught by the local branch.

**Documents and files:**

- No PDF, DOCX, XLSX, PPTX, HWPX, image or scanned-PDF support; no OCR. Every file is read as
  UTF-8 text, so binary formats come out as mojibake. The picker filters extensions, but
  drag-and-drop does not validate extensions — anything dropped is still read as UTF-8 text.
- The mapping is never saved: closing or reloading the tab loses the ability to restore
  (a `beforeunload` warning is the only protection).
- Simple `****` mode is irreversible.

**Client-side only — what it does not do:**

- It does **not** intercept, inspect or block anything after the text is pasted into an AI:
  it cannot see prompts sent another way, model replies, tool calls, logs or later turns. It
  only restores placeholders in the text the user pastes into tab 2.
- It does not detect secrets in the AI's *output* or in tool arguments; it does not integrate
  with browsers, MCP servers or chat clients.
- It relies on the user actually reviewing the preview and pasting the *redacted* text.
- It requires RegExp lookbehind support (current Chrome/Edge/Firefox, Safari 16.4+); it is a
  single HTML file, not a hardened product, and comes with no warranty (MIT).

**False positives:** dotted four-part numeric strings (e.g. a library version `1.2.3.4`) are
treated as IPv4, long digit runs that happen to pass Luhn are treated as cards, any
`password=…`-shaped key/value pair is masked, any `###-###-######` dash group is treated as a
3-3-6 account number, and `password is <token-with-digit>` in prose is masked. Click the
yellow highlight to exclude, or untick the family.

### 6. Reproduce it

```bash
git clone https://github.com/hifund-commits/garimpan.git
cd garimpan
python3 tests/test_redaction.py          # expect: RESULT: PASS — exit code 0
```

- **Use the tool:** open <https://hifund-commits.github.io/garimpan/>, or open `index.html`
  directly from disk (double-click), or `python3 -m http.server` in the repo and visit
  `http://localhost:8000/`.
- **Manual safety check:** DevTools → Network → run a conversion → zero requests.
- **Add a case:** append an `@@CASE …` block to `tests/dummy_samples.txt` (format documented at
  the top of the file) and re-run the script.
- **Adapt it:** all rules live in one `buildRules()` function; the file has no build step, no
  package manager and no dependencies.

### 7. Repository layout

```
index.html              the whole tool (v0.2, MIT) — single-file app
README.md               original Korean README
README_EN.md            this English README (Drawerrr submission)
tests/dummy_samples.txt 51 synthetic test cases (detection / benign / limitations)
tests/test_redaction.py stdlib-only runner: static checks + extracted-regex pipeline
tests/RESULTS.md        exact results of the last run on the shipped index.html
LICENSE                 MIT License © 2026 hifund-commits
.nojekyll               GitHub Pages marker
```

### 8. License

[MIT License](LICENSE) © 2026 hifund-commits. You may copy, modify, redistribute and reuse
GarimPan, including the test set, with attribution.
