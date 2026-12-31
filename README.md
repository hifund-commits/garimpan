# 🔒 가림판 (GarimPan) v0.3.2

[![첫선 Verified Debut](https://cheotseon.com/expo/verified/entry-my5gmyec-d5a2f.svg)](https://cheotseon.com/expo/cert/CS-R1-E1254)

> 🌐 **English README (Drawerrr AI data leakage safety challenge submission): [README_EN.md](README_EN.md)**

**Local Text Redactor — AI에 올리기 전, 내 PC 브라우저에서만 민감정보를 일관 토큰으로 가리고 복원하는 초단순 단일 HTML 도구**

**한 줄 정의 (KO)** — ChatGPT·Claude·Gemini 같은 외부 AI에 로그·설정·문서·계좌·주문 문구를 붙여넣기 전에, API 키·IP·이메일·전화번호·주민번호·카드번호·계좌번호·주문·접수번호를 **내 PC의 브라우저 메모리 안에서만** `[IP_1]`, `[EMAIL_1]`, `[ACCT_1]`, `[ORDER_1]` 같은 일관 토큰으로 가려 주고, AI가 돌려준 답변에 섞인 토큰을 원문으로 다시 복원해 주는 **단일 HTML 파일** 도구입니다.

**One-liner (EN)** — GarimPan is a single-file HTML redactor that masks sensitive values (API keys, IPs, emails, phone numbers, RRNs, card numbers, bank account numbers, order/receipt IDs) into consistent tokens entirely inside your browser before you paste text into an external AI, then restores those tokens in the AI's reply. Zero network requests, zero storage, zero dependencies.

👉 **라이브 데모 (Live demo): <https://hifund-commits.github.io/garimpan/>** — GitHub Pages가 이 저장소의 `index.html`과 바이트까지 같은 파일(79,153 B)을 제공합니다.

> `index.html` 한 파일만 내려받아 더블클릭해도 바로 동작합니다. 설치·서버·로그인 없음.

| | |
|---|---|
| **프로젝트** | 가림판 (GarimPan, "가려 주는 판") — **v0.3.2** Local Text Redactor |
| **제작 (제출명)** | Gopro AI Lab |
| **라이브 데모** | <https://hifund-commits.github.io/garimpan/> |
| **저장소** | <https://github.com/hifund-commits/garimpan> |
| **단일 산출물** | [`index.html`](index.html) — **79,153 바이트**, SHA-256 `623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8`, 의존성 0 · 빌드 단계 0 |
| **버전 커밋** | `main` `1d4ca6d` — `feat: GarimPan v0.3.2 - 9 languages (KO/EN/ES/ZH/JA/AR RTL/FR/PT/VI) + RTL Arabic UI` |
| **검증** | **648/648 PASS** — 정적 90 + QuickJS 런타임 44 + 헤드리스 Chromium 514 (§테스트) |
| **라이선스** | [MIT](LICENSE) © 2026 hifund-commits |
| **챌린지** | [Drawerrr — AI data leakage safety challenge](https://www.drawerrr.com/challenge/ai-privacy-and-data-governance/data-leakage-and-privacy-protection) |
| **위협 분류** | OWASP **LLM02:2025 — Sensitive Information Disclosure** |

> **저장소 자산 안내.** `assets/garimpan-logo.png`는 1024×1024 로고입니다. `assets/garimpan-demo-ui.png`는 **이전 v0.2 UI의 스크린샷**(2026-12-28 Product Hunt용 자산)입니다 — v0.3.2는 아래 "화면과 흐름"에 적은 D안 + 9개 언어 화면이지 그 화면이 아닙니다.

---

## Drawerrr 5대 심사 기준 매핑

| 심사 기준 | 배점 | 가림판이 대응하는 방식 | 근거 |
|---|---|---|---|
| **Safety effectiveness** (안전 효과) | 35% | 모델에 닿기 **전에** 가리고, 페이지가 구조적으로 전송·저장을 못 합니다: CSP `connect-src 'none'`(+ `default-src 'none'`), 외부 API·원격 측정·`localStorage`·쿠키 0건(세션 `sessionStorage`에는 UI 언어 코드 하나만), 브라우저 메모리 전용, **토글 가능한 가림 규칙 8종**(`KEY`, `EMAIL`, 날짜+성별 검증 `RRN`, Luhn 검증 `CARD`, 하이픈 8종 + 문맥 기반 무하이픈 `ACCT`, `PHONE`, `IP`/`IPV6`, `ORDER`), **1회 패스 복원**(연쇄 치환 없음) | 아래 "핵심 원칙", "탐지 항목"; 정적 90·런타임 44·브라우저 514 |
| **Testing and robustness** (테스트·견고성) | 25% | **648/648 PASS** — 정적 90 + 배포된 인라인 스크립트를 QuickJS 가짜 DOM에서 그대로 실행한 런타임 44 + 헤드리스 Chromium(Playwright) 514(9개 언어 × 데스크톱·모바일, 아랍어 RTL 레이아웃 포함); v0.3.2는 9개 언어 UI를 더하면서 가림 엔진(정규식 15개)과 복원 로직을 v0.3.1과 바이트 동일하게 유지; v0.3 실사용 테스트에서 드러난 현실적 미탐(은행 앱에서 복사한 하이픈 없는 계좌번호)을 v0.3.1에서 수정; 금액(`…원`)·버전 `v1.2.3.4`·날짜 `2026-12-29`·`010`과 `ACCT`/`ORDER` 우선순위 같은 오탐 가드; XSS·CSP 테스트; 정직한 한계 목록 | 아래 "테스트와 검증"(특히 "저장소에 커밋된 것 vs 로컬에서만 돌린 것"), "정직한 한계" |
| **Real-world relevance** (실무 관련성) | 20% | **프롬프트 이전**에서 유출을 막음 — 로그·티켓·은행 문구·주문 문구를 외부 AI에 붙여넣는 일상 사례; 설치·계정 없이 오프라인 동작; UI 9개 언어(한국어·English·Español·中文(简体)·日本語·العربية(RTL)·Français·Português·Tiếng Việt); 한국 형식(주민번호, `+82` 번호, 국내 계좌 8종, `001-A12345678` 꼴 주문번호, 국내 은행명, `주문번호`·`접수번호`·`예약번호`·`운송장` 키워드); GitHub Pages 라이브 데모 | "탐지 항목", "화면과 흐름", <https://hifund-commits.github.io/garimpan/> |
| **Reproducibility and reuse** (재현·재사용) | 15% | MIT 라이선스의 자기완결 HTML 1개(79,153 B, 위 SHA-256), 빌드 단계 0 · 의존성 0; 합성 더미 테스트와 표준 라이브러리만 쓰는 실행기는 `tests/`에 있음 — **그 스위트는 v0.2용**(커밋 `23a06b0`); v0.3.2의 648/648 하네스(정적 90 + QuickJS 44 + 브라우저 514)는 로컬에서 돌렸고 **아직 커밋하지 않음**(무엇이 어디에 있는지 아래 표에 정확히 적음); 모든 규칙이 `buildRules()` 함수 하나에 있음 | 아래 "저장소에 커밋된 것 vs 로컬에서만 돌린 것", "재현 방법" |
| **Clarity of communication** (설명의 명확성) | 5% | 한·영 문서(앱 UI는 9개 언어); 위협 경계를 명시(클라이언트 측 프롬프트 이전 안전장치이지, "100% 완전 비식별" 보장이 아님); 원문 그대로 남는 줄을 그대로 적은 정직한 한계 절; 저장소에 실제로 있는 자산 파일만 정확한 캡션으로 링크 | "정직한 한계 고지", "저장소 구성" |

**한눈에:** HTML 1개 · 79,153 B · SHA-256 `623db271…eaccd8` · 인라인 스크립트 1개 · 외부 요청 0건 · 토글 8종(기본 모두 ON) · 토큰 라벨 9종(`KEY`, `EMAIL`, `PHONE`, `RRN`, `CARD`, `ACCT`, `ORDER`, `IP`, `IPV6`) · 9개 언어 UI(아랍어 RTL 포함) · 648/648 PASS.

---

## ✨ 핵심 원칙 — 서버 전송 0건 · 내용 저장 0건

위협 모델: *사용자가 곧 사적인 텍스트를 제3자 AI 채팅에 붙여넣으려는 순간*. 가림판은 그 붙여넣기 앞에 두는 **클라이언트 측 DLP 단계**입니다 — 텍스트를 받아 가는 서버가 없고, 전송하지 않으며, 저장하지 않습니다.

| 항목 | `index.html`(v0.3.2)에서 강제하는 방식 |
|---|---|
| **외부 전송 0건** | `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; connect-src 'none';">` — `connect-src 'none'`이 `fetch`/XHR/WebSocket/`sendBeacon`/EventSource를 브라우저 수준에서 차단하고, `default-src 'none'`이 나머지 요청을 막습니다. `<form>`·`<link>`·`<img>`·`<iframe>`·외부 `<script>` 없음. CSS/SVG의 `url()`은 내부 그라데이션 `#gpShieldGrad` 하나뿐 |
| **내용 저장 0개** | `localStorage` · Cookie · IndexedDB 사용 안 함. v0.3.2가 `sessionStorage`에 쓰는 것은 UI 언어 코드 하나(`garimpan.lang`, 사용자가 언어 버튼을 누를 때만 · try/catch로 저장이 막혀도 동작)뿐이고 텍스트·토큰은 저장하지 않습니다. 상태는 페이지 메모리 안의 `Map` 2개(`valueToToken`, `tokenToValue`), 라벨별 카운터 객체, 화면에 있는 현재 텍스트뿐이고 탭을 닫으면 사라집니다 |
| **코드에 네트워크·저장 API 0건** | 인라인 스크립트에 `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, `localStorage`, `indexedDB`, `document.cookie`, `eval(`, `import(`, `innerHTML`, `http://`, `https://`가 0회. `sessionStorage`는 `getItem`/`setItem` 2곳뿐이고 둘 다 try/catch 안에서 언어 코드만 다룹니다 — 정적 검사로 확인 |
| **텍스트로만 그리기** | 가려진 결과와 복원 결과는 `createTextNode` / `textContent`로만 만듭니다(`innerHTML` 없음). 입력에 섞인 HTML·스크립트도 글자 그대로 남습니다(런타임 T12·T13) |
| **외부 의존성 0개** | 인라인 `<style>` 1개와 인라인 `<script>` 1개뿐. CDN·외부 폰트·라이브러리·이미지·광고·분석 도구 없음. 79,153바이트 HTML 1개 + GitHub Pages용 빈 `.nojekyll`이 전부 |
| **클립보드도 로컬만** | 복사는 숨은 `<textarea>` + `document.execCommand("copy")`를 먼저 시도(앱 내 웹뷰 대응), 막히면 `navigator.clipboard.writeText` 폴백. 둘 다 로컬 브라우저 API이고, 복사가 막히면 조용히 실패하지 않고 안내 문구를 띄웁니다 |
| **복원도 로컬만** | `원문 복원` 모달은 토큰을 정규식 하나(가장 긴 토큰 우선 정렬)로 `text.replace()` **한 번**에 바꿉니다. 복원된 텍스트는 그 모달에만 보이고 어디에도 보내지 않습니다. 모달을 닫으면 복원 입력칸을 비웁니다 |
| **치환표 수명** | 치환표는 입력칸의 내용이 바뀔 때마다 그 텍스트로부터 다시 만들어지며 어디에도 저장되지 않습니다. 입력을 지우거나 탭을 닫으면 사라집니다 |

> **직접 확인하는 법**: [라이브 데모](https://hifund-commits.github.io/garimpan/)에서 `F12` → **Network** 탭을 연 상태로 텍스트를 붙여넣어 보세요. 외부 요청은 0건입니다(라이브 확인에서 `performance.getEntriesByType('resource')`도 0건). 터미널에서는 `curl -sL https://hifund-commits.github.io/garimpan/ | sha256sum`이 위 SHA-256과 같은지로 배포본을 대조할 수 있습니다.

*이 "안전 효과"가 덮지 않는 것:* 가려진 텍스트를 AI 채팅에 붙여넣은 뒤에는 가림판이 개입하지 못하며, 정규식 탐지는 100%가 아니어서 사용자가 결과를 한 번 눈으로 확인하고 복사해야 합니다(아래 "정직한 한계 고지").

---

## 🧩 탐지 항목 — v0.3.2 실제 동작 (배포 코드 기준)

설정 드롭다운의 8개 항목은 각각 토글이며 **기본 모두 켜짐**입니다. 하나를 끄면 그 규칙이 빠지고 결과가 즉시 다시 계산됩니다. 아래 표는 [`index.html`](index.html)의 `buildRules()`가 내보내는 내용 그대로입니다(정규식 리터럴 15개).

| 설정 항목 | 토큰 라벨 | 잡는 것 | 검증·가드 |
|---|---|---|---|
| **IP 주소** | `[IP_n]`, `[IPV6_n]` | IPv4 점 표기(옥텟 0–255); IPv6 전체 8그룹·`::` 축약·IPv4 내장(`::ffff:192.0.2.1`, `::192.0.2.5`, `64:ff9b::192.0.2.33`) | IPv4는 앞에 글자·숫자·점이 없을 때만(`v1.2.3.4`, `V1.2.3.4`, `.1.2.3.4`는 미탐); IPv6는 `.` 포함 / `::` 포함 / 정확히 8그룹일 때만 |
| **이메일** | `[EMAIL_n]` | ASCII 이메일 주소 | — |
| **전화번호** | `[PHONE_n]` | 국내 휴대폰 `01[016789]`, 서울 `02`, 지역번호 `0[3-6][1-5]`; `+82` 휴대폰(`+82-10…`, `+82 10…`)·`+82` 유선(`+82-2-…`, `+82-31-…`) | 구분자는 `-` 또는 공백 하나(선택); 앞에 글자·숫자가 붙어 있거나 뒤에 숫자가 이어지면 미탐 |
| **API 키** | `[KEY_n]` | 규칙 5개: **(a)** 제공자 키 — `sk-…`/`sk-proj-…`/`sk-ant-…`(10자 이상), `AIza…`, `ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_…`, `github_pat_…`, `xoxb-`/`xoxa-`/`xoxp-`/`xoxr-`/`xoxs-…`, `AKIA…`; **(b)** `Bearer …`; **(c)** 맨 JWT `eyJ….eyJ….sig`; **(d)** `api_key=…`, `secret=…`, `token=…`, `password=…` 등 — **값만** 가림(6자 이상, 공백·따옴표·쉼표·세미콜론·`&`에서 끊김); **(e)** 산문 `password is <값>`은 값이 6자 이상이면서 **숫자를 포함**할 때만 | `password is required` 미탐; `?token=abc&next=123` 미탐(짧음); `?token=abc123def456&next=123` → `?token=[KEY_1]&next=123` |
| **주민번호** | `[RRN_n]` | 13자리 주민번호형 숫자(하이픈 선택) | `validRrn`: 월 01–12, 그 달의 유효한 일(윤년 2월 29일 허용), 7번째 자리(성별) **1–8**. 타임스탬프, 주문번호, `900132-…`, `900230-…`, 성별 `0`/`9`는 미탐 |
| **카드번호** | `[CARD_n]` | 16자리 4-4-4-4(구분자 `-`, 공백, 없음)와 15자리 Amex(`34`/`37`, 4-6-5, 구분자 선택) | `luhnCheck`(13–19자리); Luhn 실패 문자열은 설계상 가리지 않음 |
| **계좌번호** | `[ACCT_n]` | **(1)** 하이픈 포함 8종: `3-4-7`, `4-3-6`, `6-2-6`, `3-6-3`, `3-2-7`, `3-2-6`, `4-2-6`, `3-3-6`; **(2)** **하이픈 없는 10~14자리** — 같은 줄 앞에 은행명·계좌 키워드가 있을 때만: 하나은행/하나, 신한은행/신한, KB국민은행/KB국민/국민은행/국민, 우리은행/우리, NH농협/농협은행/농협/NH, IBK기업은행/IBK기업/기업은행/IBK/기업, 카카오뱅크, 토스뱅크, 케이뱅크, SC제일은행/SC제일, 씨티은행/씨티, 대구, 부산, 경남, 광주, 전북, 제주, 수협, 새마을금고/새마을, 신협, 우체국, 산업은행/산업, KDB, 계좌번호/계좌/입금/송금/이체/예금주, `account` / `account no.` / `account number` / `account#` / `acct` | 문맥 단어는 **남기고** 숫자만 토큰(`신한은행 [ACCT_1]`, `계좌번호: [ACCT_1]`); 같은 줄 중복 은행명 허용(`하나은행 하나은행 12345678901234`); 숫자 뒤에 `원`이 오면 미탐(`총 매출 1234567890 원`, `우리 1000000000원`); 9자리·15자리 이상은 미탐 |
| **주문·접수번호** | `[ORDER_n]` | **(1)** `\d{3}-[A-Za-z]\d{7,10}` 예: `001-A12345678`; **(2)** 키워드 뒤 코드: 주문번호, 접수번호, 예약번호, 운송장번호, 송장번호, 운송장, `order` / `order no.` / `order number` / `order #` / `order id`(+ 선택 은/는/가/를) 뒤 `[A-Za-z0-9-]{6,}` 코드 — 숫자를 포함하고 영숫자로 시작·끝나야 함 | PHONE/RRN/CARD/KEY/EMAIL **뒤에** 평가되어 `예약번호 010-1234-5678` → `예약번호 [PHONE_1]`; 버전·날짜·개발 코드 미탐(`v1.2.3.4`, `2026-12-29`, `err-001`, `v0.3.1`, `build 20261229`) |

v0.3.1에서 새로 넣거나 바꾼 정규식 4개(`index.html` 원문 그대로이며 v0.3.2에서도 바이트 동일 — 둘째 줄의 긴 은행명 목록은 `…`로 줄임):

```js
// ACCT (1) — 하이픈 포함 8종
/(?<!\d)(?:\d{3}-\d{4}-\d{7}|\d{4}-\d{3}-\d{6}|\d{6}-\d{2}-\d{6}|\d{3}-\d{6}-\d{3}|\d{3}-\d{2}-\d{7}|\d{3}-\d{2}-\d{6}|\d{4}-\d{2}-\d{6}|\d{3}-\d{3}-\d{6})(?!\d)/g

// ACCT (2) — 은행명·키워드 문맥의 하이픈 없는 10~14자리 (groupReplace: 2번 그룹 숫자만 토큰)
/((?:하나은행|하나|신한은행|신한|…|계좌번호|계좌|입금|송금|이체|예금주|account(?:[ \t]*(?:no\.?|number|#))?|acct)[ \t\u00a0:：=]*(?:은|는|로|으로)?[ \t\u00a0:：=]*)+(\d{10,14})(?!\d)(?!\s*원)/gi

// ORDER (1) — 숫자 3자리-영문 1자리-숫자 7~10자리 (예: 001-A12345678)
/(?<![0-9A-Za-z])\d{3}-[A-Za-z]\d{7,10}(?![0-9A-Za-z])/g

// ORDER (2) — 키워드 뒤 코드, 6자 이상, 숫자 포함 (validate 콜백)
/(?<![A-Za-z0-9])((?:주문번호|접수번호|예약번호|운송장번호|송장번호|운송장|order(?:[ \t]*(?:no\.?|number|#|id))?)[ \t\u00a0:：=#]*(?:은|는|가|를)?[ \t\u00a0:：=#]*)([A-Za-z0-9-]{6,})/gi
```

**겹칠 때 우선순위** (`collectSpans()` 그대로): 활성 규칙의 모든 매치를 모아 시작 위치 오름차순, 같은 시작이면 긴 것 먼저로 정렬하고 겹치는 것을 버립니다. 시작·길이가 같으면 `buildRules()`에서 먼저 나온 규칙이 이깁니다(규칙 순서: KEY → EMAIL → RRN → CARD → ACCT → PHONE → ORDER → IP → IPV6). 그룹 치환 규칙(`key=value`, 무하이픈 ACCT, 키워드 ORDER)은 캡처한 값만 토큰으로 바꾸고 키워드는 남깁니다.

**일관 토큰·실시간 재계산.** 매핑 키는 `라벨 + "::" + 원문 값`이라 같은 값은 항상 같은 토큰, 다른 값은 라벨별 다음 번호를 받습니다: `A 10.0.0.1 B 10.0.0.1 C 10.0.0.2` → `A [IP_1] B [IP_1] C [IP_2]`. 입력이나 토글이 바뀔 때마다 결과를 다시 계산하므로 번호는 지금 입력칸에 있는 텍스트의 첫 등장 순서를 따르고, 배지에는 서로 다른 가려진 항목 수가 나옵니다("N개 항목 자동 가림 ↓").

**1회 패스 복원.** `원문 복원` 모달에 AI 답변을 붙여넣으면 현재 토큰 전체를 가장 긴 것부터 정렬한 하나의 정규식으로 `text.replace()` **한 번**에 바꿉니다 — `[IP_10]`이 `[IP_1]`보다 먼저 맞고, 복원된 값이 다시 토큰처럼 생겼어도 연쇄 치환하지 않습니다(T11). 치환표에 없는 토큰은 그대로 둡니다. 치환표가 비어 있으면(입력이 비었거나 탭을 새로 열었을 때) 추측하지 않고 안내 문구를 띄웁니다. 모달을 닫으면 복원 입력칸을 비웁니다.

---

## 🎨 화면과 흐름 (v0.3.2 — D안 + 9개 언어)

핵심 동작 2개, 접히는 설정 패널, 큰 복사 버튼만 남긴 작은 화면입니다.

- **헤더** — 방패 로고, "가림판", 초록색 "100% 로컬 · 업로드 0" 배지, **설정** 버튼(드롭다운).
- **설정 드롭다운** — **언어 9개 버튼**(3×3 그리드: 한국어, English, Español, 中文(简体), 日本語, العربية, Français, Português, Tiếng Việt)와 **토글 8개**(IP 주소, 이메일, 전화번호, API 키, 주민번호, 카드번호, 계좌번호, 주문·접수번호). 각 항목 옆에 토큰 알약(`[IP_1]` … `[ORDER_1]`)이 붙습니다. 토글을 바꾸면 결과가 즉시 다시 계산됩니다. 언어를 고르면 화면 문구·`<html lang>`·`dir`가 즉시 바뀌고(아랍어만 `rtl`), 선택은 `sessionStorage`의 `garimpan.lang`에만 기억됩니다. 언어를 바꿔도 가림 엔진과 토큰은 그대로입니다. 첫 방문에는 `navigator.language`로 언어를 자동 감지하며(모르는 언어는 한국어), 자동 감지 결과는 저장하지 않습니다.
- **아랍어 RTL** — 아랍어를 고르면 `dir="rtl"`이 되고 설정 패널 위치·여백이 반전됩니다. 글자 자간을 없애 아랍 문자 연결을 유지하고, 토큰 알약은 `unicode-bidi: isolate`로 `[IP_1]` 순서를 지킵니다.
- **① 텍스트 붙여넣기** — 큰 입력칸 하나. 글자가 있을 때만 "전체 지우기" 버튼이 나타나 입력·결과·배지·복사 상태·치환표를 모두 지우고 입력칸에 포커스를 돌려줍니다.
- **배지** — 결과 위에 "N개 항목 자동 가림 ↓"(입력이 비면 숨김).
- **② 안전한 결과** — 가려진 텍스트가 실시간으로 나오고, 토큰은 색이 있는 파스텔 알약(`[IP_1]`, `[EMAIL_1]`, `[KEY_1]`, `[PHONE_1]`, `[RRN_1]`, `[CARD_1]`, `[ACCT_1]`, `[ORDER_1]`, `[IPV6_1]`)으로 그려집니다.
- **큰 복사 버튼** — "안전한 텍스트 복사": 가려진 텍스트를 복사하고 1.8초간 "복사됨! ✓"를 보여 줍니다. 복사가 막히면 3초간 "복사가 막혔어요 · 길게 눌러 복사".
- **보조 링크 2개** — "가짜 샘플로 테스트"(IP·이메일·전화·API 키·카드·계좌·주문번호 7항목 합성 샘플), "원문 복원"(모달 열기).
- **원문 복원 모달** — "현재 치환표 N건", AI 답변 입력칸, 복원된 결과("내 화면 전용"), "복원 결과 복사", 닫기. Esc·✕·배경 클릭으로 닫히고 닫으면 복원 입력칸을 비웁니다.
- **모바일** — 동작 영역이 `env(safe-area-inset-bottom)` 패딩의 고정 하단 바, 복사 버튼 100% 폭, 전체 지우기 버튼 터치 높이 44px.
- **접근성** — `aria-live` 상태 알림, `role="dialog"`/`aria-expanded`, 포커스 복귀, `prefers-reduced-motion` 존중, 결과는 텍스트 노드로만 렌더링.

**사용법:** [라이브 데모](https://hifund-commits.github.io/garimpan/)를 열거나 `index.html`을 두 번 클릭 → 텍스트 붙여넣기 → 결과 확인 → 복사 버튼 → AI에 붙여넣기 → AI 답변을 "원문 복원"에 붙여넣기 → 복원 결과 복사.

**v0.3.2에 없는 것** (이전 v0.2 빌드에는 있었거나 아직 만들지 않은 것 — 오해가 없도록 그대로 적습니다):

- 파일 선택·끌어다 놓기 없음(붙여넣기가 유일한 입력. PDF·DOCX·XLSX·PPTX·HWPX·이미지·스캔 파싱, OCR 없음);
- "추가로 가릴 단어" 입력칸, 드래그 즉시 추가 없음;
- 노란 하이라이트 클릭 제외/복구 없음(결과는 토큰 알약이 붙은 텍스트 영역);
- 되돌릴 수 없는 `****` 모드 없음, `.txt` 저장 없음, 닫기 전 `beforeunload` 경고 없음;
- 사업자번호 규칙 없음(`123-45-67890`은 원문 그대로).

v0.2 산출물은 git 이력(커밋 `23a06b0`)에 남아 있습니다.

---

## 🧪 테스트와 검증

### 1) 배포된 `index.html`(v0.3.2, SHA-256 `623db271…eaccd8`) 결과

**648 / 648 PASS** — 정적 90 + QuickJS 런타임 44 + 헤드리스 Chromium(Playwright) 514. `main`(`1d4ca6d`)과 GitHub Pages에 있는 바로 그 바이트로 2026-12-29 확인했습니다.

| 층 | 수 | 다루는 범위 |
|---|---|---|
| **정적 검사** (HTML 텍스트) | 90 | 산출물 존재·크기 79,153 B·SHA-256; CSP 메타 태그가 사양과 정확히 일치하고 1개·`connect-src 'none'` 유지; 인라인 `<script>` 1개·외부 script 없음; 외부 요청·영구 저장 API 0건(`http`, `src`, `<link`, `fetch`, `localStorage`, `cookie`, `eval` …); `sessionStorage`는 `getItem`/`setItem` 2곳뿐이고 둘 다 try/catch, 저장은 사용자가 언어 버튼을 눌렀을 때만·키는 `garimpan.lang` 하나·언어 코드만 저장; CSS/SVG `url()`은 내부 그라데이션 `#gpShieldGrad` 하나뿐; 렌더링은 `textContent`/`createTextNode`만(`innerHTML` 없음); 푸터·`I18N`에 `v0.3.2`, 구버전 `v0.3.1`·단독 `v0.3` 표기 0건; `<title>` `가림판 (GarimPan)` 유지; HTML id 63개 중복 0·JS가 참조하는 id 전부 존재; 언어 버튼 9개(`#langKo`…`#langVi`)·`#langGroup`·초기 `aria-pressed` ko만 true·3열 그리드·한 줄 유지; `<html lang="ko" dir="ltr">`; RTL CSS(`html[dir="rtl"]` letter-spacing 0, 설정 패널 `left: 0`·`right: auto` 반전, 토큰 알약 `unicode-bidi: isolate`, `padding-inline`); 아랍어 글꼴 폴백(Noto Sans Arabic·Geeza Pro·Tahoma); `setLang`이 lang·dir 설정(ar만 rtl)·`detectLang()` 저장값→`navigator.language`→ko 폴백; 요소·스타일 존재(`#clearBtn`, `#restoreModal`, `#restoreInput`, `#restoreOutput`, `#restoreCopyBtn`, `#restoreLink`, `#optCard`, `#optAcct`, `#optOrder`, `#catOrderLabel`, `#langGroup`, `#verChip`, `.tok-card`, `.tok-acct`, `.tok-order`, `.clear-btn`, `.modal-backdrop`, `.restore-out`, `.ver-chip`); 모바일 하단 바 fixed/sticky + `safe-area-inset-bottom`·복사 버튼 100% 폭·지우기 44px·설정 패널 스크롤; 정규식 리터럴 15개·마스킹 엔진(`luhnCheck`·`validRrn`·`buildRules`·`collectSpans`)·복원 로직(`escapeRegExp`·`renderRestore`)·토큰 렌더링(`getToken`·`render`·`writeClipboard`)이 **v0.3.1과 바이트 동일**; I18N 9개 언어(ko,en,es,zh,ja,ar,fr,pt,vi) 키 세트 동일(43키)·빈 값/undefined 0·비한국어 8개 언어 한국어 잔존 0·9개 언어 docTitle·footMeta 모두 v0.3.2·`count`/`restoreCount` 9개 언어 반환·`footHonest` 9개 언어 정규식 한계 문구·과장 문구 0·가짜 샘플 9개 언어 모두 가짜 값 7종·placeholder 9개 언어 8개 항목 안내·핵심 키 10종이 9개 언어에서 서로 다르게 번역; 실제 민감값 0건(가짜 값만) |
| **런타임 테스트** (QuickJS 가짜 DOM) | 44 | v0.3.1 회귀 **T01–T27**(초기 상태, 샘플 7항목, 전체 지우기, 카드 Luhn, 계좌 3-3-6, 주민번호 검증, IP 경계, API 키 `&` 경계, 설정 드롭다운 8토글, 원문 복원 모달, 단일 패스 복원, XSS 텍스트 노드, 한/영 전환, 복사 3경로 `execCommand`→`navigator.clipboard`→오류, 오탐 0 문장, v0.3 정규식 계승, 실시간 입력·토큰 일관성, 문맥 계좌 T23·하이픈 계좌 8종 T24·ORDER T25·13토큰 왕복 T26·ORDER OFF 6항목 T27) + **T28** 언어 버튼 9개 상태·`#verChip` v0.3.2 + **T29 ×8** en·es·zh·ja·ar(RTL)·fr·pt·vi 각각 전환→UI→샘플 7토큰 가림→원문 복원 100% 왕복 + **T37** 언어를 바꿔도 가림 엔진·토큰 동일 + **T38** 9개 언어 왕복 오류 0·ko 복귀 시 초기 문구 복원 + 세션 저장 6건(저장된 `vi` 로드, ar·ja 클릭 시 lang/dir, 저장 키는 `garimpan.lang` 하나, `navigator.language` 자동 감지 8건 pt-BR→pt·ar-EG→ar/rtl·zh-TW→zh·ja→ja·es-419→es·fr-CA→fr·vi-VN→vi·de-DE→ko, 잘못된 저장값 무시, `sessionStorage`가 throw해도 정상, 자동 감지는 저장 안 함, 기본값을 선택으로 저장 안 함) |
| **브라우저 테스트** (헤드리스 Chromium, Playwright) | 514 | 9개 언어 × 데스크톱 1280×900 · 모바일 390×844 실제 클릭 흐름: `lang`/`dir`(ar는 rtl), 제목·`#verChip` v0.3.2, 샘플 7토큰 가림·원문 복원 100% 왕복, 가로 오버플로 0, 패널이 뷰포트 안, 언어 버튼 3×3 잘림 0, RTL 앵커·브랜드 위치·letter-spacing, 콘솔 오류 0, 외부 요청 0(문서 1건뿐), `sessionStorage` `{garimpan.lang}` 하나뿐, 새로고침 후 언어 유지, 첫 로드 locale 감지(ko/en/ar/pt), ja 복사 피드백·원복, ar 토글 OFF count(6)·전체 지우기 |

환경: Python 표준 라이브러리 + QuickJS + Playwright(Chromium headless). QuickJS 하네스는 `index.html`의 **실제 인라인 `<script>`를 수정 없이** 실행하며, HTML의 요소 id 63개로 만든 작은 가짜 DOM(`value`/`checked`/`textContent`, 최소 `classList`·속성·이벤트·타이머 스텁)을 씁니다. 브라우저 하네스는 실제 Chromium에서 9개 언어 화면을 열어 클릭·레이아웃·RTL을 측정합니다. 두 하네스 모두 네트워크를 쓰지 않습니다.

*실제 브라우저.* 커밋 `1d4ca6d`의 파일을 헤드리스 Chromium(Playwright)으로 열어 514/514 검사를 통과했습니다: 아랍어 `dir=rtl`에서 설정 패널 좌측 앵커·브랜드 우측·토큰 `[IP_1]` 순서 정상, 9개 언어 모두 데스크톱·모바일 가로 오버플로 0, 콘솔 오류 0, 외부 요청 0. 미리보기 스크린샷 29장은 저장소 밖(`downloads/garimpan-v032-previews/`)에 보관했습니다 — `garimpan-v032-{ko,en,es,zh,ja,ar,fr,pt,vi}-{desktop,mobile}.png`(18장), 설정 패널 `…-{ko,en,ar,vi}-{desktop,mobile}-settings.png`(8장), `ar-mobile-restore`·`vi-desktop-restore`·`ar-firstload-mobile`. 샌드박스 Chromium에는 Noto Sans Arabic이 없어 스크린샷의 아랍어가 FreeSerif 폴백으로 그려졌고, 실제 기기에서는 시스템 아랍어 글꼴을 씁니다.

### 2) 실사용 테스트에서 나온 현실적 미탐 — v0.3.1에서 수정

2026-12-28 첫 외부 테스터가 v0.3을 실제 업무에 써 보고, **국내 은행 앱에서 복사한 계좌번호에는 하이픈이 없다**는 점을 찾았습니다 — v0.3의 ACCT 규칙은 하이픈 있는 `3-3-6`만 맞혀 `하나은행 12345678901234`가 그대로 통과했습니다. v0.3.1(커밋 `cf56178`)은 문맥 기반 무하이픈 규칙과 하이픈 형식 8종, 새 `ORDER` 토글을 넣고 T23–T27로 그 사례를 고정했습니다.

| 입력 | 결과 (토글 ON) |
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

### 3) 오탐 가드 (선택 테스트, 모두 PASS)

| 입력 | 결과 | 이유 |
|---|---|---|
| `총 매출 1234567890 원` | 원문 | 은행·계좌 키워드 없음 + `…원` 가드 |
| `우리 1000000000원` | 원문 | 은행 단어 뒤라도 `…원` 금액 가드 |
| `국민연금 123456789012` | 원문 | 은행명 토큰이 아님 |
| `계좌 잔액 1234567890` | 원문 | 키워드와 숫자가 기대한 순서로 붙어 있지 않음 |
| `계좌번호 123456789` / `계좌번호 123456789012345` | 원문 | 9자리 / 15자리(10–14 범위 밖) |
| `버전 v1.2.3.4 배포일 2026-12-29` | 원문 | IP lookbehind, 날짜는 IP·계좌 아님 |
| `err-001 과 v0.3.1 그리고 2026-12-29 build 20261229` | 원문 | 개발 코드·버전·날짜·빌드 번호 |
| `1735392000000`, `1767000000000`, `2026122812345` | 원문 | 주민번호 월 35/67/26 불가 |
| `900132-1234567`, `901301-1234567`, `900230-1234567`, `900101-123456` | 원문 | 일 32, 월 13, 2월 30일, 12자리 |
| `900101-0234567`, `900101-9234567` | 원문 | 성별 자리 0/9(1–8만) |
| `4242 4242 4242 4241`(Luhn 실패) | 원문 | Luhn 검증 |
| `010-1234-5678`, `031-123-4567`, `02-1234-5678`, `전화 010-1234-5678` | `[PHONE_1]` | 전화 형식은 ACCT가 가져가지 않음 |
| `예약번호 010-1234-5678` | `예약번호 [PHONE_1]` | PHONE이 ORDER보다 먼저 평가되어 전화가 이김 |
| `사업자 123-45-67890` | 원문 | v0.3.2에 사업자번호 규칙 없음 |
| `?token=abc&next=123` | 원문 | 값이 6자 미만 |
| `https://example.test/cb?token=abc123def456&next=123` | `…?token=[KEY_1]&next=123` | `&`에서 값이 끊김 |
| `오늘 날짜는 2026-12-28이고, 파일은 report_v2.txt, 가격은 12,000원입니다. 버전 1.0.3 배포 완료.` | 0항목 | 날짜·파일명·가격·버전 |

**XSS·CSP 테스트:** T12·T13은 HTML·스크립트 모양의 입력을 넣어 가림·복원 결과가 텍스트 노드로만 그려지는지 확인하고, 정적 검사는 CSP 메타 태그 정확 일치·인라인 스크립트 1개·네트워크/저장 API 0건을 확인합니다.

### 4) 저장소에 커밋된 것 vs 로컬에서만 돌린 것 (다시 돌리기 전에 꼭 보세요)

| 위치 | 있는 것 | 상태·결과 |
|---|---|---|
| **커밋됨** (`main` `1d4ca6d`) | `index.html` — v0.3.2 산출물 | 79,153 B · SHA-256 `623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8`; GitHub Pages가 바이트까지 같은 파일을 제공 |
| **커밋됨** (`tests/`) | `dummy_samples.txt` — **합성 케이스 51개**(탐지 33, 정상 문장 오탐 가드 10, 문서화된 한계 8); `test_redaction.py` — 표준 라이브러리 실행기; `RESULTS.md` — 그 실행 결과 원문 | 이것은 **v0.2 스위트**로 커밋 **`23a06b0`**의 `index.html`(27,400 B, SHA-256 `f129250f…66e8`)을 위해 쓰였고, 그 파일에서 통과했습니다: 샘플 51/51 + 정적 13 + 복원 견고성 4, 오탐 0/10. `buildRules()`에서 정규식을 뽑아 v0.2 라벨·UI(`[APIKEY_n]`, `[SECRET_n]`, `[TOKEN_n]`, `[BIZNO_n]`, `[CUSTOM_n]`, `****` 모드, `beforeunload`, 클릭 제외)를 검사합니다. **v0.3.2 `index.html`에 돌리면 설계상 실패합니다**(v0.3에서 라벨을 `[KEY_n]`으로 바꾸고 그 UI 기능들을 뺐기 때문). v0.2 레드팀 패스의 정직한 기록이지 v0.3.2 테스트가 아닙니다 — 그 스위트가 쓰인 산출물에 돌리는 방법은 "재현 방법"에 있습니다 |
| **로컬 전용 — 이 저장소에 없음** | v0.3.2 검증 하네스 `runtime_test_v032.py`(Python 표준 라이브러리 + QuickJS, 728줄)·`browser_check_v032.py`(Playwright Chromium headless, 415줄)와 출력 `RESULTS-v032.txt`·`BROWSER-RESULTS-v032.txt` | **648/648 PASS**(정적 90 + 런타임 44 + 브라우저 514), `index.html`과 같은 바이트로 2026-12-29 실행 확인 |
| **안 함** | 공개 벤치마크 `eval-harness-core` / `eval-data-leakage` | **실행 전.** 결과를 주장하지 않습니다 |
| **실제 브라우저 확인** (2026-12-29) | `index.html`(커밋 `1d4ca6d`) · GitHub Pages 라이브 페이지 | 헤드리스 Chromium 514/514: 9개 언어 × 데스크톱·모바일, 아랍어 RTL(`lang=ar`, `dir=rtl`, 패널 좌측 앵커·토큰 순서 정상), 샘플 7토큰 가림·원문 복원 왕복, 가로 오버플로 0, 콘솔 오류 0, 외부 요청 0(`performance.getEntriesByType('resource')` 0건), `sessionStorage` `garimpan.lang` 하나뿐·새로고침 유지 |

**하네스의 정직한 범위:** QuickJS는 ECMAScript 엔진이지 브라우저가 아닙니다. 가짜 DOM은 요소 id, `value`/`checked`/`textContent`, 최소 `classList`·속성·이벤트 디스패치·타이머 스텁을 다루며 레이아웃·렌더링은 다루지 않습니다. 그래서 v0.3.2는 Playwright 헤드리스 Chromium으로 9개 언어 화면을 실제로 열어 레이아웃·RTL·클릭 흐름을 514건 따로 확인했습니다(위 "브라우저 테스트"). 스크린샷의 아랍어 글꼴은 샌드박스 대체 글꼴로 그려졌고, **번역 8개 언어는 원어민 검수 전**입니다. 모바일 규칙(고정 하단 바, safe-area 패딩, 44px 지우기 버튼)은 CSS 정적 검사로도 확인합니다.

---

## ⚠️ 정직한 한계 고지

가림판은 **정규식 기반, 클라이언트 측, 붙여넣기 전 가림 도구**입니다. 익명성을 보장하지 않고 완전한 DLP 시스템도 아닙니다. 위협 경계는 "이 브라우저에서 AI로 나가는 것은 결과 상자에 보이는 그 텍스트"입니다.

**잡지 못하는 것 (패턴이 없음):**

- 이름·회사명·주소·계약 조건·기기 일련번호·비정형 식별자 — v0.3.2에는 **"추가로 가릴 단어" 입력칸과 클릭·드래그 제외가 없습니다**: 복사하기 전에 입력칸에서 직접 지우거나 그 부분을 붙여넣지 않아야 합니다. 사람이 확인하는 단계가 통제 장치입니다.
- 같은 줄 앞에 은행명·계좌 키워드가 **없는** 하이픈 없는 계좌번호(예: 맨숫자 `12345678901234`), 또는 9자리·15자리 이상.
- 사업자번호(`123-45-67890`) — v0.3.2에 규칙 없음.
- Luhn에 실패하는 카드번호(설계상), Luhn 불일치 16자리·Amex 모양 15자리; Amex(34/37)가 아닌 15자리 번호(예: IMEI 같은 `351234567890123`).
- 7번째 자리가 `0` 또는 `9`인 주민번호형 숫자, 월·일이 범위 밖인 것(`901301-1234567`, `900230-1234567`).
- 숫자가 없는 산문 비밀번호(`password is swordfish`) — `password is required` 같은 일반 문장을 과하게 가리지 않으려고 숫자를 요구합니다. `password=` / `password:` 키-값 형식은 그대로 동작합니다.
- 띄어 써서 조각낸 키(`sk-proj-FAKE KEY PART …`), 괄호로 위장한 이메일(`alice.demo【at】example【dot】test`), base64 인코딩 비밀, 압축 파일·이미지 안의 비밀.
- IPv6 존 ID 없음. IPv4 내장 IPv6는 끝에 점 표기 IPv4가 붙은 형태(`::ffff:192.0.2.1`)를 잡고, 대괄호 없는 포트(`::ffff:192.0.2.1:8080`)는 표준 형식이 아니라 미탐 — 대괄호 `[::ffff:192.0.2.1]:8080`와 CIDR `/120`은 동작.
- `+82` 유선은 국번 앞 `0` 없는 형태(`+82-2-…`, `+82-31-…`); 국내 `02-…`, `031-…`는 로컬 분기가 잡습니다.
- **파일 없음:** 파일 입력이 없고 PDF·DOCX·XLSX·PPTX·HWPX·이미지·스캔 파싱, OCR 없음. 붙여넣은 텍스트만 처리합니다. (v0.2에는 텍스트 파일 선택기가 있었지만 v0.3.2에는 없습니다.)

**오탐(패턴에 걸린 정상 값 — 텍스트를 직접 고치거나 토글을 끄세요):**

- 글자·숫자·점이 바로 앞에 없는 네 마디 숫자는 IPv4로 봅니다(`v1.2.3.4`는 안전하지만 단독 `1.2.3.4`는 가려짐).
- 우연히 Luhn을 통과하는 긴 숫자는 카드로 봅니다.
- 6자 이상인 `password=…` 꼴 키-값은 가려지고, 산문 `password is <숫자 포함 값>`도 가려집니다.
- 은행명 단어·계좌 키워드 바로 뒤의 10~14자리 숫자는 뒤에 `원`이 오지 않으면 계좌번호로 봅니다(예: `국민 123456789012`).
- ACCT 하이픈 8종 중 하나의 모양이면 계좌번호로 봅니다.

**클라이언트 측이라 하지 못하는 것:**

- 텍스트를 AI에 붙여넣은 뒤의 일은 가로채거나 검사·차단하지 못합니다: 다른 경로로 보낸 프롬프트, 모델 답변, 도구 호출, 로그, 이후 대화를 볼 수 없습니다. 복원 모달에 붙여넣은 텍스트의 토큰만 되돌립니다.
- AI의 *출력*이나 도구 인자에서 비밀을 찾지 않으며, 브라우저·MCP 서버·채팅 클라이언트와 연동하지 않습니다.
- 사용자가 가려진 결과를 실제로 보고 *그* 텍스트를 복사한다는 전제에 기댑니다.
- 치환표는 입력이 바뀔 때마다 현재 입력으로부터 다시 만들어집니다: 복사한 뒤 입력을 고치거나, 입력을 지우거나, 새로고침·탭 닫기를 하면 복원할 수 없습니다. 치환표는 디스크에 저장되지 않습니다.
- RegExp lookbehind 지원이 필요합니다(최신 Chrome/Edge/Firefox, Safari 16.4+). 단일 HTML 파일이지 강화된 제품이 아니며 보증이 없습니다(MIT).
- **저장되는 것:** 세션 `sessionStorage`의 `garimpan.lang`(UI 언어 코드) 하나뿐입니다. 텍스트·토큰·치환표는 여전히 어디에도 저장하지 않습니다.
- **번역:** 9개 언어 UI 문구는 개발 중 작성한 번역으로 원어민 검수 전입니다(아랍어 복수형 규칙은 처리). 공개 전 각 언어 교차 검토가 필요합니다.

---

## 🚀 재현 방법

```bash
git clone https://github.com/hifund-commits/garimpan.git
cd garimpan

# 1) 산출물이 이 README가 말하는 그 파일인지 확인
wc -c index.html                 # 79153
sha256sum index.html             # 623db271ff391e4f27f8f3a575e9b2faea65e174cfdd522d0ae3ba9c7beaccd8

# 2) 라이브 데모가 같은 바이트를 제공하는지 확인
curl -sL https://hifund-commits.github.io/garimpan/ | sha256sum   # 같은 SHA-256

# 3) 커밋된 테스트 스위트를 그것이 쓰인 산출물(v0.2)에 돌려 보기
git worktree add ../garimpan-v02 23a06b0
cd ../garimpan-v02 && python3 tests/test_redaction.py
#   RESULT: PASS — 51/51 sample cases + static/robustness checks
```

- **도구 쓰기:** <https://hifund-commits.github.io/garimpan/>를 열거나 `index.html`을 디스크에서 더블클릭, 또는 저장소에서 `python3 -m http.server` 후 `http://localhost:8000/`.
- **수동 안전 확인:** DevTools → Network → 텍스트 붙여넣기 → 요청 0건. 콘솔에서 `performance.getEntriesByType('resource').length` → `0`.
- **v0.3.2 검증 다시 돌리기:** 워크스페이스에 있는 `runtime_test_v032.py`(저장소에 커밋되지 않음 — 위 표 참고)를 받아 `pip install quickjs` 후 `python3 runtime_test_v032.py` → `TOTAL 134/134 PASS`(정적 90 + 런타임 44). 헤드리스 Chromium 하네스 `browser_check_v032.py`는 Playwright와 Chromium이 있어야 하며 → `BROWSER TOTAL 514/514 PASS`. 둘 다 위 SHA-256과 바이트까지 같은 워크스페이스 사본(`downloads/garimpan-v0.3.2.html`)을 읽습니다.
- **포크·확장:** 모든 것이 인라인 `<script>` 하나 안에 있습니다: `buildRules()`가 15개 정규식 리터럴과 `label` / `re` / 선택 `groupReplace` / 선택 `validate`를 갖고, `I18N`이 모든 화면 문구(9개 언어: ko, en, es, zh, ja, ar, fr, pt, vi)를, `tokenClass()`가 라벨별 알약 색을 정합니다. 빌드 단계·패키지 관리자·의존성 없음. MIT 라이선스로 출처를 밝히면 복사·수정·재배포할 수 있습니다.
- **안 함:** 공개 벤치마크 `eval-harness-core` / `eval-data-leakage` — 벤치마크 점수를 주장하지 않습니다.

---

## 📂 저장소 구성

```
index.html                 도구 전체 — v0.3.2 (79,153 B, SHA-256 623db271…eaccd8, MIT), 단일 파일 앱
README.md                  이 한국어 README
README_EN.md               영문 README (Drawerrr 제출용, 같은 내용)
assets/garimpan-logo.png   1024×1024 로고 (Product Hunt 자산)
assets/garimpan-demo-ui.png  이전 v0.2 UI 스크린샷 (Product Hunt 자산, 2026-12-28 — v0.3 D안 이전 화면)
tests/dummy_samples.txt    합성 케이스 51개 (v0.2 스위트: 탐지 33 / 정상 10 / 한계 8)
tests/test_redaction.py    v0.2 규칙용 표준 라이브러리 실행기 (23a06b0의 index.html에서 정규식 추출)
tests/RESULTS.md           v0.2 실행 결과 원문 (index.html 27,400 B, SHA-256 f129250f…66e8)
LICENSE                    MIT License © 2026 hifund-commits
.nojekyll                  GitHub Pages 표식
```

---

## 🆕 버전 기록

| 버전 | 커밋 | 내용 |
|---|---|---|
| **v0.1** | `f6b193b` (v0.1.2) | 첫 단일 HTML: 일관 토큰 치환·복원, CSP `connect-src 'none'`. v0.1.1에서 `+82` 전화, 하이픈 없는 주민번호, 카드 Luhn, IPv6 `::` 수정; v0.1.2에서 클릭 제외 시 치환표 동기화, 드래그 추가, `beforeunload` |
| **v0.2** | `23a06b0` | 레드팀 패치: 문서화된 미탐 13건 중 9건 수정(IPv4 내장 IPv6 전체 가림, GitHub fine-grained PAT, `+82` 유선, Amex 15자리, 숫자 포함 산문 비밀번호, 맨 JWT, 짧은 `sk-` 키, 주민번호 7번째 자리 9, 3-3-6 계좌 체크박스), 4건은 정직한 한계로 유지; 합성 51/51, 오탐 0/10. UI: 파일 선택, 추가로 가릴 단어, 클릭 제외, `****` 모드, `.txt` 저장, `beforeunload` |
| **v0.3** | `48aaa9b`, `17408ed` | **D안 UI**(파스텔, 핵심 동작 2개, 접히는 설정 패널, 큰 복사 버튼, 한/영 전환); 토글 8종(주민번호 월/일/성별 검증, IP `v1.2.3.4` 경계, API 키 `&` 경계), 앱 내 웹뷰용 `execCommand` 복사 우선; 62/62 PASS |
| **v0.3.1** | `cf56178` | 문맥 기반 **하이픈 없는 계좌번호** 탐지(은행명·계좌 키워드, 같은 줄 중복 은행명 허용, `…원` 금액 가드) + **하이픈 계좌 8종**; 새 **`ORDER` 토글**(주문·접수번호: `001-A12345678`과 키워드 뒤 주문·접수·예약·운송장 코드); 13개 토큰 원문 복원 왕복 100%; **78/78 PASS**(정적 51 + 런타임 27); 53,994 B, SHA-256 `cc21db36…a3ea7a` |
| **v0.3.2** | `1d4ca6d` | UI를 2개 언어(한/영)에서 **9개 언어**(한국어·English·Español·中文(简体)·日本語·العربية·Français·Português·Tiếng Việt)로 확장; 언어 9개 버튼 3×3 그리드, **아랍어 RTL**(`dir="rtl"`·설정 패널 반전·자간 0·토큰 `unicode-bidi: isolate`), `navigator.language` 자동 감지와 `sessionStorage`(`garimpan.lang`)에 언어 코드만 기억; 가림 엔진·정규식 15개는 v0.3.1과 바이트 동일; **648/648 PASS**(정적 90 + QuickJS 44 + 헤드리스 Chromium 514); 79,153 B, SHA-256 `623db271…eaccd8` |

---

## 📄 라이선스

[MIT License](LICENSE) © 2026 hifund-commits — 출처를 밝히면 복사·수정·재배포·재사용(테스트 세트 포함) 가능합니다.
