# 🔒 가림판 (GarimPan)

> 🌐 **English README (Drawerrr AI data leakage safety challenge submission): [README_EN.md](README_EN.md)**

**Local Text Redactor — AI에 올리기 전, 내 PC 브라우저에서만 민감정보를 일관 토큰으로 가리고 복원하는 초단순 단일 HTML 도구**

**한 줄 정의 (KO)** — ChatGPT·Claude·Gemini 같은 외부 AI에 로그·설정·문서를 붙여넣기 전에, API 키·IP·이메일·전화번호·주민번호·카드번호·사업자번호를 **내 PC의 브라우저 메모리 안에서만** `[IP_1]`, `[EMAIL_1]` 같은 일관 토큰으로 가려 주고, AI가 돌려준 답변에 섞인 토큰을 원문으로 다시 복원해 주는 **단일 HTML 파일** 도구입니다.

**One-liner (EN)** — GarimPan is a single-file HTML redactor that masks sensitive values (API keys, IPs, emails, phone numbers, RRNs, card numbers, business numbers) into consistent tokens entirely inside your browser before you paste text into an external AI, then restores those tokens in the AI's reply. Zero network requests, zero storage, zero dependencies.

👉 **라이브 데모 (Live demo): <https://hifund-commits.github.io/garimpan/>**

> `index.html` 한 파일만 내려받아 더블클릭해도 바로 동작합니다. 설치·서버·로그인 없음.

---

## ✨ 핵심 원칙 — 서버 전송 0건 · 저장소 0개

| 항목 | 내용 |
|---|---|
| **외부 전송 0건** | `Content-Security-Policy`: `default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src data:; base-uri 'none'; form-action 'none'` — 브라우저가 네트워크 요청 자체를 차단 |
| **저장소 0개** | `localStorage` · `sessionStorage` · Cookie · IndexedDB 사용 안 함. 입력과 치환표는 탭 메모리에만 존재하고 창을 닫으면 사라집니다 |
| **외부 의존성 0개** | CDN · 외부 폰트 · 라이브러리 · 광고 · 분석 도구 없음. 약 26KB짜리 HTML 1개가 전부 |
| **메모리 전용 치환표** | `[IP_1]` ⇄ 원문 매핑은 현재 세션 메모리에만 있고 파일·서버 어디에도 남지 않음 |

> **직접 확인하는 법**: 브라우저에서 `F12` → **Network** 탭을 연 상태로 파일을 올려 변환해 보세요. 외부 요청은 0건입니다.

## 🧩 주요 기능

- **일관 토큰 치환** — 같은 값은 항상 같은 토큰(`[IP_1]`, `[EMAIL_1]` …)으로, 다른 값은 번호를 올려(`[IP_2]`) 가립니다.
- **1회 패스 복원** — AI 답변에 섞인 토큰을 원문으로 한 번에 복원합니다(연쇄 치환 없음).
- **하이라이트 대조** — 가려진 위치를 노란색으로 표시합니다. **클릭 = 제외/복구**, **드래그 = 놓친 단어 즉시 추가**.
- **탐지 항목(개별 On/Off)** — API 키/토큰(`sk-…`, `AIza…`, `ghp_…`, `xox…`, `AKIA…`, `Bearer …`, `password=…`), IPv4/IPv6, 이메일, 전화번호(`+82` 포함), 주민번호(1~8), 카드번호(Luhn 검증), 사업자번호, 사용자 지정 단어.
- **단순 `****` 모드** — 복원이 필요 없을 때는 모든 값을 `****`로 바꿔 끝냅니다.
- **내보내기** — 결과 복사 또는 `*_redacted.txt`로 저장.
- **닫기 전 경고** — 메모리에 치환표가 남아 있으면 새로고침·닫기 전에 확인 경고를 띄웁니다.

## 📂 지원 파일 — 1군 텍스트 22종

드래그&드롭 또는 파일 선택으로 바로 불러옵니다(내용을 텍스트로 읽어 처리). 직접 붙여넣기도 가능합니다.

- **일반·문서**: `.txt` · `.md` · `.html` · `.eml`
- **표·데이터**: `.csv` · `.tsv` · `.json` · `.xml` · `.sql`
- **개발·현장 로그**: `.log` · `.env` · `.yaml` · `.yml` · `.ini` · `.cfg` · `.conf` · `.py` · `.js` · `.ts` · `.cs` · `.sh` · `.ps1`
- 파일 선택기에서는 `.htm`도 허용됩니다.

**지원하지 않는 것** — `.pdf`, `.docx`, `.xlsx`, `.pptx`, `.hwpx` 같은 문서·스프레드시트, 이미지와 스캔 PDF, 구형 바이너리(`.doc` · `.xls` · `.ppt` · 구형 `.hwp`), 압축·DB 파일은 v0.1.2에서 읽지 않습니다(아래 로드맵 참고).

## ⚠️ 정직한 한계 고지

- 가림판은 **정규식(패턴) 기반**입니다. **100% 완벽한 차단을 보장하지 않습니다.**
- 이름 · 회사명 · 주소 · 계좌번호 · 계약 조건처럼 패턴이 없는 민감정보는 자동으로 잡지 못합니다. **업로드 전 노란 하이라이트 결과를 눈으로 1회 확인**하고, 놓친 단어는 드래그로 추가하거나 "추가로 가릴 단어"에 직접 적어 주세요.
- 반대로 패턴에 걸린 정상 값(예: 날짜, 버전 번호)이 오탐될 수 있습니다. 클릭으로 제외하세요.
- 정규식에는 오탐(가짜 양성)과 미탐(가짜 음성)이 모두 있을 수 있으며, 민감정보 보호의 마지막 책임은 **검수하는 사람**에게 있습니다.
- 복원용 치환표는 저장되지 않으므로, 창을 닫으면 **복원이 불가능**해집니다.
- 파일 읽기는 UTF-8 텍스트 기준입니다.

## 🆕 v0.1.2 변경점

- **클릭 제외 시 치환표·건수 즉시 동기화** — 하이라이트에서 제외한 값이 복원 치환표와 통계에서 바로 빠집니다.
- **드래그 즉시 추가** — 미리보기에서 놓친 단어를 드래그하면 "이 단어 가리기 추가" 버튼이 나타나 커스텀 단어로 바로 가립니다.
- **닫기 전 경고(`beforeunload`)** — 메모리에 치환표가 남아 있는 상태에서 창을 닫거나 새로고침하면 확인 경고를 띄웁니다.
- **모바일 복사 호환** — `navigator.clipboard` 의존을 제거하고 `execCommand('copy')` + 전체 선택 fallback으로 복사가 더 안정적으로 동작합니다.

**버전 기록**

- **v0.1** — 최초 단일 HTML (일관 토큰 치환/복원, 하이라이트 대조, CSP `connect-src 'none'`).
- **v0.1.1** — `+82` 전화번호 미탐 수정, 주민번호 뒷자리 5~8·무하이픈 지원, 카드번호 Luhn 검증, IPv6 `::` 축약형 지원, 1회 패스 복원, 영문 부제 `Local Text Redactor` 병기.
- **v0.1.2** — 위 v0.1.2 변경점 4가지.

## 🗺️ 확장 로드맵

- **🟢 v0.1.x (현재 · 무료)** — 1군 텍스트 파일 22종 · 일관 치환/복원 · 클릭 제외 · 드래그 추가 · CSP `connect-src 'none'`
- **🟡 v0.2 · 실무 문서 팩** — 텍스트형 **PDF** + **`.docx` · `.xlsx` · `.pptx` · `.hwpx`** (전부 인라인 번들 · 외부 통신 0건), 한국 주소/계좌 프리셋 등 UX 강화
- **🟠 v0.3 / Pro · 업종별 프리셋 · 일괄 처리 · 다국어** — ① CS/장비 로그용 ② 개발자 `.env`/클라우드용 ③ 계약/견적서용 프리셋, 여러 파일 동시 변환·ZIP 저장, 한국어 · English · Español
- **🔵 v1.0 Pro · 오프라인 데스크톱** — OCR 내장(스캔 PDF · 스크린샷) 등 수요가 확인될 때

## 🚀 사용법

1. [라이브 데모](https://hifund-commits.github.io/garimpan/)를 열거나 `index.html`을 내려받아 두 번 클릭합니다.
2. ① **가리기** 탭에서 파일을 끌어다 놓거나 텍스트를 붙여넣고 **변환 실행**을 누릅니다.
3. 노란 하이라이트를 확인합니다 — 클릭=제외, 드래그=추가. 결과를 복사해 AI에 붙여넣습니다.
4. ② **복원** 탭에 AI 답변을 붙여넣고 **원문 복원 (1회 패스)**을 누릅니다.

## 📄 라이선스

[MIT License](LICENSE) © 2026 hifund-commits
