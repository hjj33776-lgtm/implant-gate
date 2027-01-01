#!/usr/bin/env python3
"""임플란트 문턱(IMPLANT GATE) 자체 검수 — 정적 문구·고지·엔진 전수 대조·화면 조작·폭·다크모드·인쇄·라이브 자산.

사용:
  python3 work/venture/implant_gate/verify.py                 # 로컬 (index.html + 로컬 서버)
  python3 work/venture/implant_gate/verify.py --live          # https://implant.pickteller.com/
  python3 work/venture/implant_gate/verify.py --live <URL>
"""
from __future__ import annotations

import calendar
import datetime as dt
import functools
import http.server
import json
import math
import os
import pathlib
import re
import socketserver
import sys
import threading
import urllib.request

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ["FONTCONFIG_FILE"] = "/workspace/work/venture/fonts.conf"
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent
PORT = 8983
LIVE = "https://implant.pickteller.com/"
SITE_URL = LIVE
SHOTS = ROOT / "screenshots"


class Report:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def check(self, cond: bool, name: str, detail: str = ""):
        if cond:
            self.passed += 1
        else:
            self.failed.append(f"{name}" + (f" — {detail}" if detail else ""))


# ── 독립 참조 모델 ───────────────────────────────────────────────────────
AS_OF = "2027-01-01"
START = "2027-01-01"
RATE_KEYS = ["general", "cs_c", "cs_ef", "med1", "med2"]
RATE_R = {"general": 30, "cs_c": 10, "cs_ef": 20, "med1": 10, "med2": 20}
CLINIC = {"clinic": (1351040, 405100), "hospital": (1409790, 422700)}
TEETH = ["upper", "lower", "both", "partial"]


def floor100(x: float) -> int:
    return int(math.floor(max(0.0, x) / 100.0) * 100)


def pnum(v) -> float:
    if v is None or v == "":
        return 0.0
    try:
        n = float(v)
    except (TypeError, ValueError):
        return 0.0
    return n if math.isfinite(n) else 0.0


def parse_ymd(s):
    if not isinstance(s, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return None
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def add_years(s: str, years: int):
    p = parse_ymd(s)
    if not p:
        return ""
    y = p.year + years
    d = min(p.day, calendar.monthrange(y, p.month)[1])
    return dt.date(y, p.month, d).isoformat()


def ref_date_info(s):
    p = parse_ymd(s)
    if not p or s > AS_OF:
        return None
    anniv = add_years(s, 7)
    passed = anniv <= AS_OF
    return {"anniversary": anniv, "passed": passed, "canStart": max(START, anniv)}


def ref_one_cost(clinic_key: str, rate_key: str) -> int:
    fee, pay30 = CLINIC.get(clinic_key, CLINIC["clinic"])
    rate = RATE_R.get(rate_key, RATE_R["general"])
    if rate == 30:
        return pay30
    return floor100(pay30 * rate / 30)


def ref_calc(st: dict) -> dict:
    age = "under" if st.get("age") == "under" else "65"
    teeth = st.get("teeth") if st.get("teeth") in TEETH else "upper"
    denture = st.get("denture") if st.get("denture") in ("none", "old", "recent") else "none"
    rate_key = st.get("rate") if st.get("rate") in RATE_KEYS else "general"
    clinic_key = st.get("clinic") if st.get("clinic") in CLINIC else "clinic"
    used_raw = st.get("used", 0)
    try:
        used = int(round(pnum(used_raw)))
    except Exception:  # noqa: BLE001
        used = 0
    if used < 0:
        used = 0
    if used > 2:
        used = 2
    extra_man = max(0.0, pnum(st.get("extra")))
    extra_won = int(math.floor(extra_man * 10000 + 0.5))
    dinfo = ref_date_info(st.get("dentureDate", ""))
    if dinfo:
        denture = "old" if dinfo["passed"] else "recent"
    remaining = max(0, 2 - used)
    age_ok = age == "65"
    complete = teeth != "partial"
    if not age_ok:
        status = "underage"
    elif remaining == 0:
        status = "exhausted"
    elif not complete:
        status = "existing"
    elif denture == "recent":
        status = "waiting"
    else:
        status = "eligible"
    payable = remaining if status in ("eligible", "existing", "waiting") else 0
    unit = ref_one_cost(clinic_key, rate_key)
    fee, _ = CLINIC[clinic_key]
    covered = unit * payable
    gross = fee * payable
    if dinfo:
        eligible_from = dinfo["canStart"]
    elif denture == "old":
        eligible_from = START
    elif denture == "recent":
        eligible_from = ""
    else:
        eligible_from = START
    return {
        "age": age, "teeth": teeth, "denture": denture, "rateKey": rate_key, "clinicKey": clinic_key,
        "used": used, "extraMan": float(extra_man), "extraWon": extra_won, "remaining": remaining,
        "status": status, "payableCount": payable, "unit": unit, "rate": RATE_R[rate_key], "fee": fee,
        "covered": covered, "gross": gross, "totalEstimate": covered + extra_won, "eligibleFrom": eligible_from
    }


# ── 정적 검사 ────────────────────────────────────────────────────────────
def static_checks(html: str, rep: Report):
    rep.check("__SITE_URL__" not in html and "<!--PF_" not in html and "__APP_" not in html and "__PF_" not in html,
              "정적: 자리표시자 전부 치환")
    rep.check(f'<link rel="canonical" href="{SITE_URL}">' in html, "정적: canonical = SITE_URL")
    rep.check('property="og:title"' in html and 'property="og:image"' in html and 'name="twitter:card"' in html,
              "정적: OG·트위터 카드")
    rep.check('"@type":"WebApplication"' in html and '"@type":"FAQPage"' in html, "정적: JSON-LD WebApplication·FAQPage")
    rep.check('rel="manifest" href="manifest.webmanifest"' in html, "정적: manifest 링크")
    rep.check('assets/favicon.svg' in html and 'apple-touch-icon' in html, "정적: 파비콘·애플 아이콘")
    rep.check('id="pf-motion"' in html and 'id="pf-mate"' in html, "정적: 공방 모션·안내 레이어")

    # 패밀리 바 24칩(23개 도구 + 허브) + 커스텀 도메인
    nav = html[html.find('<nav class="pf-family"'):]
    nav = nav[:nav.find("</nav>")]
    chips = re.findall(r'<a class="pf-tool[^"]*"', nav)
    rep.check(len(chips) == 24, "정적: 패밀리 바 24칩", str(len(chips)))
    rep.check(nav.count('class="pf-tool is-here" aria-current="page" href="./"') == 1, "정적: 현재 도구 is-here 1개")
    rep.check('class="pf-tool is-hub"' in nav and "https://pickteller.com/" in nav, "정적: 허브 칩 is-hub")
    for sub in ("tax", "forms", "quote", "payout", "seller", "homeshop", "care", "stay", "pension", "chairstack",
                "benefit", "saju", "vitals", "imo", "exit", "lighthouse", "jeonse", "customs", "rental", "alba"):
        rep.check(f"https://{sub}.pickteller.com/" in nav, f"정적: 패밀리 링크 {sub}")
    rep.check("https://move.pickteller.com/" in nav, "정적: 패밀리 링크 move(이전수당)")
    rep.check('implant.pickteller.com' in html, "정적: 도메인 반영")
    rep.check((ROOT / "CNAME").exists() and (ROOT / "CNAME").read_text(encoding="utf-8").strip() == "implant.pickteller.com",
              "정적: CNAME implant.pickteller.com")
    rep.check('https://pickteller.com/' in html, "정적: 허브 링크")

    # 필수 문구·고지
    must = [
        "확정 고시 제2026-297호 · 2027-01-01 시행", "확정 고시", "확인일 2027-01-01", "고시 제2026-297호", "공고 제2026-0914호",
        "제2026-309호", "2027-02-01", "1962년생", "사전등록 필수", "230만 원",
        "2027-01-01 진료분", "만 65세 이상", "완전 무치악", "위턱 또는 아래턱", "한쪽 턱",
        "평생 2개", "위·아래 합산", "1인당 평생 2개", "7년", "완전틀니", "오버덴처", "피개의치",
        "뼈이식", "상악동거상술", "잇몸치료", "맞춤형 지대주", "재료비", "고정체", "지대주", "별도",
        "본인부담상한제", "소급", "1단계 진단", "치료계획", "다른 치과", "전액 본인부담",
        "일반 30%", "차상위", "의료급여 1종", "2종", "10%", "20%", "종별·입원외래 구분 없이",
        "1,351,040원", "405,100원", "1,409,790원", "422,700원", "810,200원", "845,400원",
        "2026 수가", "2027년", "103.5원", "약 7만 명",
        "광중합형 복합레진", "13세", "22만 원", "308억",
        "부분 무치악", "잔존 치근", "자연치", "PFM", "지르코니아", "분리형",
        "1577-1000", "사전등록", "공식 서비스가 아닌", "참고용", "서버로 전송되지 않아요",
                "치과에 물어볼 4가지", "완전틀니 급여일", "비급여 견적", "치과의원", "치과병원"
    ]
    for m in must:
        rep.check(m in html, f"정적: 문구 '{m}'")

    # 공식 출처 링크
    for u in (
        "https://www.korea.kr/news/policyNewsView.do?newsId=148979109",
        "https://www.korea.kr/briefing/pressReleaseView.do?newsId=156796006",
        "https://www.kha.or.kr/kha_home/notice_view.do?articleNo=47973&amp;mode=view",
        "https://www.kha.or.kr/kha_home/notice_view.do?articleNo=47990&amp;mode=view",
        "https://www.mohw.go.kr/gallery.es?act=view&amp;bid=0003&amp;list_no=380402&amp;mid=a10505000000&amp;tag=",
        "http://www.kmdianews.com/news/articleView.html?idxno=71515",
        "https://www.kha.or.kr/kha_home/notice_list.do?articleNo=47796&amp;mode=view",
        "https://www.law.go.kr/admRulInfoP.do?admRulSeq=2100000289388",
        "https://www.mohw.go.kr/board.es?bid=0026&amp;mid=a10409020000",
        "https://www.dailydental.co.kr/news/article.html?no=136277",
        "https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000287058",
        "https://www.nhis.or.kr/nhis/policy/wbhada13600m01.do",
        "https://www.hira.or.kr/rc/insu/insuadtcrtr/InsuAdtCrtrPopup.do?mtgHmeDd=20250201&amp;mtgMtrRegSno=3&amp;sno=5",
        "https://www.nhis.or.kr/static/html/wbma/c/wbmac0217.html",
    ):
        rep.check(u in html, f"정적: 공식 출처 링크 {u[:62]}")
    for u in ("https://benefit.pickteller.com/", "https://care.pickteller.com/",
              "https://lighthouse.pickteller.com/", "https://pickteller.com/"):
        rep.check(f'href="{u}"' in html, f"정적: 연계 링크 {u}")

    # 구조
    rep.check(html.count("<details") >= 16, "정적: details 접기(FAQ 12 + 세부 3 + 기타)", str(html.count("<details")))
    rep.check('id="more-box"' in html and 'id="date-box"' in html and 'id="extra-box"' in html, "정적: 세부 조정 접기 3개")
    rep.check(html.count('type="radio" name="age"') == 2 and html.count('type="radio" name="teeth"') == 4
              and html.count('type="radio" name="denture"') == 3, "정적: 1차 입력 라디오 2·4·3")
    rep.check(html.count('type="radio" name="rate"') == 5 and html.count('type="radio" name="clinic"') == 2
              and html.count('type="radio" name="used"') == 3, "정적: 세부 입력 라디오 5·2·3")
    rep.check('id="copy-check-btn"' in html and 'id="copy-check-btn2"' in html and 'id="share-btn"' in html
              and 'id="print-btn"' in html, "정적: 체크리스트·요약 복사·인쇄 버튼")
    rep.check(html.count('id="cl') >= 8 and 'id="denture-date"' in html and 'id="extra-cost"' in html,
              "정적: 체크리스트 8·틀니 날짜·비급여 입력")
    rep.check("위터" not in html and "치사임플란트" not in html and "TODO" not in html, "정적: 오타·미완성 표시 없음")

    # 토큰 대비(정적 WCAG)
    def lum(hexs):
        h = hexs.lstrip("#")
        r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

    def cr(a, b):
        la, lb = lum(a), lum(b)
        hi, lo = max(la, lb), min(la, lb)
        return (hi + 0.05) / (lo + 0.05)

    pairs = [("본문/canvas", "#3D5754", "#F2F5EF", 4.5), ("본문/카드", "#3D5754", "#FFFFFF", 4.5),
             ("muted/카드", "#5F7773", "#FFFFFF", 4.5), ("ink/카드", "#0D2928", "#FFFFFF", 7),
             ("teal-deep/민트팔레", "#095651", "#E2F5EF", 4.5), ("amber-deep/앰버팔레", "#6D4506", "#FFF2D8", 4.5),
             ("coral-deep/코랄팔레", "#873221", "#FBEBE7", 4.5), ("hero 본문/딥틸", "#C7DFD9", "#073A37", 4.5),
             ("hero 노트/딥틸", "#9EC3BA", "#073A37", 4.5), ("hero 민트/딥틸", "#8CEBD8", "#073A37", 4.5),
             ("pre-main/앰버", "#553402", "#FFE7B4", 4.5)]
    for name, fg, bg, need in pairs:
        rep.check(cr(fg, bg) >= need, f"정적: 대비 {name} ≥ {need}", f"{cr(fg, bg):.2f}")

    # 동기화 자산·설정
    rep.check((ROOT / ".nojekyll").exists(), "정적: .nojekyll")
    rob = (ROOT / "robots.txt").read_text(encoding="utf-8")
    rep.check("Sitemap: " + SITE_URL + "sitemap.xml" in rob, "정적: robots sitemap")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    rep.check(f"<loc>{SITE_URL}</loc>" in sm, "정적: sitemap loc")
    man = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    rep.check(man.get("name", "").startswith("임플란트 문턱") and man.get("theme_color") == "#073A37"
              and any(i.get("purpose") == "maskable" for i in man.get("icons", []))
              and any(i.get("src") == "assets/favicon.svg" for i in man.get("icons", [])),
              "정적: manifest 이름·테마·아이콘")
    for f in ("assets/icon-192.png", "assets/icon-512.png", "assets/icon-maskable-512.png",
              "assets/apple-touch-icon.png", "assets/og.png", "assets/favicon.svg"):
        rep.check((ROOT / f).exists() and (ROOT / f).stat().st_size > 500, f"정적: 자산 {f}")
    rep.check("implant" in (ROOT.parent / "brand_marks.py").read_text(encoding="utf-8"), "정적: brand_marks 고유 마크 등록")


# ── 엔진 전수 대조 ───────────────────────────────────────────────────────
def engine_checks(pg, rep: Report):
    # ① calc: 나이 2 × 턱 4 × 틀니 3 × 자격 5 × 종별 2 × 사용 3 × 추가 5 = 3,600
    extras = [0, 100, -50, "", "abc", 45.6]
    n = 0
    bad = []
    for age in ("65", "under"):
        for teeth in TEETH:
            for denture in ("none", "old", "recent"):
                for rate in RATE_KEYS:
                    for clinic in ("clinic", "hospital"):
                        for used in (0, 1, 2):
                            for extra in extras:
                                st = {"age": age, "teeth": teeth, "denture": denture, "rate": rate,
                                      "clinic": clinic, "used": used, "extra": extra, "dentureDate": ""}
                                got = pg.evaluate("s => window.ImplantGate.calc(s)", st)
                                exp = ref_calc(st)
                                n += 1
                                for k in ("age", "teeth", "denture", "rateKey", "clinicKey", "used", "extraWon",
                                          "remaining", "status", "payableCount", "unit", "rate", "fee", "covered",
                                          "gross", "totalEstimate", "eligibleFrom"):
                                    if got[k] != exp[k]:
                                        bad.append((st, k, got[k], exp[k]))
                                if abs(got["extraMan"] - exp["extraMan"]) > 1e-9:
                                    bad.append((st, "extraMan", got["extraMan"], exp["extraMan"]))
    rep.check(not bad, f"엔진: calc {n}건 전수 일치", str(bad[:3]))

    # ② 대표값 단언
    r = pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'upper',denture:'none',rate:'general',clinic:'clinic',used:0,extra:0})")
    rep.check(r["status"] == "eligible" and r["remaining"] == 2 and r["unit"] == 405100
              and r["covered"] == 810200 and r["gross"] == 2702080, "엔진: 기본값 의원 2개 81만 200원", str(r))
    r = pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'both',denture:'old',rate:'general',clinic:'hospital',used:1,extra:100})")
    rep.check(r["status"] == "eligible" and r["payableCount"] == 1 and r["unit"] == 422700
              and r["covered"] == 422700 and r["totalEstimate"] == 1422700,
              "엔진: 병원·1개 남음·비급여 100만 → 142만 2,700원", str(r))

    # ③ 부담률별 1개 금액
    expected = {("clinic", "general"): 405100, ("hospital", "general"): 422700,
                ("clinic", "cs_c"): 135000, ("clinic", "med1"): 135000,
                ("clinic", "cs_ef"): 270000, ("clinic", "med2"): 270000,
                ("hospital", "cs_c"): 140900, ("hospital", "cs_ef"): 281800}
    bad = []
    for (c, rk), ev in expected.items():
        got = pg.evaluate("([c,r]) => window.ImplantGate.oneCost(c,r)", [c, rk])
        if got != ev:
            bad.append((c, rk, got, ev))
    rep.check(not bad, "엔진: 부담률·종별 1개 금액 8건", str(bad))

    # ④ 7년 날짜 경계·윤년
    dates = ["2019-12-25", "2019-12-26", "2020-01-01", "2020-01-02", "2023-05-10", "2024-02-29",
             "2026-12-26", "2026-12-27", "2027-01-01", "2027-01-02", "2030-01-01", "2024-02-30", "", "abc"]
    bad = []
    for d in dates:
        got = pg.evaluate("d => window.ImplantGate.dateInfo(d)", d)
        exp = ref_date_info(d)
        if (got is None) != (exp is None):
            bad.append((d, got, exp))
        elif got and (got["anniversary"] != exp["anniversary"] or got["passed"] != exp["passed"]
                      or got["canStart"] != exp["canStart"]):
            bad.append((d, got, exp))
    rep.check(not bad, f"엔진: 7년 날짜 {len(dates)}건 경계·윤년", str(bad[:3]))
    d = pg.evaluate("window.ImplantGate.dateInfo('2020-01-01')")
    rep.check(d["anniversary"] == "2027-01-01" and d["canStart"] == "2027-01-01" and d["passed"] is True,
              "엔진: 2020-01-01 틀니 → 2027-01-01 경과·가능", str(d))
    d = pg.evaluate("window.ImplantGate.dateInfo('2024-02-29')")
    rep.check(d["anniversary"] == "2031-03-01" or d["anniversary"] == "2031-02-28",
              "엔진: 윤년 2024-02-29 + 7년 처리", str(d))

    # ⑤ 판정 상태 전수 — 65미만, 부분, 최근, 소진, 가능
    statuses = {
        "under": pg.evaluate("window.ImplantGate.calc({age:'under',teeth:'upper',denture:'none'}).status"),
        "partial": pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'partial',denture:'none'}).status"),
        "recent": pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'upper',denture:'recent'}).status"),
        "exhausted": pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'upper',denture:'none',used:2}).status"),
        "eligible": pg.evaluate("window.ImplantGate.calc({age:'65',teeth:'lower',denture:'old'}).status")
    }
    rep.check(statuses == {"under": "underage", "partial": "existing", "recent": "waiting",
                           "exhausted": "exhausted", "eligible": "eligible"}, "엔진: 판정 5상태", str(statuses))

    # ⑥ 상수 노출
    d = pg.evaluate("window.ImplantGate.D")
    rep.check(d["AS_OF"] == "2027-01-01" and d["START"] == "2027-01-01" and d["MAX_LIFE"] == 2
              and d["DENTURE_YEARS"] == 7 and d["CONFIRM_DATE"] == "2027-01-01", "엔진: 규정 상수")


# ── 브라우저 검사 ────────────────────────────────────────────────────────
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Q, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def goto_retry(pg, url, **kw):
    last = None
    for _ in range(4):
        try:
            return pg.goto(url, **kw)
        except Exception as e:  # noqa: BLE001
            last = e
            pg.wait_for_timeout(1500)
    raise last


def txt(pg, sel):
    return pg.locator(sel).inner_text()


def browser_checks(base: str, rep: Report, live: bool):
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, locale="ko-KR")
        pg = ctx.new_page()
        errs, hosts = [], set()

        def on_req(r):
            m = re.match(r"https?://([^/]+)", r.url)
            if m:
                hosts.add(m.group(1).split(":")[0])
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", on_req)
        goto_retry(pg, base, wait_until="load")
        pg.wait_for_timeout(1000)

        rep.check(not errs, "브라우저: 콘솔·페이지 오류 0", str(errs[:3]))
        allowed = {"127.0.0.1", "cdn.jsdelivr.net"}
        if live:
            allowed.add(re.match(r"https?://([^/]+)/", base).group(1))
        ext = hosts - allowed
        rep.check(not ext, "브라우저: 외부 요청은 웹폰트뿐", str(sorted(ext)))

        engine_checks(pg, rep)

        # 확정 고시 전 라벨이 상단·결과에 또렷
        rep.check("확정 고시 제2026-297호 · 2027-01-01 시행" in txt(pg, ".pre-main"), "기본: 상단 라벨")
        rep.check("고시 제2026-297호" in txt(pg, "#verdict .vk"), "기본: 결과 라벨")
        rep.check("확정 고시 제2026-297호 · 2027-01-01 시행" in txt(pg, "#v-chips"), "기본: 결과 칩 라벨")

        # 기본 상태·결과
        st0 = pg.evaluate("window.ImplantGate.state()")
        rep.check(st0 == {"age": "65", "teeth": "upper", "denture": "none", "dentureDate": "",
                          "rate": "general", "clinic": "clinic", "used": "0", "extra": "0"},
                  "기본 상태: 65+·위턱·틀니 없음·일반·의원·0개", str(st0))
        rep.check(pg.is_checked("#age-65") and pg.is_checked("#teeth-upper") and pg.is_checked("#denture-none"),
                  "기본: 1차 라디오 선택")
        vm = txt(pg, "#v-main").replace("\n", " ")
        rep.check("가능성 있음" in vm and "최대 2개" in vm, "기본: 판정 '가능성 있음 최대 2개'", vm)
        sub = txt(pg, "#v-sub")
        rep.check("만 65세 이상" in sub and "위턱 완전 무치악" in sub and "조건을 충족" in sub,
                  "기본: 결과 설명", sub[:160])
        rep.check(txt(pg, "#k-limit").strip() == "2개" and "이미 사용 0개" in txt(pg, "#k-limit-s"),
                  "기본: 남은 한도 2개")
        rep.check(txt(pg, "#k-cost").strip() == "81만 200원" and "2개 × 405,100원" in txt(pg, "#k-cost-s")
                  and "재료비" in txt(pg, "#k-cost-s"), "기본: 본인부담 81만 200원", txt(pg, "#k-cost"))
        rep.check(txt(pg, "#k-rate").strip() == "30%" and "일반 가입자" in txt(pg, "#k-rate-s"), "기본: 부담률 30%")
        rep.check(txt(pg, "#k-gross").strip() == "270만 2,080원" and "2개 × 1,351,040원" in txt(pg, "#k-gross-s"),
                  "기본: 급여 행위료 총액 270만 2,080원", txt(pg, "#k-gross"))
        rep.check(pg.locator("#k-extra-box").get_attribute("hidden") is not None, "기본: 비급여 견적 KPI 숨김")

        # 병원 vs 의원·자격표
        cmp = txt(pg, "#cmp-cards")
        rep.check("치과의원" in cmp and "치과병원" in cmp and "81만 200원" in cmp and "84만 5,400원" in cmp,
                  "기본: 의원 81만 200 vs 병원 84만 5,400", cmp.replace("\n", " | ")[:180])
        rep.check(pg.locator("#cmp-cards .cmp-card.is-on").count() == 1, "기본: 선택 종별 카드 1개 강조")
        rep.check(pg.locator("#rate-body tr").count() == 5, "기본: 자격별 표 5행")
        rep.check(pg.locator('#rate-body tr[data-rate="general"]').get_attribute("class") == "is-on",
                  "기본: 일반 자격 행 강조")
        g_row = txt(pg, '#rate-body tr[data-rate="general"]')
        rep.check("30%" in g_row and "405,100원" in g_row and "810,200원" in g_row, "기본: 일반 행 405,100/810,200")
        fn = txt(pg, "#notes")
        for phrase in ("재료비는 별도", "오버덴처", "본인부담상한제", "소급", "확정 고시 제2026-297호", "참고용"):
            rep.check(phrase in fn, f"기본: 결과 고지 — {phrase}")

        # 접기: 세부 조정
        rep.check(pg.locator("#more-box").get_attribute("open") is None, "접기: 세부 조정 기본 닫힘")
        pg.click("#more-box > summary")
        rep.check(pg.locator("#more-box").get_attribute("open") is not None, "접기: 세부 조정 펼침")
        pg.wait_for_timeout(120)

        # 65세 미만
        pg.click('label.opt:has(#age-under)'); pg.wait_for_timeout(160)
        rep.check("만 65세 미만" in txt(pg, "#v-main") and "만 65세 이상" in txt(pg, "#v-sub") and txt(pg, "#k-cost").strip() == "0원",
                  "조작: 65세 미만 → 대상 아님·0원", txt(pg, "#v-main") + " / " + txt(pg, "#k-cost"))
        rep.check("만 65세 미만" in txt(pg, "#v-chips"), "조작: 65세 미만 칩")

        # 부분 무치악
        pg.click('label.opt:has(#age-65)'); pg.click('label.opt:has(#teeth-partial)'); pg.wait_for_timeout(160)
        rep.check("기존 기준으로 대상" in txt(pg, "#v-main") and "부분 무치악" in txt(pg, "#v-sub")
                  and txt(pg, "#k-cost").strip() == "81만 200원", "조작: 부분 무치악 → 기존 기준·2개 금액",
                  txt(pg, "#v-main") + " / " + txt(pg, "#k-cost"))
        rep.check("기존 기준" in txt(pg, "#v-tag"), "조작: 부분 무치악 태그")

        # 최근 완전틀니 → 대기
        pg.click('label.opt:has(#teeth-both)'); pg.click('label.opt:has(#denture-recent)'); pg.wait_for_timeout(160)
        rep.check("완전틀니 급여 후 7년" in txt(pg, "#v-main") and "7년" in txt(pg, "#v-sub")
                  and "7년 후" in txt(pg, "#k-cost-k") and txt(pg, "#k-cost").strip() == "81만 200원",
                  "조작: 최근 틀니 → 7년 대기·예상 금액", txt(pg, "#v-main") + " / " + txt(pg, "#k-cost-k"))
        rep.check("7년 미경과" in txt(pg, "#v-chips"), "조작: 최근 틀니 칩")

        # 7년 계산 상세
        rep.check(pg.locator("#date-box").get_attribute("open") is None, "접기: 7년 계산 기본 닫힘")
        pg.click("#date-box > summary")
        pg.fill("#denture-date", "2023-05-10"); pg.wait_for_timeout(200)
        rep.check("2030년 5월 10일부터 가능" in txt(pg, "#v-main") and "2030-05-10" in txt(pg, "#v-sub"),
                  "조작: 틀니 2023-05-10 → 2030-05-10부터", txt(pg, "#v-main"))
        rep.check("아직 7년 전" in txt(pg, "#denture-result") and "2030-05-10" in txt(pg, "#denture-result")
                  and "wait" in pg.locator("#denture-result").get_attribute("class"), "조작: 7년 계산 대기 문구")
        pg.fill("#denture-date", "2019-01-01"); pg.wait_for_timeout(200)
        rep.check("가능성 있음" in txt(pg, "#v-main") and "2030" not in txt(pg, "#v-main")
                  and pg.is_checked("#denture-old"), "조작: 틀니 2019-01-01 → 7년 경과·가능", txt(pg, "#v-main"))
        rep.check("7년 경과" in txt(pg, "#denture-result") and "ok" in pg.locator("#denture-result").get_attribute("class"),
                  "조작: 7년 계산 경과 문구", txt(pg, "#denture-result"))
        pg.fill("#denture-date", "2027-01-02"); pg.wait_for_timeout(180)
        rep.check("오늘(2027-01-01) 이후" in txt(pg, "#denture-result") and "warn" in pg.locator("#denture-result").get_attribute("class"),
                  "조작: 미래 틀니 날짜 → 경고", txt(pg, "#denture-result"))
        pg.click('label.opt:has(#denture-none)'); pg.wait_for_timeout(150)
        rep.check(pg.input_value("#denture-date") == "" and "완전틀니 급여일을 입력하면" in txt(pg, "#denture-result"),
                  "조작: 틀니 이력 변경 → 날짜 초기화")
        pg.click("#date-box > summary")

        # 이미 받은 개수·소진
        pg.click('label.pill:has(input[name="used"][value="2"])'); pg.wait_for_timeout(160)
        rep.check("추가 급여 0개" in txt(pg, "#v-main") and txt(pg, "#k-cost").strip() == "0원"
                  and txt(pg, "#k-limit").strip() == "0개" and "평생 급여 2개" in txt(pg, "#v-sub"),
                  "조작: 2개 사용 → 추가 0개·0원", txt(pg, "#v-main") + " / " + txt(pg, "#k-cost"))
        rep.check("이미 급여 임플란트 2개를 사용" in txt(pg, "#notes"), "조작: 2개 사용 고지")
        pg.click('label.pill:has(input[name="used"][value="1"])'); pg.wait_for_timeout(160)
        rep.check("최대 1개" in txt(pg, "#v-main") and txt(pg, "#k-cost").strip() == "40만 5,100원"
                  and txt(pg, "#k-limit").strip() == "1개", "조작: 1개 사용 → 최대 1개·40만 5,100원",
                  txt(pg, "#v-main") + " / " + txt(pg, "#k-cost"))

        # 본인부담률·종별
        pg.click('label.pill:has(input[name="rate"][value="med1"])'); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#k-rate").strip() == "10%" and "의료급여 1종" in txt(pg, "#k-rate-s")
                  and txt(pg, "#k-cost").strip() == "13만 5,000원", "조작: 의료급여 1종 10% → 13만 5,000원", txt(pg, "#k-cost"))
        rep.check(pg.locator('#rate-body tr[data-rate="med1"]').get_attribute("class") == "is-on"
                  and "135,000원" in txt(pg, '#rate-body tr[data-rate="med1"]'), "조작: 의료급여 1종 행 강조")
        pg.click('label.pill:has(input[name="clinic"][value="hospital"])'); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#k-cost").strip() == "14만 900원" and "치과병원" in txt(pg, "#k-rate-s")
                  and txt(pg, "#k-gross").strip() == "140만 9,790원", "조작: 병원·1개·10% → 140,900원",
                  txt(pg, "#k-cost") + " / " + txt(pg, "#k-gross"))
        rep.check(pg.locator('#cmp-cards .cmp-card.is-on').inner_text().find("치과병원") >= 0, "조작: 병원 카드 강조")

        # 비급여 견적
        rep.check(pg.locator("#extra-box").get_attribute("open") is None, "접기: 비급여 견적 기본 닫힘")
        pg.click("#extra-box > summary")
        pg.click('.qchip[data-extra="200"]'); pg.wait_for_timeout(180)
        rep.check(pg.input_value("#extra-cost") == "200" and pg.locator("#k-extra-box").get_attribute("hidden") is None
                  and txt(pg, "#k-extra").strip() == "214만 900원", "조작: 비급여 200만 → 견적 포함 214만 900원",
                  txt(pg, "#k-extra"))
        rep.check("비급여 견적 2,000,000원은 입력한 값" in txt(pg, "#notes"), "조작: 비급여 입력값 고지")
        pg.fill("#extra-cost", "-50"); pg.wait_for_timeout(160)
        rep.check(pg.locator("#k-extra-box").get_attribute("hidden") is not None or txt(pg, "#k-extra").strip() == "14만 900원",
                  "조작: 음수 비급여 → 0 처리", txt(pg, "#k-extra"))
        pg.fill("#extra-cost", ""); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#k-extra").strip() == "14만 900원" if pg.locator("#k-extra-box").get_attribute("hidden") is None else True,
                  "조작: 빈 비급여 → 0 처리")

        # 공유 텍스트
        pg.click("#reset"); pg.wait_for_timeout(200)
        rep.check(txt(pg, "#v-main").replace("\n", " ").find("가능성 있음") >= 0 and pg.input_value("#extra-cost") == "0"
                  and pg.input_value("#denture-date") == "" and pg.is_checked("#denture-none")
                  and pg.is_checked("#age-65") and pg.is_checked("#teeth-upper")
                  and pg.is_checked('input[name="rate"][value="general"]'),
                  "조작: 초기화 → 기본값 복원")
        share = pg.evaluate("window.ImplantGate.shareText(false)")
        for needle in ("임플란트 문턱", "확인일 2027-01-01", "확정 고시 제2026-297호 · 2027-01-01 시행", "가능성 있음 최대 2개",
                       "예상 본인부담(행위료): 810,200원", "재료비(고정체·지대주) 별도", "오버덴처·뼈이식·잇몸치료 비급여",
                       "본인부담상한제 제외", "소급 불가"):
            rep.check(needle in share, f"공유: 요약 '{needle}'")

        # 체크리스트
        rep.check(txt(pg, "#cl-count").strip() == "0 / 8 완료", "체크리스트: 초기 0/8")
        pg.click('label.cl-item:has(#cl1)'); pg.click('label.cl-item:has(#cl3)'); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#cl-count").strip() == "2 / 8 완료", "체크리스트: 2/8", txt(pg, "#cl-count"))
        saved = pg.evaluate("localStorage.getItem('implant_gate_check_v1')")
        rep.check(saved is not None and '"1":true' in saved and '"3":true' in saved, "체크리스트: localStorage 저장", str(saved))
        cltxt = pg.evaluate("window.ImplantGate.checklistText()")
        rep.check("[x] 확정 고시 공고 확인" in cltxt and "[x] 만 65세 생일 확인" in cltxt
                  and "[ ] 1단계 진단·치료계획 시작일" in cltxt, "체크리스트: 복사 텍스트 체크 반영", cltxt[:100])
        pg.reload(wait_until="load"); pg.wait_for_timeout(700)
        rep.check(txt(pg, "#cl-count").strip() == "2 / 8 완료" and pg.is_checked("#cl1") and pg.is_checked("#cl3"),
                  "체크리스트: 새로고침 후 유지")
        cc = pg.evaluate("window.ImplantGate.shareText(true)")
        rep.check("[치과 상담 전 체크리스트]" in cc and "[x] 확정 고시 공고 확인" in cc and "[치과에 물어볼 것]" in cc,
                  "체크리스트: 결과+체크리스트 복사 텍스트")
        pg.click("#cl-reset"); pg.wait_for_timeout(150)
        rep.check(txt(pg, "#cl-count").strip() == "0 / 8 완료" and not pg.is_checked("#cl1"), "체크리스트: 비우기")

        # 접근성·링크·이미지
        pg.click("#reset"); pg.wait_for_timeout(120)
        hrefs = pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        bad_links = [h for h in hrefs if not (h.startswith("http") or h.startswith("#") or h == "./")]
        rep.check(not bad_links, "링크: 상대·빈 링크 없음", str(bad_links[:3]))
        imgs = pg.evaluate("[...document.images].map(i=>i.complete && i.naturalWidth>0)")
        rep.check(all(imgs), "이미지: 전부 로드")
        rep.check(pg.locator('svg[role="presentation"]').count() >= 1 and pg.locator('.brand svg').count() >= 1,
                  "접근성: 장식 SVG aria-hidden·역할 확인")
        rep.check(pg.evaluate("document.documentElement.lang") == "ko" and
                  pg.evaluate("document.querySelector('h1') !== null"), "접근성: lang=ko·h1")

        # 인쇄 PDF
        pg.evaluate("document.getElementById('more-box').open = true; document.getElementById('date-box').open = true; document.getElementById('extra-box').open = true")
        pdf = pg.pdf(format="A4", print_background=True, prefer_css_page_size=True)
        rep.check(pdf[:5] == b"%PDF-" and len(pdf) > 30000, "인쇄: A4 PDF 생성", str(len(pdf)))
        (SHOTS / "print_local.pdf").write_bytes(pdf)
        ctx.close()

        # ── 폭 검사 ──
        widths = [320, 360, 390, 412, 768, 1280, 1440]
        for w in widths:
            c = b.new_context(viewport={"width": w, "height": 844 if w < 700 else 900}, device_scale_factor=1,
                              locale="ko-KR", is_mobile=w < 700, has_touch=w < 700)
            q = c.new_page()
            e2 = []
            q.on("console", lambda m: e2.append(m.text) if m.type == "error" else None)
            q.on("pageerror", lambda e: e2.append(str(e)))
            goto_retry(q, base, wait_until="load")
            q.wait_for_timeout(700)
            sw = q.evaluate("document.documentElement.scrollWidth")
            rep.check(sw <= w, f"폭 {w}: 가로 스크롤 0 (scrollWidth {sw})")
            rep.check(not e2, f"폭 {w}: 콘솔 오류 0", str(e2[:2]))
            if w <= 412:
                over = q.evaluate("""(w) => {
                  const allow = el => el.closest('.tbl-wrap,.sources-wrap,.cmp-wrap,.toast');
                  const out = [];
                  for (const el of document.querySelectorAll('main *, footer *, header *')) {
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) continue;
                    if (allow(el)) continue;
                    if (el.closest('.hero-art') || el.closest('.pf-mate') || el.closest('svg')) continue;
                    if (r.right > w + 1.5 || r.left < -1.5) out.push((el.className || el.tagName) + ':' + Math.round(r.left) + '..' + Math.round(r.right));
                  }
                  return out.slice(0, 6);
                }""", w)
                rep.check(not over, f"폭 {w}: 넘침 요소 0", str(over))
            # 칩·버튼·선택지 글자 잘림 0
            ell = q.evaluate("""() => [...document.querySelectorAll('.vchips span,.opt .ol,.opt .os,.pill,.btn,.hero h1 em')]
              .filter(e => e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 4)
              .map(e => (e.className || e.tagName) + ':' + e.textContent.trim().slice(0,18))""")
            rep.check(not ell, f"폭 {w}: 칩·버튼·선택지 말줄임 0", str(ell[:5]))
            rep.check(q.locator(".pf-family .pf-tool").count() == 24, f"폭 {w}: 패밀리 바 24칩 렌더",
                      str(q.locator(".pf-family .pf-tool").count()))
            fell = q.evaluate("""() => [...document.querySelectorAll('.pf-family .pf-txt b, .pf-family .pf-txt i')]
              .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)""")
            rep.check(not fell, f"폭 {w}: 패밀리 칩 말줄임 0", str(fell[:4]))
            if w in (320, 390, 1280, 1440):
                q.screenshot(path=str(SHOTS / f"verify_{w}_top.png"))
            c.close()

        # ── 다크모드(안드로이드 강제 다크) ──
        c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="ko-KR",
                          color_scheme="dark", is_mobile=True, has_touch=True)
        q = c.new_page()
        e3 = []
        q.on("console", lambda m: e3.append(m.text) if m.type == "error" else None)
        q.on("pageerror", lambda e: e3.append(str(e)))
        goto_retry(q, base, wait_until="load")
        q.wait_for_timeout(700)
        bg = q.evaluate("getComputedStyle(document.body).backgroundColor")
        rep.check(bg == "rgb(242, 245, 239)", "다크모드: 강제 다크 방어 — 캔버스 유지", bg)
        panel_bg = q.evaluate("getComputedStyle(document.querySelector('.panel')).backgroundColor")
        rep.check(panel_bg == "rgb(255, 255, 255)", "다크모드: 카드 흰 배경 유지", panel_bg)
        col = q.evaluate("getComputedStyle(document.querySelector('.opt .os')).color")
        rep.check(col == "rgb(61, 87, 84)", "다크모드: 본문 글자색 유지", col)
        sw = q.evaluate("document.documentElement.scrollWidth")
        rep.check(sw <= 390, "다크모드: 가로 스크롤 0", str(sw))
        rep.check(not e3, "다크모드: 콘솔 오류 0", str(e3[:2]))
        # 결과까지 스크롤해 결과 카드도 캡처
        q.evaluate("document.getElementById('result').scrollIntoView({block:'start'})")
        q.wait_for_timeout(350)
        q.screenshot(path=str(SHOTS / "verify_390_dark.png"))
        c.close()
        b.close()


def live_checks(url: str, rep: Report):
    """라이브 자산·헤더·SEO 점검 (HTTP)."""
    for path in ("", "index.html", "manifest.webmanifest", "robots.txt", "sitemap.xml", "assets/favicon.svg",
                 "assets/og.png", "assets/icon-192.png", "assets/icon-512.png", "assets/apple-touch-icon.png"):
        u = url + path
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 verify"})
            with urllib.request.urlopen(req, timeout=30) as r:
                code = r.status
                body = r.read()
            rep.check(code == 200 and len(body) > 20, f"라이브: {path or '/'} 200", str(code))
            if path == "robots.txt":
                rep.check(SITE_URL.encode() in body, "라이브: robots SITE_URL")
            if path == "sitemap.xml":
                rep.check(SITE_URL.encode() in body, "라이브: sitemap SITE_URL")
            if path == "":
                rep.check(f'<link rel="canonical" href="{url}">'.encode() in body, "라이브: canonical = URL")
        except Exception as e:  # noqa: BLE001
            rep.check(False, f"라이브: {path or '/'} 200", str(e))


def main() -> int:
    live = "--live" in sys.argv
    base = LIVE
    if live:
        idx = sys.argv.index("--live")
        if len(sys.argv) > idx + 1 and sys.argv[idx + 1].startswith("http"):
            base = sys.argv[idx + 1]
    rep = Report()
    if live:
        rep.check(re.search(r"^https://", base) is not None, "라이브: HTTPS")
        if not base.endswith("/"):
            base += "/"
        html = urllib.request.urlopen(urllib.request.Request(base, headers={"User-Agent": "Mozilla/5.0 verify"}), timeout=30).read().decode("utf-8")
        rep.check(len(html) > 100000, "라이브: HTML 수신", str(len(html)))
        rep.check(base in html, "라이브: HTML에 자기 URL 포함")
    else:
        srv = serve()
        base = f"http://127.0.0.1:{PORT}/index.html"
        html = (ROOT / "index.html").read_text(encoding="utf-8")

    static_checks(html, rep)
    if live:
        live_checks(base, rep)
    browser_checks(base, rep, live)
    if not live and "srv" in locals():
        srv.shutdown()

    print(f"[{'LIVE' if live else 'LOCAL'}] PASS {rep.passed} / FAIL {len(rep.failed)} — {base}")
    for f in rep.failed:
        print("  FAIL:", f)
    return 0 if not rep.failed else 1


if __name__ == "__main__":
    sys.exit(main())
