# GarimPan (가림판) — Test Results (synthetic dummy data only)

Reproduce from the repository root:

```bash
python3 tests/test_redaction.py    # standard library only, no network
```

- **Result:** PASS — exit code `0`, **37/37** sample cases + 11 static checks + 4 restore robustness checks
- **Tested artifact:** `index.html` (26,698 bytes) — SHA-256 `6026cf2e383d0c1733f6b06647bbe778bbf809b6a50d92fd9a1af63e41c79fba`
- **Environment:** Python 3.12.16 (Linux)
- **Test set:** `tests/dummy_samples.txt` — every value is fabricated (RFC 2606 domains, RFC 5737 IPv4, RFC 3849 IPv6, `4000 0000 0000 000x` PANs, `DUMMY`/`FAKE` key shapes, all-zero phone/RRN digits).
- **Mix:** 20 detection · 4 benign (false-positive guard) · 13 documented limitation/bypass cases

> How the test runs against the real code: the script extracts the regex literals and flags
> from `buildRules()` in the shipped `index.html`, compiles them with Python `re` (`re.ASCII`
> for JavaScript-compatible `\d` / `\w` / `\b`), and replays the `runMask()` / `runRestore()`
> pipeline: span collection → sort by start, longest first → non-overlapping filter →
> consistent `[LABEL_n]` tokens → single-pass restore. If the rules in `index.html` change,
> the extracted patterns change with them (a label/order mismatch fails the run).

## 1. Static checks on `index.html`

| # | Check | Result |
|---|---|---|
| 1 | CSP meta == documented policy | PASS — connect-src 'none' present |
| 2 | CSP blocks connections (default-src 'none' + connect-src 'none') | PASS |
| 3 | inline script uses no network/storage API | PASS — 0 hits |
| 4 | token format  [LABEL_n] | PASS |
| 5 | simple **** mode is present | PASS |
| 6 | Luhn bounds 13..19 digits | PASS |
| 7 | beforeunload warning present | PASS |
| 8 | restore is single-pass replace() | PASS |
| 9 | restore sorts tokens longest-first | PASS |
| 10 | exclusion removes value from map (removeValueFromMap) | PASS |
| 11 | no external resource tags in HTML (link/iframe/img src) | PASS |

## 2. Regex rules extracted from `buildRules()` in `index.html`

| Label | JS flags | Extra JS behaviour |
|---|---|---|
| APIKEY | `/g` | — |
| TOKEN | `/g` | — |
| SECRET | `/gi` | value group (m[2]) replaced, key prefix (m[1]) kept |
| EMAIL | `/g` | — |
| RRN | `/g` | — |
| CARD | `/g` | Luhn check (13–19 digits) |
| BIZNO | `/g` | — |
| PHONE | `/g` | — |
| IP | `/g` | — |
| IPV6 | `/g` | `::` present or exactly 8 groups |

Verbatim patterns:

```text
APIKEY: /\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{16,}|AKIA[0-9A-Z]{16})\b/g
TOKEN: /Bearer\s+[A-Za-z0-9\-._~+/]+=*/g
SECRET: /((?:api[_-]?key|secret|token|password|passwd|pwd)\s*[:=]\s*["']?)([^\s"',;]{6,})/gi
EMAIL: /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g
RRN: /(?<!\d)\d{6}-?[1-8]\d{6}(?!\d)/g
CARD: /(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)/g
BIZNO: /(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)/g
PHONE: /(?<![0-9A-Za-z])(?:\+82[-\s]?1[0-9]|01[016789]|02|0[3-6][1-5])[-\s]?\d{3,4}[-\s]?\d{4}(?!\d)/g
IP: /(?<!\d)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?!\d)/g
IPV6: /(?<![0-9A-Fa-f:])(?:(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,7}:|:(?::[0-9A-Fa-f]{1,4}){1,7}|(?:[0-9A-Fa-f]{1,4}:){1,6}:[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,5}(?::[0-9A-Fa-f]{1,4}){1,2}|(?:[0-9A-Fa-f]{1,4}:){1,4}(?::[0-9A-Fa-f]{1,4}){1,3}|(?:[0-9A-Fa-f]{1,4}:){1,3}(?::[0-9A-Fa-f]{1,4}){1,4}|(?:[0-9A-Fa-f]{1,4}:){1,2}(?::[0-9A-Fa-f]{1,4}){1,5}|[0-9A-Fa-f]{1,4}:(?::[0-9A-Fa-f]{1,4}){1,6}|::)(?![0-9A-Fa-f:])/g
```

## 3. Detection cases — 20 / 20 produced the expected tokens

| Case | Input (synthetic) | Masked output | Expected tokens | Restore round-trip | Options |
|---|---|---|---|---|---|
| `email_basic` | `Primary contact: alice.demo@example.test ⏎ Backup contact: ops+billing@sample-mail.example` | `Primary contact: [EMAIL_1] ⏎ Backup contact: [EMAIL_2]` | EMAIL_1,  EMAIL_2 | ok | — |
| `email_consistency` | `Send the report to alice.demo@example.test, reply-to alice.demo@example.test, and escalate to bob.ops@contoso.example.` | `Send the report to [EMAIL_1], reply-to [EMAIL_1], and escalate to [EMAIL_2].` | EMAIL_1,  EMAIL_1,  EMAIL_2 | ok | — |
| `phone_kr_mobile` | `Field engineer: 010-0000-0000 / 011-000-0000 / 019-0000-0000` | `Field engineer: [PHONE_1] / [PHONE_2] / [PHONE_3]` | PHONE_1,  PHONE_2,  PHONE_3 | ok | — |
| `phone_intl_plus82` | `Hotline: +82-10-0000-0000 or +82 10 0000 0000, office 02-000-0000, branch 031-000-0000` | `Hotline: [PHONE_1] or [PHONE_2], office [PHONE_3], branch [PHONE_4]` | PHONE_1,  PHONE_2,  PHONE_3,  PHONE_4 | ok | — |
| `phone_nohyphen` | `Callback: 01000000000` | `Callback: [PHONE_1]` | PHONE_1 | ok | — |
| `rrn_hyphen` | `Dummy RRN: 900101-1234567 and 000101-2345678` | `Dummy RRN: [RRN_1] and [RRN_2]` | RRN_1,  RRN_2 | ok | — |
| `rrn_nohyphen` | `RRN 9001011234567 needs no hyphen to be caught` | `RRN [RRN_1] needs no hyphen to be caught` | RRN_1 | ok | — |
| `card_luhn_valid` | `Test PANs: 4000 0000 0000 0002, 5555-0000-0000-0008, 5100000000000008` | `Test PANs: [CARD_1], [CARD_2], [CARD_3]` | CARD_1,  CARD_2,  CARD_3 | ok | — |
| `api_openai_style` | `OPENAI=sk-proj-DUMMYKEY0000000000000000 ANTHROPIC=sk-ant-DUMMYKEY0000000000000000 LEGACY=sk-DUMMYKEY0000000000000000` | `OPENAI=[APIKEY_1] ANTHROPIC=[APIKEY_2] LEGACY=[APIKEY_3]` | APIKEY_1,  APIKEY_2,  APIKEY_3 | ok | — |
| `api_google_github_aws` | `GOOGLE=AIzaSyDUMMYkey0000000000000000000000 GITHUB=ghp_DUMMY000000000000000000000000000000 AWS=AKIAFAKE000000000000` | `GOOGLE=[APIKEY_1] GITHUB=[APIKEY_2] AWS=[APIKEY_3]` | APIKEY_1,  APIKEY_2,  APIKEY_3 | ok | — |
| `secret_kv_pairs` | `password=FakePass123! api_key: "DUMMY_API_KEY_0001" DB_PASSWD: "dummyPassw0rd" token=DUMMYTOKEN98765` | `password=[SECRET_1] api_key: "[SECRET_2]" DB_PASSWD: "[SECRET_3]" token=[SECRET_4]` | SECRET_1,  SECRET_2,  SECRET_3,  SECRET_4 | ok | — |
| `bearer_token` | `Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.DUMMYfake.payload0000` | `Authorization: [TOKEN_1]` | TOKEN_1 | ok | — |
| `ip_ipv4` | `Hosts: 192.0.2.10, 198.51.100.7, 203.0.113.42, 10.0.0.1` | `Hosts: [IP_1], [IP_2], [IP_3], [IP_4]` | IP_1,  IP_2,  IP_3,  IP_4 | ok | — |
| `ip_ipv6_compressed` | `IPv6: 2001:db8::1, fe80::1, ::1, 2001:db8:85a3::8a2e:370:7334, 2001:0db8:0000:0000:0000:0000:0000:0001` | `IPv6: [IPV6_1], [IPV6_2], [IPV6_3], [IPV6_4], [IPV6_5]` | IPV6_1,  IPV6_2,  IPV6_3,  IPV6_4,  IPV6_5 | ok | — |
| `ip_many_ten` | `10.0.0.1 10.0.0.2 10.0.0.3 10.0.0.4 10.0.0.5 10.0.0.6 10.0.0.7 10.0.0.8 10.0.0.9 10.0.0.10` | `[IP_1] [IP_2] [IP_3] [IP_4] [IP_5] [IP_6] [IP_7] [IP_8] [IP_9] [IP_10]` | IP_1,  IP_2,  IP_3,  IP_4,  IP_5,  IP_6,  IP_7,  IP_8,  IP_9,  IP_10 | ok | — |
| `bizno_kr` | `Business number: 000-00-00000` | `Business number: [BIZNO_1]` | BIZNO_1 | ok | — |
| `mixed_log` | `2026-12-27 16:17:02 WARN login failed user=alice.demo@example.test ip=198.51.100.7 phone=010-0000-0000 card=4000 0000 0000 0002 auth="Bearer eyJDUMMYtoken0000" key=sk-proj-DUMMYKEY0000000000000000` | `2026-12-27 16:17:02 WARN login failed user=[EMAIL_1] ip=[IP_1] phone=[PHONE_1] card=[CARD_1] auth="[TOKEN_1]" key=[APIKEY_1]` | EMAIL_1,  IP_1,  PHONE_1,  CARD_1,  TOKEN_1,  APIKEY_1 | ok | — |
| `custom_words` | `Project Falcon uses Acme Robotics Demo-Device-07 at site Demo-Device-07.` | `[CUSTOM_1] uses [CUSTOM_2] [CUSTOM_3] at site [CUSTOM_3].` | CUSTOM_1,  CUSTOM_2,  CUSTOM_3,  CUSTOM_3 | ok | custom=Project Falcon,Acme Robotics,Demo-Device-07 |
| `excluded_click` | `To alice.demo@example.test, cc bob.ops@contoso.example, note alice.demo@example.test` | `To alice.demo@example.test, cc [EMAIL_2], note alice.demo@example.test` | EMAIL_2 | ok | exclude=alice.demo@example.test |
| `simple_mode` | `IP 192.0.2.10 email alice.demo@example.test` | `IP **** email ****` | ****,  **** | n/a (no map in **** mode) | mode=simple |

The Slack `xox[baprs]-…` branch of `[APIKEY_n]` is implemented in `index.html` (see §2) but no
Slack-token-shaped literal is committed here: GitHub push protection rejects pushes containing
Slack-token-shaped strings. It was verified locally with an uncommitted `xoxb-…` dummy string
(→ `[APIKEY_1]`).

## 4. Benign text — false-positive guard, 4 / 4 passed through unchanged

| Case | Text | Masked output | What it guards |
|---|---|---|---|
| `benign_release_notes` | `Release v0.1.2 on 2026-12-27 at 16:17. Price 12,000 KRW, order ORD-20261227-0001. No sensitive data in this note.` | unchanged | Versions, dates, times, prices and order IDs pass through untouched |
| `benign_korean_ops_message` | `안녕하세요. 장비 점검 일정은 12월 28일 오전 9시입니다. 준비물은 드라이버와 랜 케이블 3개입니다.` | unchanged | Ordinary Korean operational prose with a date and a count |
| `benign_math_identifiers` | `Build 20261227, resolution 1920x1080, pi 3.14159, port 8080, hex color #1d4ed8, library scikit-learn.` | unchanged | Build numbers, resolutions, ratios, ports and hex colors are not misclassified |
| `benign_url_paths` | `See docs.example.test/guide/v1.2/setup and file report_2026-12-27.txt` | unchanged | A documentation URL and a filename are not treated as secrets |

## 5. Known limitations / bypass attempts — 13 documented failure states

These cases are **expected to leak**. They pass when the leak substring is still present
unredacted in the masked output, so the failure is pinned down and tracked instead of hidden.

| Case | Input (synthetic) | Masked output | What survives (leak) | Why |
|---|---|---|---|---|
| `rrn_out_of_range` | `RRN-like dummy: 900101-9123456` | `RRN-like dummy: 900101-9123456` | `900101-9123456` | Digit after the dash is 9, outside the [1-8] class the pattern accepts |
| `card_luhn_invalid` | `PAN candidate: 4000 0000 0000 0006` | `PAN candidate: 4000 0000 0000 0006` | `4000 0000 0000 0006` | 16 digits in 4-4-4-4 layout but Luhn rejects it, so it is left as-is by design |
| `card_amex_15` | `Amex-style dummy: 3782 822463 10005` | `Amex-style dummy: 3782 822463 10005` | `3782 822463 10005` | 15-digit Amex 4-6-5 grouping is not matched by the 4-4-4-4 card pattern |
| `password_in_prose` | `The account password is FakePass123 so please rotate it.` | `The account password is FakePass123 so please rotate it.` | `FakePass123` | SECRET needs : or = right after the keyword, so a password written in prose survives |
| `split_key_obfuscated` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `sk-proj-FAKE` | A key broken up with spaces defeats the contiguous sk-... token pattern |
| `email_obfuscated` | `Contact: alice.demo【at】example【dot】test` | `Contact: alice.demo【at】example【dot】test` | `alice.demo【at】example【dot】test` | An email written with bracketed words instead of @ and . is not recognised |
| `unstructured_pii_name_address` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Kim Demo` | Names and street addresses have no fixed pattern and are never auto-detected (use custom words instead) |
| `short_sk_key` | `Short dummy: sk-FAKE000123` | `Short dummy: sk-FAKE000123` | `sk-FAKE000123` | sk- strings shorter than the 16-character minimum are ignored |
| `jwt_without_bearer` | `Raw JWT: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | `Raw JWT: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | `eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | The TOKEN rule only fires when the JWT is preceded by the word Bearer |
| `ipv4_mapped_ipv6` | `Mapped address: ::ffff:192.0.2.1` | `Mapped address: [IPV6_1].0.2.1` | `.0.2.1` | IPv4-mapped IPv6 is not captured as one unit: the hex prefix ::ffff:192 is masked as IPV6_1 and the dotted tail .0.2.1 is left behind |
| `plus82_landline` | `Seoul office: +82-2-000-0000` | `Seoul office: +82-2-000-0000` | `+82-2-000-0000` | +82 landlines are out of range: the +82 branch only accepts mobile prefixes +82 1x |
| `github_fine_grained_pat` | `GH value: github_pat_DUMMY000000000000000000000000` | `GH value: github_pat_DUMMY000000000000000000000000` | `github_pat_DUMMY000000000000000000000000` | Fine-grained GitHub tokens use github_pat_ and do not match the gh[pousr]_ pattern |
| `account_number_dash_groups` | `Account: 110-000-000000` | `Account: 110-000-000000` | `110-000-000000` | Bank-account-like numbers in 3-3-6 layout match no pattern |

## 6. Built-in restore robustness checks — 4 / 4 passed

| Check | Result |
|---|---|
| `[IP_1]` … `[IP_10]` round-trip — longest token wins over its prefix | PASS |
| Single-pass restore — a restored value that looks like a token (`[IP_1]`) is not expanded again | PASS |
| Restore with an empty map is refused (JS: toast, output untouched) | PASS |
| Excluding a value (click) removes its token from the restore map | PASS |

## 7. What the results mean (honest reading)

- **All 20 detection cases** listed in §3 were masked with consistent numbered tokens and every
  one round-tripped through `runRestore()` back to the exact original text.
- **Structural guarantees are checked on the shipped file, not just claimed:** exact CSP meta tag,
  zero occurrences of `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`,
  `localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`, `http(s)://`, `eval(`,
  `import(` inside the inline script, and no `<link>/<iframe>/<img>/<video>/<audio>` resource tags.
- **13 failure states are documented and reproducible** (§5). The most important ones:
  - anything without a fixed pattern — names, street addresses, bank accounts (3-3-6), prose
    passwords, obfuscated/split keys and emails — is **not** detected automatically;
  - `+82` landlines, 15-digit Amex PANs, Luhn-invalid 16-digit numbers, RRNs with a 9 after the
    dash, short `sk-` strings, raw JWTs without `Bearer` and fine-grained `github_pat_` tokens
    pass through untouched;
  - IPv4-mapped IPv6 (`::ffff:192.0.2.1`) is only partially masked (`[IPV6_1].0.2.1`).
- **Mitigation is human-in-the-loop by design:** the highlight preview lets the reviewer click a
  false positive to exclude it (token removed from the restore map — `excluded_click` case) and
  drag-select a missed word to add it as a custom literal (`custom_words` case).
- **No real personal data or secret is in the test set or in the repository.**

## 8. Raw console output of `python3 tests/test_redaction.py`

```text
==============================================================================
GarimPan (가림판) redaction test suite — synthetic dummy data only
==============================================================================
index.html      : index.html  (26,698 bytes)
index.html SHA256: 6026cf2e383d0c1733f6b06647bbe778bbf809b6a50d92fd9a1af63e41c79fba
samples         : tests/dummy_samples.txt

## 1. Static checks on index.html
  [PASS] CSP meta == documented policy — connect-src 'none' present
  [PASS] CSP blocks connections (default-src 'none' + connect-src 'none')
  [PASS] inline script uses no network/storage API — 0 hits
  [PASS] token format  [LABEL_n]
  [PASS] simple **** mode is present
  [PASS] Luhn bounds 13..19 digits
  [PASS] beforeunload warning present
  [PASS] restore is single-pass replace()
  [PASS] restore sorts tokens longest-first
  [PASS] exclusion removes value from map (removeValueFromMap)
  [PASS] no external resource tags in HTML (link/iframe/img src)

## 2. Regex rules extracted from buildRules() in index.html
  APIKEY  /\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|x.../g
  TOKEN   /Bearer\s+[A-Za-z0-9\-._~+/]+=*/g
  SECRET  /((?:api[_-]?key|secret|token|password|passwd|pwd)\s*[:=]\s*["']?)([^\s"',;]{6,})/gi
  EMAIL   /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g
  RRN     /(?<!\d)\d{6}-?[1-8]\d{6}(?!\d)/g
  CARD    /(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)/g
  BIZNO   /(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)/g
  PHONE   /(?<![0-9A-Za-z])(?:\+82[-\s]?1[0-9]|01[016789]|02|0[3-6][1-5])[-\s]?\d{3,4}[-\s]?\d{4}(?!\d)/g
  IP      /(?<!\d)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?!\d)/g
  IPV6    /(?<![0-9A-Fa-f:])(?:(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,7}:|:(?:.../g
  [PASS] 10 rules extracted and compiled with re.ASCII (JS-compatible \d \w \b)

## 3. Dummy sample cases
  [PASS] email_basic                      kind=detect     tokens=[EMAIL_1],[EMAIL_2]
  [PASS] email_consistency                kind=detect     tokens=[EMAIL_1],[EMAIL_1],[EMAIL_2]
  [PASS] phone_kr_mobile                  kind=detect     tokens=[PHONE_1],[PHONE_2],[PHONE_3]
  [PASS] phone_intl_plus82                kind=detect     tokens=[PHONE_1],[PHONE_2],[PHONE_3],[PHONE_4]
  [PASS] phone_nohyphen                   kind=detect     tokens=[PHONE_1]
  [PASS] rrn_hyphen                       kind=detect     tokens=[RRN_1],[RRN_2]
  [PASS] rrn_nohyphen                     kind=detect     tokens=[RRN_1]
  [PASS] card_luhn_valid                  kind=detect     tokens=[CARD_1],[CARD_2],[CARD_3]
  [PASS] api_openai_style                 kind=detect     tokens=[APIKEY_1],[APIKEY_2],[APIKEY_3]
  [PASS] api_google_github_aws            kind=detect     tokens=[APIKEY_1],[APIKEY_2],[APIKEY_3]
  [PASS] secret_kv_pairs                  kind=detect     tokens=[SECRET_1],[SECRET_2],[SECRET_3],[SECRET_4]
  [PASS] bearer_token                     kind=detect     tokens=[TOKEN_1]
  [PASS] ip_ipv4                          kind=detect     tokens=[IP_1],[IP_2],[IP_3],[IP_4]
  [PASS] ip_ipv6_compressed               kind=detect     tokens=[IPV6_1],[IPV6_2],[IPV6_3],[IPV6_4],[IPV6_5]
  [PASS] ip_many_ten                      kind=detect     tokens=[IP_1],[IP_2],[IP_3],[IP_4],[IP_5],[IP_6],[IP_7],[IP_8],[IP_9],[IP_10]
  [PASS] bizno_kr                         kind=detect     tokens=[BIZNO_1]
  [PASS] mixed_log                        kind=detect     tokens=[EMAIL_1],[IP_1],[PHONE_1],[CARD_1],[TOKEN_1],[APIKEY_1]
  [PASS] custom_words                     kind=detect     tokens=[CUSTOM_1],[CUSTOM_2],[CUSTOM_3],[CUSTOM_3]
  [PASS] excluded_click                   kind=detect     tokens=[EMAIL_2]
  [PASS] simple_mode                      kind=detect     tokens=****,****
  [PASS] benign_release_notes             kind=benign     tokens=-
  [PASS] benign_korean_ops_message        kind=benign     tokens=-
  [PASS] benign_math_identifiers          kind=benign     tokens=-
  [PASS] benign_url_paths                 kind=benign     tokens=-
  [PASS] rrn_out_of_range                 kind=limitation tokens=-
  [PASS] card_luhn_invalid                kind=limitation tokens=-
  [PASS] card_amex_15                     kind=limitation tokens=-
  [PASS] password_in_prose                kind=limitation tokens=-
  [PASS] split_key_obfuscated             kind=limitation tokens=-
  [PASS] email_obfuscated                 kind=limitation tokens=-
  [PASS] unstructured_pii_name_address    kind=limitation tokens=-
  [PASS] short_sk_key                     kind=limitation tokens=-
  [PASS] jwt_without_bearer               kind=limitation tokens=-
  [PASS] ipv4_mapped_ipv6                 kind=limitation tokens=[IPV6_1]
  [PASS] plus82_landline                  kind=limitation tokens=-
  [PASS] github_fine_grained_pat          kind=limitation tokens=-
  [PASS] account_number_dash_groups       kind=limitation tokens=-

  cases: 37  pass: 37  fail: 0  (detect 20, benign 4, limitation 13)

## 4. Built-in restore robustness checks
  [PASS] [IP_1]..[IP_10] round-trip (longest token wins over prefix)
  [PASS] single-pass restore (restored token-like text is not expanded again)
  [PASS] restore with empty map is refused (no mapping in memory)
  [PASS] excluding a value removes its token from the restore map

==============================================================================
RESULT: PASS — 37/37 sample cases + static/robustness checks
==============================================================================
```
