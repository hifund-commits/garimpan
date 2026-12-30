# Security Policy

GarimPan (가림판) is a single-file, client-side local text redactor: one `index.html` runs
entirely in your browser's local memory, with a Content-Security-Policy that includes
`connect-src 'none'`. This page explains which versions receive security fixes and how to
report a security problem privately.

## Supported Versions

| Version | Supported |
|---|---|
| `v0.3.x` (current: `v0.3.2`) | Supported |
| `< v0.3.0` (v0.1.x, v0.2.x) | Not supported |

Only the latest `v0.3.x` release on `main` (currently **v0.3.2**, the single artifact
[`index.html`](index.html), also served at <https://hifund-commits.github.io/garimpan/>)
receives security fixes. Older versions are provided as-is and are not updated.

## Reporting a Vulnerability

**Please do not open a public GitHub issue for a security problem.** Report it privately by
email to **hello@ollalab.com**.

Please include:

- the affected version (for example, v0.3.2) and where you got it (live demo / GitHub Pages,
  the repository's `index.html`, or a copy);
- the browser and platform (name and version, e.g. "Chrome 131 on Windows 11" or "Safari on
  iOS 18");
- reproduction steps using **fake, synthetic samples only**;
- what happened (an unmasked value, a false positive, a CSP bypass, etc.) and, if you can,
  what you expected instead.

**Do not attach or paste real sensitive data** — real API keys, passwords, resident
registration numbers, card numbers, bank account numbers, customer emails, production logs,
and so on. Reproduce the issue with made-up values such as `sk-test-…`, `010-0000-0000` or
`900101-1234567`. If you noticed the issue with real data, describe only the shape of the
value (character pattern, length, surrounding context), never the value itself.

What to expect:

- **We aim to acknowledge reports as soon as possible.** No fixed turnaround time is
  guaranteed; GarimPan is an open-source project maintained by hifund-commits (Gopro AI Lab).
- We will confirm the report, ask for clarification if needed, and tell you whether it is
  accepted as a fix or documented as a known limitation.
- Once a fix is ready, it is published on `main` and noted in the version history of the
  README. Please agree with us before any public disclosure.

## Scope and Honest Limitations

### In scope

- Anything that makes the page send data over the network or store text or tokens (a CSP
  `connect-src 'none'` bypass, an unexpected external request, unexpected `localStorage`,
  cookie or IndexedDB use);
- script execution or injection through pasted text or the UI (for example, HTML/script in
  the masked result or the restore dialog not staying plain text);
- redaction or restore defects: a sensitive pattern that should be masked but is not (with
  the version and a synthetic sample), token collisions or corruption in restore, or the
  input text being altered in a way that leaks it into the output.

### Out of scope / not treated as vulnerabilities

- Patterns the current rules are documented not to detect — these are known limitations
  (see below and README §5, "Honest limitations and non-goals"). Reports about them are
  welcome as suggestions, but they are not security vulnerabilities.
- Anything that happens after the user copies the masked text into another service.
  GarimPan has no control over the AI chat, browser extensions, OS clipboard managers or
  other software downstream.
- Copying unmodified sensitive text into the masked result box without looking at it — the
  tool's design relies on the user reviewing the result before copying.

### Honest limitations

- GarimPan is a **practical local helper tool**: a single HTML file that runs in the
  browser's local memory (`CSP connect-src 'none'`, no network egress, no text storage). It
  is **not** a legal compliance guarantee, and it is **not** officially certified or audited
  against any data-protection framework such as the GDPR or LGPD. Using GarimPan does not by
  itself make a person or an organization meet any data-protection law or standard.
- Detection is **regex + validation based, with no NER model**. Names, company names, street
  addresses, free-form or unstructured formats, and ID numbers other than the Korean
  resident registration number (RRN) — such as passport numbers, business registration
  numbers or other countries' national IDs — are **not detected**. Values that fail the
  built-in validation (card numbers that fail the Luhn check, RRN-like numbers with an
  out-of-range date or gender digit `0`/`9`, hyphen-less account numbers without a bank name
  or account keyword on the same line) are also left untouched by design.
- Therefore, **always review the masked result with your own eyes before sharing it** — that
  human review step is part of the control.
- Only text pasted into the box is processed: there is no file input, no PDF/DOCX/XLSX/HWPX
  or image parsing, and no OCR.
- The page never transmits text and never stores text or tokens. The only stored value is the
  UI language code in `sessionStorage` (`garimpan.lang`). The token mapping exists only in
  page memory and is lost when the tab is closed or reloaded.
- Provided under the [MIT License](LICENSE), "as is", without warranty of any kind.

---

## 한국어 요약

- **지원 버전**: `v0.3.x`(현재 `v0.3.2`)만 보안 수정을 받습니다. `v0.3.0` 미만(v0.1.x, v0.2.x)은
  지원하지 않습니다.
- **취약점 제보**: 공개 이슈를 열지 마시고 **hello@ollalab.com** 으로 비공개 제보해 주세요.
  문제가 된 버전과 브라우저, **가짜 샘플로 만든 재현 방법**을 적어 주시고, **실제 민감정보
  (실제 API 키·비밀번호·주민등록번호·카드번호·계좌번호·고객 이메일·운영 로그 등)는 첨부하지
  마세요.** 가능한 한 빠른 시일 안에 확인하겠습니다(확정된 응답 기한을 보장하지는 않습니다).
- **범위와 한계**: 가림판은 단일 HTML 파일(`CSP connect-src 'none'`)로 브라우저 로컬
  메모리에서만 동작하는 **실용적인 로컬 보조 도구**이며, 법적 준수 보증이나 공식 인증이
  아닙니다. 정규식+검증 기반(NER 모델 없음)이라 이름·주소·비정형 형식과 한국 주민등록번호
  외의 신분번호(여권번호·사업자등록번호 등)는 탐지하지 못합니다. 공유 전에 반드시 마스킹
  결과를 눈으로 최종 확인해 주세요.
