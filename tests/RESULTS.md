# GarimPan (가림판) — Test Results (synthetic dummy data only)

Reproduce from the repository root:

```bash
python3 tests/test_redaction.py    # standard library only, no network
```

- **Result:** PASS — exit code `0`, **51/51** sample cases + 13 static checks + 4 restore robustness checks
- **Tested artifact:** `index.html` (27,400 bytes) — SHA-256 `f129250fe14dda5907386b89a08310ef2e99d017ff5fa99f685751b04cfd66e8`
- **Environment:** Python 3.12.16 (Linux)
- **Test set:** `tests/dummy_samples.txt` — every value is fabricated (RFC 2606 domains, RFC 5737 IPv4, RFC 3849 IPv6, `4000 0000 0000 000x` / `3782 822463 1000x` PANs, `DUMMY`/`FAKE` key shapes, all-zero phone/RRN/account digits).
- **Mix:** 33 detection · 10 benign (false-positive guard) · 8 documented limitation/bypass cases
- **Version:** v0.2 (Red-Team Patch) — **before/after comparison against v0.1.2 in §7**

> How the test runs against the real code: the script extracts the regex literals and flags
> from `buildRules()` in the shipped `index.html`, compiles them with Python `re` (`re.ASCII`
> for JavaScript-compatible `\d` / `\w` / `\b`), and replays the `runMask()` / `runRestore()`
> pipeline: span collection → sort by start, longest first → non-overlapping filter →
> consistent `[LABEL_n]` tokens → single-pass restore. If the rules in `index.html` change,
> the extracted patterns change with them (a label/order mismatch fails the run). Detection
> cases may also declare `forbid=` substrings that must **not** survive masking (used by the
> IPv4-mapped IPv6 cases so a partial `[IPV6_1].0.2.1` no longer passes).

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
| 12 | version label v0.2 in header and footer | PASS |
| 13 | account-number opt-in checkbox present (optBank) | PASS |

## 2. Regex rules extracted from `buildRules()` in `index.html`

v0.2 has **13 rules** (v0.1.2 had 10): two `TOKEN` rules (Bearer + bare JWT), two `SECRET` rules
(key=value + prose `password is …`), and a new `ACCOUNT` rule (3-3-6).

| Label | JS flags | Extra JS behaviour |
|---|---|---|
| APIKEY | `/g` | — |
| TOKEN | `/g` | — |
| TOKEN | `/g` | — |
| SECRET | `/gi` | value group (m[2]) replaced, key prefix (m[1]) kept |
| SECRET | `/gi` | value group (m[2]) replaced, key prefix (m[1]) kept |
| EMAIL | `/g` | — |
| RRN | `/g` | — |
| CARD | `/g` | Luhn check (13–19 digits) |
| BIZNO | `/g` | — |
| ACCOUNT | `/g` | — |
| PHONE | `/g` | — |
| IP | `/g` | — |
| IPV6 | `/g` | contains `.`, contains `::`, or exactly 8 groups |

Verbatim patterns:

```text
APIKEY: /\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{10,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{16,}|AKIA[0-9A-Z]{16})\b/g
TOKEN: /Bearer\s+[A-Za-z0-9\-._~+/]+=*/g
TOKEN: /\beyJ[A-Za-z0-9_-]{6,}\.eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{4,}\b/g
SECRET: /((?:api[_-]?key|secret|token|password|passwd|pwd)\s*[:=]\s*["']?)([^\s"',;]{6,})/gi
SECRET: /(\b(?:password|passwd|pwd)\s+is\s+["']?(?=[^\s"',;.]*\d))([^\s"',;.]{6,})/gi
EMAIL: /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g
RRN: /(?<!\d)\d{6}-?[1-9]\d{6}(?!\d)/g
CARD: /(?<!\d)(?:(?:\d{4}[-\s]?){3}\d{4}|3[47]\d{2}[-\s]?\d{6}[-\s]?\d{5})(?!\d)/g
BIZNO: /(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)/g
ACCOUNT: /(?<!\d)\d{3}-\d{3}-\d{6}(?!\d)/g
PHONE: /(?<![0-9A-Za-z])(?:\+82[-\s]?(?:1[0-9]|2|[3-6][1-5])|01[016789]|02|0[3-6][1-5])[-\s]?\d{3,4}[-\s]?\d{4}(?!\d)/g
IP: /(?<!\d)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?!\d)/g
IPV6: /(?<![0-9A-Fa-f:])(?:(?:[0-9A-Fa-f]{0,4}:){2,7}(?:[0-9A-Fa-f]{0,4}:)?(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}|(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,7}:|:(?::[0-9A-Fa-f]{1,4}){1,7}|(?:[0-9A-Fa-f]{1,4}:){1,6}:[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,5}(?::[0-9A-Fa-f]{1,4}){1,2}|(?:[0-9A-Fa-f]{1,4}:){1,4}(?::[0-9A-Fa-f]{1,4}){1,3}|(?:[0-9A-Fa-f]{1,4}:){1,3}(?::[0-9A-Fa-f]{1,4}){1,4}|(?:[0-9A-Fa-f]{1,4}:){1,2}(?::[0-9A-Fa-f]{1,4}){1,5}|[0-9A-Fa-f]{1,4}:(?::[0-9A-Fa-f]{1,4}){1,6}|::)(?![0-9A-Fa-f:])/g
```

## 3. Detection cases — 33 / 33 produced the expected tokens

| Case | Input (synthetic) | Masked output | Expected tokens | Restore round-trip | Options |
|---|---|---|---|---|---|
| `email_basic` | `Primary contact: alice.demo@example.test ⏎ Backup contact: ops+billing@sample-mail.example` | `Primary contact: [EMAIL_1] ⏎ Backup contact: [EMAIL_2]` | EMAIL_1, EMAIL_2 | ok | — |
| `email_consistency` | `Send the report to alice.demo@example.test, reply-to alice.demo@example.test, and escalate to bob.ops@contoso.example.` | `Send the report to [EMAIL_1], reply-to [EMAIL_1], and escalate to [EMAIL_2].` | EMAIL_1, EMAIL_1, EMAIL_2 | ok | — |
| `phone_kr_mobile` | `Field engineer: 010-0000-0000 / 011-000-0000 / 019-0000-0000` | `Field engineer: [PHONE_1] / [PHONE_2] / [PHONE_3]` | PHONE_1, PHONE_2, PHONE_3 | ok | — |
| `phone_intl_plus82` | `Hotline: +82-10-0000-0000 or +82 10 0000 0000, office 02-000-0000, branch 031-000-0000` | `Hotline: [PHONE_1] or [PHONE_2], office [PHONE_3], branch [PHONE_4]` | PHONE_1, PHONE_2, PHONE_3, PHONE_4 | ok | — |
| `plus82_landline` | `Seoul office: +82-2-000-0000` | `Seoul office: [PHONE_1]` | PHONE_1 | ok | — |
| `phone_plus82_landline_variants` | `Seoul: +82-2-000-0000, +82 2 0000 0000, Gyeonggi: +82-31-000-0000` | `Seoul: [PHONE_1], [PHONE_2], Gyeonggi: [PHONE_3]` | PHONE_1, PHONE_2, PHONE_3 | ok | — |
| `phone_nohyphen` | `Callback: 01000000000` | `Callback: [PHONE_1]` | PHONE_1 | ok | — |
| `rrn_hyphen` | `Dummy RRN: 900101-1234567 and 000101-2345678` | `Dummy RRN: [RRN_1] and [RRN_2]` | RRN_1, RRN_2 | ok | — |
| `rrn_nohyphen` | `RRN 9001011234567 needs no hyphen to be caught` | `RRN [RRN_1] needs no hyphen to be caught` | RRN_1 | ok | — |
| `rrn_out_of_range` | `RRN-like dummy: 900101-9123456` | `RRN-like dummy: [RRN_1]` | RRN_1 | ok | — |
| `card_luhn_valid` | `Test PANs: 4000 0000 0000 0002, 5555-0000-0000-0008, 5100000000000008` | `Test PANs: [CARD_1], [CARD_2], [CARD_3]` | CARD_1, CARD_2, CARD_3 | ok | — |
| `card_amex_15` | `Amex-style dummy: 3782 822463 10005` | `Amex-style dummy: [CARD_1]` | CARD_1 | ok | — |
| `card_amex_15_variants` | `Amex hyphen: 3782-822463-10005 and contiguous: 378282246310005` | `Amex hyphen: [CARD_1] and contiguous: [CARD_2]` | CARD_1, CARD_2 | ok | — |
| `api_openai_style` | `OPENAI=sk-proj-DUMMYKEY0000000000000000 ANTHROPIC=sk-ant-DUMMYKEY0000000000000000 LEGACY=sk-DUMMYKEY0000000000000000` | `OPENAI=[APIKEY_1] ANTHROPIC=[APIKEY_2] LEGACY=[APIKEY_3]` | APIKEY_1, APIKEY_2, APIKEY_3 | ok | — |
| `api_google_github_aws` | `GOOGLE=AIzaSyDUMMYkey0000000000000000000000 GITHUB=ghp_DUMMY000000000000000000000000000000 AWS=AKIAFAKE000000000000` | `GOOGLE=[APIKEY_1] GITHUB=[APIKEY_2] AWS=[APIKEY_3]` | APIKEY_1, APIKEY_2, APIKEY_3 | ok | — |
| `github_fine_grained_pat` | `GH value: github_pat_DUMMY000000000000000000000000` | `GH value: [APIKEY_1]` | APIKEY_1 | ok | — |
| `short_sk_key` | `Short dummy: sk-FAKE000123` | `Short dummy: [APIKEY_1]` | APIKEY_1 | ok | — |
| `secret_kv_pairs` | `password=FakePass123! api_key: "DUMMY_API_KEY_0001" DB_PASSWD: "dummyPassw0rd" token=DUMMYTOKEN98765` | `password=[SECRET_1] api_key: "[SECRET_2]" DB_PASSWD: "[SECRET_3]" token=[SECRET_4]` | SECRET_1, SECRET_2, SECRET_3, SECRET_4 | ok | — |
| `password_in_prose` | `The account password is FakePass123 so please rotate it.` | `The account password is [SECRET_1] so please rotate it.` | SECRET_1 | ok | — |
| `password_in_prose_quoted` | `Reset note: the passwd is "FakePass123" until Friday.` | `Reset note: the passwd is "[SECRET_1]" until Friday.` | SECRET_1 | ok | — |
| `bearer_token` | `Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.DUMMYfake.payload0000` | `Authorization: [TOKEN_1]` | TOKEN_1 | ok | — |
| `jwt_without_bearer` | `Raw JWT: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | `Raw JWT: [TOKEN_1]` | TOKEN_1 | ok | — |
| `ip_ipv4` | `Hosts: 192.0.2.10, 198.51.100.7, 203.0.113.42, 10.0.0.1` | `Hosts: [IP_1], [IP_2], [IP_3], [IP_4]` | IP_1, IP_2, IP_3, IP_4 | ok | — |
| `ip_ipv6_compressed` | `IPv6: 2001:db8::1, fe80::1, ::1, 2001:db8:85a3::8a2e:370:7334, 2001:0db8:0000:0000:0000:0000:0000:0001` | `IPv6: [IPV6_1], [IPV6_2], [IPV6_3], [IPV6_4], [IPV6_5]` | IPV6_1, IPV6_2, IPV6_3, IPV6_4, IPV6_5 | ok | — |
| `ipv4_mapped_ipv6` | `Mapped address: ::ffff:192.0.2.1` | `Mapped address: [IPV6_1]` | IPV6_1 | ok | forbid=.0.2.1 |
| `ipv4_mapped_ipv6_variants` | `Mapped: ::ffff:198.51.100.7, ::192.0.2.5, 64:ff9b::192.0.2.33` | `Mapped: [IPV6_1], [IPV6_2], [IPV6_3]` | IPV6_1, IPV6_2, IPV6_3 | ok | forbid=.51.100.7,.0.2.5,.0.2.33 |
| `ip_many_ten` | `10.0.0.1 10.0.0.2 10.0.0.3 10.0.0.4 10.0.0.5 10.0.0.6 10.0.0.7 10.0.0.8 10.0.0.9 10.0.0.10` | `[IP_1] [IP_2] [IP_3] [IP_4] [IP_5] [IP_6] [IP_7] [IP_8] [IP_9] [IP_10]` | IP_1, IP_2, IP_3, IP_4, IP_5, IP_6, IP_7, IP_8, IP_9, IP_10 | ok | — |
| `bizno_kr` | `Business number: 000-00-00000` | `Business number: [BIZNO_1]` | BIZNO_1 | ok | — |
| `account_number_dash_groups` | `Account: 110-000-000000` | `Account: [ACCOUNT_1]` | ACCOUNT_1 | ok | — |
| `mixed_log` | `2026-12-27 16:17:02 WARN login failed user=alice.demo@example.test ip=198.51.100.7 phone=010-0000-0000 card=4000 0000 0000 0002 auth="Bearer eyJDUMMYtoken0000" key=sk-proj-DUMMYKEY0000000000000000` | `2026-12-27 16:17:02 WARN login failed user=[EMAIL_1] ip=[IP_1] phone=[PHONE_1] card=[CARD_1] auth="[TOKEN_1]" key=[APIKEY_1]` | EMAIL_1, IP_1, PHONE_1, CARD_1, TOKEN_1, APIKEY_1 | ok | — |
| `custom_words` | `Project Falcon uses Acme Robotics Demo-Device-07 at site Demo-Device-07.` | `[CUSTOM_1] uses [CUSTOM_2] [CUSTOM_3] at site [CUSTOM_3].` | CUSTOM_1, CUSTOM_2, CUSTOM_3, CUSTOM_3 | ok | custom=Project Falcon,Acme Robotics,Demo-Device-07 |
| `excluded_click` | `To alice.demo@example.test, cc bob.ops@contoso.example, note alice.demo@example.test` | `To alice.demo@example.test, cc [EMAIL_2], note alice.demo@example.test` | EMAIL_2 | ok | exclude=alice.demo@example.test |
| `simple_mode` | `IP 192.0.2.10 email alice.demo@example.test` | `IP **** email ****` | ****, **** | n/a (no map in **** mode) | mode=simple |

The Slack `xox[baprs]-…` branch of `[APIKEY_n]` is implemented in `index.html` (see §2) but no
Slack-token-shaped literal is committed here: GitHub push protection rejects pushes containing
Slack-token-shaped strings. It was verified locally with an uncommitted `xoxb-…` dummy string
(→ `[APIKEY_1]`).

## 4. Benign text — false-positive guard, 10 / 10 passed through unchanged

| Case | Text | Masked output | What it guards |
|---|---|---|---|
| `benign_release_notes` | `Release v0.1.2 on 2026-12-27 at 16:17. Price 12,000 KRW, order ORD-20261227-0001. No sensitive data in this note.` | unchanged | Versions, dates, times, prices and order IDs pass through untouched |
| `benign_korean_ops_message` | `안녕하세요. 장비 점검 일정은 12월 28일 오전 9시입니다. 준비물은 드라이버와 랜 케이블 3개입니다.` | unchanged | Ordinary Korean operational prose with a date and a count |
| `benign_math_identifiers` | `Build 20261227, resolution 1920x1080, pi 3.14159, port 8080, hex color #1d4ed8, library scikit-learn.` | unchanged | Build numbers, resolutions, ratios, ports and hex colors are not misclassified |
| `benign_url_paths` | `See docs.example.test/guide/v1.2/setup and file report_2026-12-27.txt` | unchanged | A documentation URL and a filename are not treated as secrets |
| `benign_password_prose_required` | `A strong password is required to continue. The password is validated on the server. The token is valid until Friday.` | unchanged | (v0.2 new) ordinary "password is required/validated" prose has no digit in the value so it is not redacted |
| `benign_git_hashes` | `Commits 8f3dbef and 8f3dbef9a1c2d3e4f5b6a7c8d9e0f1a2b3c4d5e6 are in the log.` | unchanged | (v0.2 new) short and full git commit hashes are not keys or IDs |
| `benign_versions_timestamps` | `Version v0.2.0 at 2026-12-27 16:17:02, build 20261227.1617, sha256 6026cf2e383d0c1733f6b06647bbe778bbf809b6a50d92fd9a1af63e41c79fba.` | unchanged | (v0.2 new) version strings, timestamps, build stamps and a sha256 digest pass through |
| `benign_ip_like_math` | `Math: pi 3.14159, ratio 16:9, bounds 10.0.0.256 and 999.999.999.999, port 8080.` | unchanged | (v0.2 new) out-of-range IPv4-like numbers and ratios are left alone |
| `benign_non_account_dash_groups` | `References: 11-000-000000 (2-3-6), 110-00-000000 (3-2-6), 110-000-00000 (3-3-5).` | unchanged | (v0.2 new) dash groups that are not 3-3-6 (2-3-6, 3-2-6, 3-3-5) are not treated as account numbers |
| `benign_sk_words` | `Words like task-list, disk-2026-12-27, and risk-free are not API keys.` | unchanged | (v0.2 new) words containing sk- mid-word (task-list, disk-…, risk-free) are not API keys |

Six of these ten benign cases are new in v0.2 (`benign_password_prose_required`,
`benign_git_hashes`, `benign_versions_timestamps`, `benign_ip_like_math`,
`benign_non_account_dash_groups`, `benign_sk_words`) and exercise the new prose-password,
Account 3-3-6, short-`sk-` and IPv4-embedded IPv6 rules. **False positives on the benign set:
0 in v0.1.2 and 0 in v0.2.**

## 5. Known limitations / bypass attempts — 8 documented failure states

These cases are **expected to leak**. They pass when the leak substring is still present
unredacted in the masked output, so the failure is pinned down and tracked instead of hidden.

| Case | Input (synthetic) | Masked output | What survives (leak) | Why |
|---|---|---|---|---|
| `card_luhn_invalid` | `PAN candidate: 4000 0000 0000 0006` | `PAN candidate: 4000 0000 0000 0006` | `4000 0000 0000 0006` | 16 digits in 4-4-4-4 layout but Luhn rejects it, so it is left as-is by design |
| `card_amex_luhn_invalid` | `Amex-style dummy: 3782 822463 10006` | `Amex-style dummy: 3782 822463 10006` | `3782 822463 10006` | (v0.2 new) 15-digit Amex layout but Luhn rejects it, so it is left as-is by design |
| `split_key_obfuscated` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `sk-proj-FAKE` | A key broken up with spaces defeats the contiguous sk-... token pattern |
| `email_obfuscated` | `Contact: alice.demo【at】example【dot】test` | `Contact: alice.demo【at】example【dot】test` | `alice.demo【at】example【dot】test` | An email written with bracketed words instead of @ and . is not recognised |
| `unstructured_pii_name_address` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Kim Demo` | Names and street addresses have no fixed pattern and are never auto-detected (use custom words instead) |
| `rrn_seventh_digit_zero` | `RRN-like dummy: 900101-0123456` | `RRN-like dummy: 900101-0123456` | `900101-0123456` | (v0.2 new) 7th digit 0 stays outside the [1-9] class on purpose (reduces serial-number collisions); only 9 was added |
| `password_in_prose_no_digit` | `The password is swordfish so please change it.` | `The password is swordfish so please change it.` | `swordfish` | (v0.2 new) the prose password rule requires a digit in the value, so an all-letter prose password is missed |
| `imei_15_digits` | `Device IMEI: 351234567890123` | `Device IMEI: 351234567890123` | `351234567890123` | (v0.2 new) 15-digit non-Amex number (IMEI-like) — the 15-digit card branch only accepts Amex prefixes 34/37 with Luhn |

## 6. Built-in restore robustness checks — 4 / 4 passed

| Check | Result |
|---|---|
| `[IP_1]` … `[IP_10]` round-trip — longest token wins over its prefix | PASS |
| Single-pass restore — a restored value that looks like a token (`[IP_1]`) is not expanded again | PASS |
| Restore with an empty map is refused (JS: toast, output untouched) | PASS |
| Excluding a value (click) removes its token from the restore map | PASS |

## 7. v0.1.2 → v0.2 before/after comparison

### 7.1 Summary

| Metric | v0.1.2 (`6026cf2e…`) | v0.2 (`f129250fe14dda5907386b89a08310ef2e99d017ff5fa99f685751b04cfd66e8`) |
|---|---|---|
| Sample cases in `tests/dummy_samples.txt` | 37 | 51 |
| Detection cases passed | 20 / 20 | 33 / 33 |
| Benign (false-positive guard) passed | 4 / 4 (0 FP) | 10 / 10 (0 FP) |
| Documented limitation cases (pinned leaks) | 13 / 13 | 8 / 8 |
| Rules extracted from `buildRules()` | 10 | 13 |
| Static checks on `index.html` | 11 / 11 | 13 / 13 |
| **Original 13 documented misses: FIXED** | — | **9 / 13** |
| **Original 13 documented misses: KEPT (honest limitation)** | 13 | **4 / 13** |

### 7.2 The 13 original v0.1.2 limitation cases — same input, v0.1.2 rules vs v0.2 rules

| Case | Input (synthetic) | v0.1.2 masked output | v0.2 masked output | v0.2 tokens | Outcome |
|---|---|---|---|---|---|
| `rrn_out_of_range` | `RRN-like dummy: 900101-9123456` | `RRN-like dummy: 900101-9123456` | `RRN-like dummy: [RRN_1]` | [RRN_1] | FIXED |
| `card_luhn_invalid` | `PAN candidate: 4000 0000 0000 0006` | `PAN candidate: 4000 0000 0000 0006` | `PAN candidate: 4000 0000 0000 0006` | — | KEPT (documented limitation) |
| `card_amex_15` | `Amex-style dummy: 3782 822463 10005` | `Amex-style dummy: 3782 822463 10005` | `Amex-style dummy: [CARD_1]` | [CARD_1] | FIXED |
| `password_in_prose` | `The account password is FakePass123 so please rotate it.` | `The account password is FakePass123 so please rotate it.` | `The account password is [SECRET_1] so please rotate it.` | [SECRET_1] | FIXED |
| `split_key_obfuscated` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | `Recovered fragment: sk-proj-FAKE KEY PART 0000000000 (split across two chunks)` | — | KEPT (documented limitation) |
| `email_obfuscated` | `Contact: alice.demo【at】example【dot】test` | `Contact: alice.demo【at】example【dot】test` | `Contact: alice.demo【at】example【dot】test` | — | KEPT (documented limitation) |
| `unstructured_pii_name_address` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Customer: Kim Demo, 123 Sample Street, Demo City` | `Customer: Kim Demo, 123 Sample Street, Demo City` | — | KEPT (documented limitation) |
| `short_sk_key` | `Short dummy: sk-FAKE000123` | `Short dummy: sk-FAKE000123` | `Short dummy: [APIKEY_1]` | [APIKEY_1] | FIXED |
| `jwt_without_bearer` | `Raw JWT: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | `Raw JWT: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkdW1teSJ9.DUMMYsig0000` | `Raw JWT: [TOKEN_1]` | [TOKEN_1] | FIXED |
| `ipv4_mapped_ipv6` | `Mapped address: ::ffff:192.0.2.1` | `Mapped address: [IPV6_1].0.2.1` | `Mapped address: [IPV6_1]` | [IPV6_1] | FIXED |
| `plus82_landline` | `Seoul office: +82-2-000-0000` | `Seoul office: +82-2-000-0000` | `Seoul office: [PHONE_1]` | [PHONE_1] | FIXED |
| `github_fine_grained_pat` | `GH value: github_pat_DUMMY000000000000000000000000` | `GH value: github_pat_DUMMY000000000000000000000000` | `GH value: [APIKEY_1]` | [APIKEY_1] | FIXED |
| `account_number_dash_groups` | `Account: 110-000-000000` | `Account: 110-000-000000` | `Account: [ACCOUNT_1]` | [ACCOUNT_1] | FIXED |

**Counts: 9 FIXED · 4 KEPT = 13.**

Fixed (9): `ipv4_mapped_ipv6` (whole address → one `[IPV6_1]`, no `.0.2.1` tail),
`github_fine_grained_pat` (`github_pat_…` → `[APIKEY_1]`), `plus82_landline` (`+82-2-…`,
`+82-31-…` → `[PHONE_1]`), `card_amex_15` (Amex 15-digit 4-6-5, Luhn-valid → `[CARD_1]`),
`password_in_prose` (`password is FakePass123` → only the value → `[SECRET_1]`),
`rrn_out_of_range` (7th digit 9 → `[RRN_1]`), `short_sk_key` (`sk-` min 10 chars → `[APIKEY_1]`),
`jwt_without_bearer` (bare `eyJ….eyJ….sig` → `[TOKEN_1]`), `account_number_dash_groups`
(3-3-6 → `[ACCOUNT_1]`).

Kept (4, honest limitations): `card_luhn_invalid` (Luhn-invalid by design),
`split_key_obfuscated` (key broken by spaces), `email_obfuscated` (`【at】`/`【dot】`),
`unstructured_pii_name_address` (names/addresses have no pattern).

### 7.3 Cross-version matrix (exact suite results)

| Rules | Suite | Detection | Benign (FP) | Limitation |
|---|---|---|---|---|
| v0.1.2 | v0.1.2 (37 cases) | 20 / 20 | 4 / 4 | 13 / 13 |
| v0.1.2 | v0.2 (51 cases) | 20 / 33 | 10 / 10 | 8 / 8 |
| v0.2 | v0.1.2 (37 cases) | 20 / 20 | 4 / 4 | 4 / 13 |
| v0.2 | v0.2 (51 cases) | 33 / 33 | 10 / 10 | 8 / 8 |

- Reading row 2: the v0.1.2 rules on the v0.2 suite fail all 13 new/changed detection cases
  (9 converted limitations + 4 new variant cases) but still show 10/10 benign — the v0.2 benign
  cases are not false-positive traps for the old rules either.
- Reading row 3: the v0.2 rules keep 20/20 original detection + 4/4 original benign, and now
  detect 9 of the 13 former limitations, so only 4 of the old 13 remain pinned leaks (the same
  4 listed as KEPT above; the other 9 old `limitation` cases legitimately fail their old
  "must leak" expectation because they are fixed).

### 7.4 What changed in `index.html` (v0.2 Red-Team Patch)

- `APIKEY`: added `github_pat_[A-Za-z0-9_]{20,}`; `sk-` body minimum 16 → 10.
- `TOKEN`: added second rule `\beyJ[A-Za-z0-9_-]{6,}\.eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{4,}\b` (bare JWT).
- `SECRET`: added prose rule `(\b(?:password|passwd|pwd)\s+is\s+["']?(?=[^\s"',;.]*\d))([^\s"',;.]{6,})`
  — requires a 6+ char value that contains a digit, so `password is required` is untouched.
- `RRN`: 7th digit class `[1-8]` → `[1-9]` (0 still excluded on purpose).
- `CARD`: added Amex branch `3[47]\d{2}[-\s]?\d{6}[-\s]?\d{5}` (15 digits, 4-6-5, same Luhn check).
- `ACCOUNT` (new label, new checkbox `optBank` "계좌번호 (3-3-6)"): `(?<!\d)\d{3}-\d{3}-\d{6}(?!\d)`.
- `PHONE`: `+82` branch accepts `1[0-9]` (mobile), `2` (Seoul), `[3-6][1-5]` (Gyeonggi etc.).
- `IPV6`: IPv4-embedded branch first `(?:[0-9A-Fa-f]{0,4}:){2,7}(?:[0-9A-Fa-f]{0,4}:)?(?:OCTET\.){3}OCTET`
  (where `OCTET` is the same `25[0-5]|2[0-4]\d|1?\d?\d` group as the IP rule); validate now also accepts values containing `.`.
- UI: header/footer label `v0.1.2` → `v0.2`; RRN checkbox text `(1~8)` → `(1~9)`; new `계좌번호 (3-3-6)` checkbox.
- Unchanged: CSP meta tag, single inline script, zero network/storage APIs, consistent `[TYPE_N]` tokens,
  single-pass longest-first restore, click-to-exclude + `removeValueFromMap`, drag-to-add, `beforeunload`.

### 7.5 New cases added in v0.2 (14)

- Detection variants (4): `phone_plus82_landline_variants`, `card_amex_15_variants`,
  `password_in_prose_quoted`, `ipv4_mapped_ipv6_variants`.
- Benign false-positive guards (6): `benign_password_prose_required`, `benign_git_hashes`,
  `benign_versions_timestamps`, `benign_ip_like_math`, `benign_non_account_dash_groups`,
  `benign_sk_words`.
- New honest limitations (4): `card_amex_luhn_invalid`, `rrn_seventh_digit_zero`,
  `password_in_prose_no_digit`, `imei_15_digits`.

## 8. What the results mean (honest reading)

- **All 33 detection cases** in §3 were masked with consistent numbered tokens, left no
  `forbid=` fragment behind, and every one round-tripped through `runRestore()` back to the exact
  original text.
- **Structural guarantees are checked on the shipped file, not just claimed:** exact CSP meta tag,
  zero occurrences of `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`,
  `localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`, `http(s)://`, `eval(`,
  `import(` inside the inline script, and no `<link>/<iframe>/<img>/<video>/<audio>` resource tags.
- **9 of the 13 v0.1.2 misses are fixed; 4 stay documented as honest limitations** (§5, §7.2).
  The 4 kept ones are deliberate: Luhn-invalid card numbers are left alone to avoid flagging random
  16-digit numbers, and split keys, `【at】`-obfuscated emails, names and addresses have no
  reliable pattern. The 4 new limitation cases document the boundaries of the new rules (a prose
  password needs a digit; 15-digit non-Amex numbers are not cards; RRN 7th digit `0` stays out).
- **False positives on benign text: 0 / 10** (v0.1.2 was 0 / 4 on its smaller benign set; the 6 new
  benign cases pass on both rule sets). The trade-offs to know about: any `###-###-######` dash
  group is treated as an account number, `password is <word-with-digit>` in prose is masked, and
  dotted four-part numeric strings are treated as IPv4. Click the yellow highlight to exclude.
- **Mitigation is human-in-the-loop by design:** the highlight preview lets the reviewer click a
  false positive to exclude it (token removed from the restore map — `excluded_click` case) and
  drag-select a missed word to add it as a custom literal (`custom_words` case).
- **No real personal data or secret is in the test set or in the repository.**

## 9. Raw console output of `python3 tests/test_redaction.py`

```text
==============================================================================
GarimPan (가림판) redaction test suite — synthetic dummy data only
==============================================================================
index.html      : index.html  (27,400 bytes)
index.html SHA256: f129250fe14dda5907386b89a08310ef2e99d017ff5fa99f685751b04cfd66e8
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
  [PASS] version label v0.2 in header and footer
  [PASS] account-number opt-in checkbox present (optBank)

## 2. Regex rules extracted from buildRules() in index.html
  APIKEY  /\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{10,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|g.../g
  TOKEN   /Bearer\s+[A-Za-z0-9\-._~+/]+=*/g
  TOKEN   /\beyJ[A-Za-z0-9_-]{6,}\.eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{4,}\b/g
  SECRET  /((?:api[_-]?key|secret|token|password|passwd|pwd)\s*[:=]\s*["']?)([^\s"',;]{6,})/gi
  SECRET  /(\b(?:password|passwd|pwd)\s+is\s+["']?(?=[^\s"',;.]*\d))([^\s"',;.]{6,})/gi
  EMAIL   /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g
  RRN     /(?<!\d)\d{6}-?[1-9]\d{6}(?!\d)/g
  CARD    /(?<!\d)(?:(?:\d{4}[-\s]?){3}\d{4}|3[47]\d{2}[-\s]?\d{6}[-\s]?\d{5})(?!\d)/g
  BIZNO   /(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)/g
  ACCOUNT /(?<!\d)\d{3}-\d{3}-\d{6}(?!\d)/g
  PHONE   /(?<![0-9A-Za-z])(?:\+82[-\s]?(?:1[0-9]|2|[3-6][1-5])|01[016789]|02|0[3-6][1-5])[-\s]?\d{3,4}[.../g
  IP      /(?<!\d)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?!\d)/g
  IPV6    /(?<![0-9A-Fa-f:])(?:(?:[0-9A-Fa-f]{0,4}:){2,7}(?:[0-9A-Fa-f]{0,4}:)?(?:25[0-5]|2[0-4]\d|1?\d?.../g
  [PASS] 13 rules extracted and compiled with re.ASCII (JS-compatible \d \w \b)

## 3. Dummy sample cases
  [PASS] email_basic                      kind=detect     tokens=[EMAIL_1],[EMAIL_2]
  [PASS] email_consistency                kind=detect     tokens=[EMAIL_1],[EMAIL_1],[EMAIL_2]
  [PASS] phone_kr_mobile                  kind=detect     tokens=[PHONE_1],[PHONE_2],[PHONE_3]
  [PASS] phone_intl_plus82                kind=detect     tokens=[PHONE_1],[PHONE_2],[PHONE_3],[PHONE_4]
  [PASS] plus82_landline                  kind=detect     tokens=[PHONE_1]
  [PASS] phone_plus82_landline_variants   kind=detect     tokens=[PHONE_1],[PHONE_2],[PHONE_3]
  [PASS] phone_nohyphen                   kind=detect     tokens=[PHONE_1]
  [PASS] rrn_hyphen                       kind=detect     tokens=[RRN_1],[RRN_2]
  [PASS] rrn_nohyphen                     kind=detect     tokens=[RRN_1]
  [PASS] rrn_out_of_range                 kind=detect     tokens=[RRN_1]
  [PASS] card_luhn_valid                  kind=detect     tokens=[CARD_1],[CARD_2],[CARD_3]
  [PASS] card_amex_15                     kind=detect     tokens=[CARD_1]
  [PASS] card_amex_15_variants            kind=detect     tokens=[CARD_1],[CARD_2]
  [PASS] api_openai_style                 kind=detect     tokens=[APIKEY_1],[APIKEY_2],[APIKEY_3]
  [PASS] api_google_github_aws            kind=detect     tokens=[APIKEY_1],[APIKEY_2],[APIKEY_3]
  [PASS] github_fine_grained_pat          kind=detect     tokens=[APIKEY_1]
  [PASS] short_sk_key                     kind=detect     tokens=[APIKEY_1]
  [PASS] secret_kv_pairs                  kind=detect     tokens=[SECRET_1],[SECRET_2],[SECRET_3],[SECRET_4]
  [PASS] password_in_prose                kind=detect     tokens=[SECRET_1]
  [PASS] password_in_prose_quoted         kind=detect     tokens=[SECRET_1]
  [PASS] bearer_token                     kind=detect     tokens=[TOKEN_1]
  [PASS] jwt_without_bearer               kind=detect     tokens=[TOKEN_1]
  [PASS] ip_ipv4                          kind=detect     tokens=[IP_1],[IP_2],[IP_3],[IP_4]
  [PASS] ip_ipv6_compressed               kind=detect     tokens=[IPV6_1],[IPV6_2],[IPV6_3],[IPV6_4],[IPV6_5]
  [PASS] ipv4_mapped_ipv6                 kind=detect     tokens=[IPV6_1]
  [PASS] ipv4_mapped_ipv6_variants        kind=detect     tokens=[IPV6_1],[IPV6_2],[IPV6_3]
  [PASS] ip_many_ten                      kind=detect     tokens=[IP_1],[IP_2],[IP_3],[IP_4],[IP_5],[IP_6],[IP_7],[IP_8],[IP_9],[IP_10]
  [PASS] bizno_kr                         kind=detect     tokens=[BIZNO_1]
  [PASS] account_number_dash_groups       kind=detect     tokens=[ACCOUNT_1]
  [PASS] mixed_log                        kind=detect     tokens=[EMAIL_1],[IP_1],[PHONE_1],[CARD_1],[TOKEN_1],[APIKEY_1]
  [PASS] custom_words                     kind=detect     tokens=[CUSTOM_1],[CUSTOM_2],[CUSTOM_3],[CUSTOM_3]
  [PASS] excluded_click                   kind=detect     tokens=[EMAIL_2]
  [PASS] simple_mode                      kind=detect     tokens=****,****
  [PASS] benign_release_notes             kind=benign     tokens=-
  [PASS] benign_korean_ops_message        kind=benign     tokens=-
  [PASS] benign_math_identifiers          kind=benign     tokens=-
  [PASS] benign_url_paths                 kind=benign     tokens=-
  [PASS] benign_password_prose_required   kind=benign     tokens=-
  [PASS] benign_git_hashes                kind=benign     tokens=-
  [PASS] benign_versions_timestamps       kind=benign     tokens=-
  [PASS] benign_ip_like_math              kind=benign     tokens=-
  [PASS] benign_non_account_dash_groups   kind=benign     tokens=-
  [PASS] benign_sk_words                  kind=benign     tokens=-
  [PASS] card_luhn_invalid                kind=limitation tokens=-
  [PASS] card_amex_luhn_invalid           kind=limitation tokens=-
  [PASS] split_key_obfuscated             kind=limitation tokens=-
  [PASS] email_obfuscated                 kind=limitation tokens=-
  [PASS] unstructured_pii_name_address    kind=limitation tokens=-
  [PASS] rrn_seventh_digit_zero           kind=limitation tokens=-
  [PASS] password_in_prose_no_digit       kind=limitation tokens=-
  [PASS] imei_15_digits                   kind=limitation tokens=-

  cases: 51  pass: 51  fail: 0  (detect 33, benign 10, limitation 8)

## 4. Built-in restore robustness checks
  [PASS] [IP_1]..[IP_10] round-trip (longest token wins over prefix)
  [PASS] single-pass restore (restored token-like text is not expanded again)
  [PASS] restore with empty map is refused (no mapping in memory)
  [PASS] excluding a value removes its token from the restore map

==============================================================================
RESULT: PASS — 51/51 sample cases + static/robustness checks
==============================================================================
```

