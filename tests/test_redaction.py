#!/usr/bin/env python3
"""GarimPan (가림판) — reproducible redaction / restore test suite.

Standard library only (Python 3.9+). No third-party packages, no network access.

What this script does
---------------------
1. Reads the shipped ``index.html`` and verifies the properties the README claims:
   - the Content-Security-Policy meta tag is the exact one documented
     (``connect-src 'none'``, ``default-src 'none'``, ...);
   - the inline script contains no network or storage APIs
     (fetch / XHR / WebSocket / localStorage / sessionStorage / IndexedDB /
     document.cookie / http(s) URLs);
   - the token format, ``****`` simple mode, Luhn bounds and the single-pass
     restore implementation are present.
2. Extracts the *actual* regex literals that ``buildRules()`` in ``index.html``
   uses (APIKEY, TOKEN x2, SECRET x2, EMAIL, RRN, CARD, BIZNO, ACCOUNT, PHONE,
   IP, IPV6) and compiles them with Python's ``re`` (``re.ASCII`` so that
   ``\\d``/``\\b``/``\\w`` follow JavaScript semantics). The tests therefore
   always run against the patterns that ship in index.html — if the page changes
   its rules, the extracted patterns change with it.
3. Mirrors the masking pipeline of ``runMask()`` / ``runRestore()`` / ``getToken()``
   / ``removeValueFromMap()`` (span collection, sort by start then longest-first,
   non-overlapping filter, consistent tokens, excluded values, custom words,
   single-pass restore).
4. Runs every case in ``tests/dummy_samples.txt`` (100 % synthetic data) and
   compares the masked output with the documented expectation.
   Case kinds:
     - ``detect``     : the listed tokens must be produced (round-trip restore
                        must give back the original text); an optional
                        ``forbid=`` list names fragments that must NOT survive
                        (catches partial masking such as ``[IPV6_1].0.2.1``);
     - ``benign``     : no token may be produced (false-positive guard);
     - ``limitation`` : documented failure state — the listed token(s) are the
                        honest *partial* result (if any) and ``leak=`` must
                        still be present unredacted in the masked output.
5. Runs two built-in robustness checks for restore: longest-token-first matching
   ([IP_10] before [IP_1]) and single-pass replacement (a restored value that
   looks like another token is not expanded again).

Exit code: 0 if every expectation holds, 1 otherwise.
Usage:  python3 tests/test_redaction.py
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
SAMPLES_FILE = Path(__file__).resolve().parent / "dummy_samples.txt"

EXPECTED_CSP = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "connect-src 'none'; img-src data:; base-uri 'none'; form-action 'none';"
)

# Rule order as it appears in buildRules() in index.html.
# (v0.2: two TOKEN rules — Bearer + bare JWT — and two SECRET rules — key=value
#  + prose "password is …"; ACCOUNT (3-3-6) added.)
EXPECTED_RULE_LABELS = [
    "APIKEY", "TOKEN", "TOKEN", "SECRET", "SECRET",
    "EMAIL", "RRN", "CARD", "BIZNO", "ACCOUNT", "PHONE", "IP", "IPV6",
]

# Rules that carry extra JS-side behaviour in buildRules()/runMask().
GROUP_REPLACE_LABELS = {"SECRET"}      # m[1] prefix kept, m[2] value replaced
VALIDATED_LABELS = {"CARD", "IPV6"}    # validate: luhnCheck / IPv6 shape check

# APIs that must NOT appear in the inline script (zero exfiltration / zero storage).
FORBIDDEN_IN_SCRIPT = [
    "localStorage", "sessionStorage", "indexedDB", "document.cookie",
    "fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon",
    "http://", "https://", "import(", "eval(",
]


# --------------------------------------------------------------------------- #
# JavaScript-faithful helpers
# --------------------------------------------------------------------------- #
def escape_regexp(s: str) -> str:
    """Mirror of escapeRegExp() in index.html."""
    return re.sub(r"([.*+?^${}()|\[\]\\])", r"\\\1", s)


def luhn_check(num_str: str) -> bool:
    """Mirror of luhnCheck() in index.html (13..19 digits, standard Luhn)."""
    digits = re.sub(r"\D", "", num_str)
    if len(digits) < 13 or len(digits) > 19:
        return False
    total = 0
    alt = False
    for i in range(len(digits) - 1, -1, -1):
        n = int(digits[i])
        if alt:
            n *= 2
            if n > 9:
                n -= 9
        total += n
        alt = not alt
    return total % 10 == 0


def ipv6_valid(v: str) -> bool:
    """Mirror of the IPV6 validate callback (v0.2): IPv4-embedded forms (contain '.'),
    '::' present, or exactly 8 groups."""
    return "." in v or "::" in v or len(v.split(":")) == 8


# --------------------------------------------------------------------------- #
# Extract the real regexes from index.html
# --------------------------------------------------------------------------- #
def load_script(html: str) -> str:
    m = re.search(r"<script>(.*)</script>", html, flags=re.S)
    if not m:
        raise SystemExit("FAIL: no inline <script> block found in index.html")
    return m.group(1)


def extract_rules(script: str):
    """Return [(label, pattern_source, js_flags)] for every ``re: /.../flags`` literal."""
    rules = []
    for m in re.finditer(r"re:\s*/", script):
        i = m.end()
        j = i
        in_class = False
        while j < len(script):
            ch = script[j]
            if ch == "\\":
                j += 2
                continue
            if in_class:
                if ch == "]":
                    in_class = False
            else:
                if ch == "[":
                    in_class = True
                elif ch == "/":
                    break
            j += 1
        body = script[i:j]
        k = j + 1
        flags = ""
        while k < len(script) and script[k] in "dgimsuvy":
            flags += script[k]
            k += 1
        head = script[max(0, m.start() - 300):m.start()]
        labels = re.findall(r'label:\s*"([A-Z0-9]+)"', head)
        label = labels[-1] if labels else "?"
        rules.append((label, body, flags))
    return rules


def compile_rules(js_rules):
    compiled = []
    for label, src, flags in js_rules:
        py_flags = re.ASCII
        if "i" in flags:
            py_flags |= re.IGNORECASE
        if "m" in flags:
            py_flags |= re.MULTILINE
        if "s" in flags:
            py_flags |= re.DOTALL
        compiled.append({
            "label": label,
            "source": src,
            "js_flags": flags,
            "re": re.compile(src, py_flags),
            "group_replace": label in GROUP_REPLACE_LABELS,
            "validate": (luhn_check if label == "CARD" else ipv6_valid if label == "IPV6" else None),
        })
    return compiled


# --------------------------------------------------------------------------- #
# Mirror of runMask() / getToken() / removeValueFromMap() / runRestore()
# --------------------------------------------------------------------------- #
class Mirror:
    """Python mirror of the in-page state: two Maps + counters + excluded set."""

    def __init__(self, compiled_rules):
        self.rules = compiled_rules
        self.value_to_token = {}
        self.token_to_value = {}
        self.counters = {}
        self.excluded = set()

    def reset_map(self):
        self.value_to_token.clear()
        self.token_to_value.clear()
        self.counters.clear()

    def remove_value_from_map(self, raw: str):
        for k, tok in list(self.value_to_token.items()):
            if k.endswith("::" + raw):
                del self.value_to_token[k]
                self.token_to_value.pop(tok, None)

    def get_token(self, label: str, raw: str, simple_mode: bool) -> str:
        if simple_mode:
            return "****"
        key = label + "::" + raw
        if key in self.value_to_token:
            return self.value_to_token[key]
        self.counters[label] = self.counters.get(label, 0) + 1
        tok = "[" + label + "_" + str(self.counters[label]) + "]"
        self.value_to_token[key] = tok
        self.token_to_value[tok] = raw
        return tok

    def build_rules(self, custom_raw: str):
        rules = list(self.rules)
        words = [w.strip() for w in custom_raw.split(",") if w.strip()]
        words.sort(key=lambda w: -len(w))  # JS: .sort((a, b) => b.length - a.length)
        for w in words:
            rules.append({
                "label": "CUSTOM",
                "source": escape_regexp(w),
                "js_flags": "g",
                "re": re.compile(escape_regexp(w), re.ASCII),
                "group_replace": False,
                "validate": None,
            })
        return rules

    def mask(self, text: str, custom_raw: str = "", simple_mode: bool = False,
             keep_exclusions: bool = False):
        if not keep_exclusions:
            self.excluded.clear()

        spans = []
        for rule in self.build_rules(custom_raw):
            for m in rule["re"].finditer(text):
                if rule["group_replace"] and m.group(1) is not None and m.group(2) is not None:
                    start = m.start(1) + len(m.group(1))
                    val = m.group(2)
                else:
                    start = m.start()
                    val = m.group(0)
                if rule["validate"] and not rule["validate"](val):
                    continue
                spans.append({"start": start, "end": start + len(val), "val": val, "label": rule["label"]})

        # JS: spans.sort((a, b) => a.start - b.start || (b.end - b.start) - (a.end - a.start))
        # Python's sort is stable, like Array.prototype.sort in modern JS, so ties
        # keep rule order (built-in rules before CUSTOM).
        spans.sort(key=lambda s: (s["start"], -(s["end"] - s["start"])))

        filtered = []
        last_end = -1
        for sp in spans:
            if sp["start"] >= last_end:
                filtered.append(sp)
                last_end = sp["end"]

        out_parts = []
        tokens = []
        cursor = 0
        for sp in filtered:
            out_parts.append(text[cursor:sp["start"]])
            if sp["val"] in self.excluded:
                self.remove_value_from_map(sp["val"])
                out_parts.append(sp["val"])
            else:
                tok = self.get_token(sp["label"], sp["val"], simple_mode)
                out_parts.append(tok)
                tokens.append(tok)
            cursor = sp["end"]
        out_parts.append(text[cursor:])
        return "".join(out_parts), tokens, filtered

    def restore(self, text: str):
        """Mirror of runRestore(): single pass, longest token first."""
        if not self.token_to_value:
            return None  # JS: toast "현재 메모리에 치환표가 없습니다." and leave output as-is
        keys = sorted(self.token_to_value.keys(), key=lambda k: -len(k))
        pattern = "|".join(escape_regexp(k) for k in keys)
        return re.sub(
            pattern,
            lambda m: self.token_to_value.get(m.group(0), m.group(0)),
            text,
        )


# --------------------------------------------------------------------------- #
# Sample file parser
# --------------------------------------------------------------------------- #
def parse_samples(text: str):
    cases = []
    current = None
    lines = text.splitlines()
    for ln in lines:
        if ln.startswith("@@CASE "):
            header = ln[len("@@CASE "):]
            parts = [p.strip() for p in header.split(" | ")]
            cid = parts[0].strip()
            meta = {"id": cid}
            for p in parts[1:]:
                if "=" in p:
                    k, v = p.split("=", 1)
                    meta[k.strip()] = v.strip()
            current = {"meta": meta, "lines": []}
            cases.append(current)
        elif ln.startswith("#"):
            # Comment lines belong to the file, not to the sample text — they close the block.
            current = None
        elif current is not None:
            current["lines"].append(ln)
    for c in cases:
        # strip trailing blank lines of each block
        while c["lines"] and c["lines"][-1].strip() == "":
            c["lines"].pop()
        c["text"] = "\n".join(c["lines"])
    return cases


# --------------------------------------------------------------------------- #
# Static checks on index.html
# --------------------------------------------------------------------------- #
def static_checks(html: str, script: str):
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    m = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    csp = m.group(1) if m else ""
    check("CSP meta == documented policy", csp == EXPECTED_CSP,
          "connect-src 'none' present" if "connect-src 'none'" in csp else "CSP missing/incorrect")
    check("CSP blocks connections (default-src 'none' + connect-src 'none')",
          "default-src 'none'" in csp and "connect-src 'none'" in csp)

    hits = [tok for tok in FORBIDDEN_IN_SCRIPT if tok in script]
    check("inline script uses no network/storage API", not hits, "found: " + ", ".join(hits) if hits else "0 hits")

    check("token format  [LABEL_n]", '"[" + label + "_" + counters[label] + "]"' in script)
    check("simple **** mode is present", 'if (simpleMode) return "****";' in script)
    check("Luhn bounds 13..19 digits", "digits.length < 13 || digits.length > 19" in script)
    check("beforeunload warning present", 'window.addEventListener("beforeunload"' in script)
    check("restore is single-pass replace()",
          "text.replace(re, (match) => tokenToValue.has(match) ? tokenToValue.get(match) : match)" in script)
    check("restore sorts tokens longest-first",
          "Array.from(tokenToValue.keys()).sort((a, b) => b.length - a.length)" in script)
    check("exclusion removes value from map (removeValueFromMap)", "function removeValueFromMap(raw)" in script)
    check("no external resource tags in HTML (link/iframe/img src)",
          not re.search(r"<(?:link|iframe|img|video|audio|object|embed)\b", html, flags=re.I))
    check("version label v0.2 in header and footer",
          "<h1>가림판 (GarimPan) v0.2</h1>" in html
          and "가림판 (GarimPan) v0.2 · Local Text Redactor" in html)
    check("account-number opt-in checkbox present (optBank)", 'id="optBank"' in html)
    return results


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> int:
    html = INDEX_HTML.read_text(encoding="utf-8")
    script = load_script(html)
    sha = hashlib.sha256(INDEX_HTML.read_bytes()).hexdigest()

    print("=" * 78)
    print("GarimPan (가림판) redaction test suite — synthetic dummy data only")
    print("=" * 78)
    print(f"index.html      : {INDEX_HTML.relative_to(ROOT)}  ({len(html.encode('utf-8')):,} bytes)")
    print(f"index.html SHA256: {sha}")
    print(f"samples         : {SAMPLES_FILE.relative_to(ROOT)}")
    print()

    failures = 0

    # --- 1. static checks -------------------------------------------------- #
    print("## 1. Static checks on index.html")
    static = static_checks(html, script)
    for name, ok, detail in static:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
        if not ok:
            failures += 1
    print()

    # --- 2. extract & compile the real rules ------------------------------- #
    print("## 2. Regex rules extracted from buildRules() in index.html")
    js_rules = extract_rules(script)
    labels = [r[0] for r in js_rules]
    if labels != EXPECTED_RULE_LABELS:
        print(f"  [FAIL] rule labels/order mismatch: {labels}")
        failures += 1
        return 1
    compiled = compile_rules(js_rules)
    for (label, src, flags) in js_rules:
        short = src if len(src) <= 96 else src[:93] + "..."
        print(f"  {label:<7} /{short}/{flags}")
    print(f"  [PASS] {len(js_rules)} rules extracted and compiled with re.ASCII (JS-compatible \\d \\w \\b)")
    print()

    # --- 3. run the dummy samples ------------------------------------------ #
    print("## 3. Dummy sample cases")
    cases = parse_samples(SAMPLES_FILE.read_text(encoding="utf-8"))
    counts = {"detect": 0, "benign": 0, "limitation": 0}
    passed = 0
    details_for_results = []

    for c in cases:
        meta = c["meta"]
        cid = meta["id"]
        kind = meta.get("kind", "detect")
        counts[kind] = counts.get(kind, 0) + 1
        raw_expect = meta.get("expect", "NONE")
        expected = [] if raw_expect in ("", "NONE") else [t.strip() for t in raw_expect.split(",") if t.strip()]
        # Bare labels in the sample file (EMAIL_1) are expanded to their real token form ([EMAIL_1]);
        # **** stays as-is for simple mode.
        expected = [t if (t.startswith("[") or t == "****") else "[" + t + "]" for t in expected]
        text = c["text"]
        simple = meta.get("mode", "") == "simple"

        mirror = Mirror(compiled)
        masked, tokens, spans = mirror.mask(text, custom_raw=meta.get("custom", ""), simple_mode=simple)

        # Click-to-exclude path (v0.1.2): first pass populates the map, then the
        # user clicks a highlighted value to exclude it, the map entry is removed,
        # and runMask(true) re-runs with the exclusion kept.
        if "exclude" in meta:
            ex_val = meta["exclude"]
            mirror.excluded.add(ex_val)
            mirror.remove_value_from_map(ex_val)
            masked, tokens, spans = mirror.mask(
                text, custom_raw=meta.get("custom", ""), simple_mode=simple, keep_exclusions=True
            )

        errs = []
        if tokens != expected:
            errs.append(f"tokens={tokens} expected={expected}")

        leak = meta.get("leak")
        if leak is not None:
            if leak not in masked:
                errs.append(f"documented leak {leak!r} was unexpectedly redacted")
        elif kind in ("benign",) and masked != text:
            errs.append("benign text was modified")
        if kind in ("detect", "benign") and leak is None and masked == text and expected:
            errs.append("no redaction happened")
        # v0.2: optional forbid= substrings that must NOT survive a detect case
        # (catches partial masking such as '::ffff:192.0.2.1' -> '[IPV6_1].0.2.1').
        forbid = meta.get("forbid")
        if forbid:
            for frag in [x.strip() for x in forbid.split(",") if x.strip()]:
                if frag in masked:
                    errs.append(f"forbidden leftover {frag!r} still present after masking")

        # Restore round-trip
        roundtrip_note = ""
        if simple:
            if mirror.token_to_value:
                errs.append("simple **** mode must not create a restore map")
            roundtrip_note = "n/a (simple ****, no map)"
        else:
            restored = mirror.restore(masked)
            if restored is None:
                # No mapping in memory (nothing was redacted): JS leaves the output empty;
                # the masked text equals the original, so the round-trip holds trivially.
                restored = masked
            if restored != text:
                errs.append(f"restore round-trip mismatch: {restored!r}")
            roundtrip_note = "ok" if mirror.token_to_value else "ok (nothing to restore)"

        ok = not errs
        if ok:
            passed += 1
        else:
            failures += 1
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] {cid:<32} kind={kind:<10} tokens={','.join(tokens) if tokens else '-'}"
              + ("" if ok else "  <-- " + "; ".join(errs)))
        details_for_results.append({
            "id": cid, "kind": kind, "note": meta.get("note", ""), "expect": raw_expect,
            "tokens": tokens, "masked": masked, "leak": leak or "", "ok": ok,
            "roundtrip": roundtrip_note,
        })

    print()
    print(f"  cases: {len(cases)}  pass: {passed}  fail: {len(cases) - passed}"
          f"  (detect {counts.get('detect', 0)}, benign {counts.get('benign', 0)}, "
          f"limitation {counts.get('limitation', 0)})")
    print()

    # --- 4. built-in restore robustness checks ----------------------------- #
    print("## 4. Built-in restore robustness checks")
    # 4a. longest token first: [IP_10] must not be consumed by [IP_1]
    m2 = Mirror(compiled)
    ten_ips = " ".join(f"192.0.2.{i}" for i in range(1, 11))
    masked10, tokens10, _ = m2.mask(ten_ips)
    ok10 = tokens10[-1] == "[IP_10]" and m2.restore(masked10) == ten_ips
    print(f"  [{'PASS' if ok10 else 'FAIL'}] [IP_1]..[IP_10] round-trip (longest token wins over prefix)")
    if not ok10:
        failures += 1

    # 4b. single pass: a mapped value that itself looks like a token is not re-expanded
    m3 = Mirror(compiled)
    m3.token_to_value = {"[IP_1]": "198.51.100.7", "[EMAIL_1]": "[IP_1]", "[EMAIL_2]": "x[IP_12]y"}
    out3 = m3.restore("[EMAIL_1] and [EMAIL_2] and [IP_1]")
    want3 = "[IP_1] and x[IP_12]y and 198.51.100.7"
    ok3 = out3 == want3
    print(f"  [{'PASS' if ok3 else 'FAIL'}] single-pass restore (restored token-like text is not expanded again)")
    if not ok3:
        print(f"         got: {out3!r}  want: {want3!r}")
        failures += 1

    # 4c. no map -> restore returns None (JS: toast, output untouched)
    m4 = Mirror(compiled)
    ok4 = m4.restore("[IP_1]") is None
    print(f"  [{'PASS' if ok4 else 'FAIL'}] restore with empty map is refused (no mapping in memory)")
    if not ok4:
        failures += 1

    # 4d. exclusion removes the value from the restore map
    m5 = Mirror(compiled)
    m5.mask("mail alice.demo@example.test")
    had = "[EMAIL_1]" in m5.token_to_value
    m5.remove_value_from_map("alice.demo@example.test")
    ok5 = had and not m5.token_to_value
    print(f"  [{'PASS' if ok5 else 'FAIL'}] excluding a value removes its token from the restore map")
    if not ok5:
        failures += 1
    print()

    # --- summary ----------------------------------------------------------- #
    print("=" * 78)
    if failures:
        print(f"RESULT: FAIL — {failures} failing check(s)")
        print("=" * 78)
        return 1
    print(f"RESULT: PASS — {passed}/{len(cases)} sample cases + static/robustness checks")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
