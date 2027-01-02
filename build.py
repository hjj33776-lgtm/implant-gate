#!/usr/bin/env python3
"""임플란트 문턱(IMPLANT GATE) 빌드 — index.src.html + assets + 공방 공통 레이어 → index.html.

사용: python3 work/venture/implant_gate/build.py
"""
from __future__ import annotations

import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import pf_mate as M  # noqa: E402
from brand_marks import mark  # noqa: E402

# 커스텀 도메인(implant.pickteller.com) — 카페24 CNAME + GitHub Pages custom domain + Enforce HTTPS.
SITE_URL = "https://implant.pickteller.com/"
HERE = "implant"

# 딸깍공방 패밀리 바 24칩(기존 20개 도구 + 이전수당 + 임플란트 문턱 + AI 성장권 판정기 + 허브).
TOOLS = [
    ("tax", "환급시계", "tax", "TAXCLOCK"),
    ("forms", "서식자판기", "forms", "FORMS"),
    ("quote", "견적방패", "quote", "QUOTE SHIELD"),
    ("payout", "정산저울", "payout", "PAYOUT SCALE"),
    ("seller", "팔면얼마", "seller", "SELLER FEE"),
    ("homeshop", "진짜총액", "homeshop", "REAL PRICE"),
    ("care", "효도영수증", "care", "CARE BENEFIT"),
    ("stay", "요양갈림길", "stay", "CARE FORK"),
    ("pension", "연금 출발선", "pension", "PENSION START"),
    ("chairstack", "ChairStack", "chairstack", "DENTAL STACK"),
    ("lens", "혜택돋보기", "benefit", "BENEFIT LENS"),
    ("saju", "팔자나침반", "saju", "PALJA COMPASS"),
    ("vitals", "건강계기판", "vitals", "VITALS GAUGE"),
    ("imo", "이모딱지", "imo", "IMO DDAKJI"),
    ("exit", "퇴사나침반", "exit", "EXIT COMPASS"),
    ("lighthouse", "간병등대", "lighthouse", "CARE LIGHTHOUSE"),
    ("jeonse", "전세문턱", "jeonse", "JEONSE THRESHOLD"),
    ("customs", "직구통관체크", "customs", "CUSTOMS PASS"),
    ("rental", "보편문턱", "rental", "RENTAL THRESHOLD"),
    ("alba", "알바보험돋보기", "alba", "ALBA INSURANCE"),
    ("relocate", "이전수당", "move", "RELOCATE BENEFIT"),
    ("implant", "임플란트 문턱", "implant", "IMPLANT GATE"),
    ("aipass", "AI 성장권 판정기", "aipass", "AI GROWTH PASS"),
    ("hub", "딸깍공방", "pickteller.com", "PICKTELLER LAB"),
]


def family_bar(indent: str = "    ") -> str:
    rows = [f'{indent}<nav class="pf-family" aria-label="딸깍공방 무료 도구">']
    for key, name, sub, en in TOOLS:
        if key == HERE:
            rows.append(f'{indent}  <a class="pf-tool is-here" aria-current="page" href="./" title="{name} — 임플란트 문턱">')
        elif key == "hub":
            rows.append(f'{indent}  <a class="pf-tool is-hub" target="_blank" rel="noopener" href="https://pickteller.com/" title="딸깍공방 — pickteller.com">')
        else:
            rows.append(f'{indent}  <a class="pf-tool" target="_blank" rel="noopener" href="https://{sub}.pickteller.com/" title="{name} — {sub}.pickteller.com">')
        rows.append(f'{indent}    <span class="pf-mark" aria-hidden="true">{mark(key, 30, suffix="nav")}</span>')
        rows.append(f'{indent}    <span class="pf-txt"><b>{name}</b><i>{en}</i></span>')
        rows.append(f"{indent}  </a>")
    rows.append(f"{indent}</nav>")
    return "\n".join(rows)

MATE_LINE = (
    "나이·빈 턱·완전틀니 이력 <b>세 개</b>만 고르면 2027년 1월부터 내가 급여 문턱을 넘는지, "
    "남은 평생 개수와 2026 수가 기준 예상 본인부담까지 바로 알려드려요. <b>확정 고시 제2026-297호 · 2027-01-01 시행</b>이에요!"
)
MATE_NOTE = (
    "확인일 2027-01-01 — 2027-01-01 진료분부터 65세 이상 완전 무치악도 임플란트 2개 급여. "
    "화면의 판정은 <b>보건복지부 고시 제2026-297호</b>(2026-12-30 발령·2027-01-01 시행), 금액은 <b>2026년 공시 수가</b> 기준이에요. "
    "2027-01-01부터는 <b>시술 전 사전등록</b>을 마친 뒤 시작한 시술만 급여이고, 최종 대상·금액은 치과 진단과 공단 사전등록 결과로 정해져요."
)
MATE_WORDS = [
    ("완전 무치악", "위턱 또는 아래턱 <b>한쪽 턱에 잇몸 위로 올라온 자연치가 하나도 없는 상태</b>. 입 전체에 치아가 없어야 하는 것이 아니에요. 잇몸 속에 뿌리(잔존 치근)가 묻혀 있어도 완전 무치악으로 봐요."),
    ("부분 무치악", "한쪽 턱에 치아가 <b>일부 남아 있는 상태</b>. 지금도 만 65세 이상이면 기존 급여 기준으로 임플란트를 받을 수 있어요. 이번 2027년 확대 대상은 아니에요."),
    ("행정예고", "정부가 규칙을 바꾸기 전에 <b>안을 미리 공개하고 의견을 받는 절차</b>. 이 개정안은 2026-11-24 공고 제2026-0914호로 예고돼 12-18 의견수렴을 거친 뒤, 2026-12-30 고시 제2026-297호로 확정됐어요."),
    ("확정 고시", "행정예고와 의견수렴을 거쳐 보건복지부가 <b>최종 발령하는 공식 기준</b>. 2026-12-30 보건복지부 고시 제2026-297호로 발령돼 2027-01-01 진료분부터 시행 중이에요(확인일 2027-01-01)."),
    ("평생 2개 (위·아래 합산)", "한 사람이 평생 건강보험으로 받을 수 있는 임플란트 개수는 <b>위·아래 턱을 합쳐 2개</b>. 턱마다 2개가 아니고, 위에 1개·아래에 1개를 나눠 심는 것은 가능해요."),
    ("완전틀니 7년 조건", "건강보험으로 완전틀니를 지원받은 완전 무치악 환자는 <b>틀니를 받은 날부터 7년이 지나야</b> 임플란트 급여 대상이 돼요. 7년은 틀니 급여 교체 주기와 맞춘 것이에요."),
    ("본인부담률", "건강보험이 인정한 요양급여비용 가운데 환자가 내는 비율. 일반 가입자·피부양자 30%, 차상위 C 10%·E·F 20%, 의료급여 1종 10%·2종 20%예요. 치과임플란트는 종별·입원외래 구분이 없어요."),
    ("행위료", "진찰·진단·고정체 식립·보철수복 같은 <b>의료행위의 값</b>. 이 도구의 40만 5,100원은 행위료 기준이에요. 고정체·지대주 같은 <b>재료비는 따로</b> 산정돼요."),
    ("고정체·지대주", "임플란트의 나사(고정체, Fixture)와 연결기둥(지대주, Abutment). <b>행위료와 별도로 산정</b>되고 본인부담률이 함께 적용돼요. 맞춤형 지대주는 비급여예요."),
    ("오버덴처(피개의치)", "임플란트 위에 틀니를 끼워 고정하는 방식. <b>임플란트와 틀니 전 과정이 비급여</b>예요. 급여가 되는 조합은 ‘임플란트 2개 + 부분틀니’예요."),
    ("뼈이식·상악동거상술", "임플란트를 심기 위해 잇몸뼈를 보강하거나 위턱뼈 속 공간을 올리는 부가 시술. <b>비급여</b>이고 치과·상태마다 견적이 달라요."),
    ("본인부담상한제", "연간 본인부담 의료비가 상한액을 넘으면 초과분을 돌려주는 제도. 다만 <b>치과임플란트 본인부담금은 이 계산에서 빠져요</b>."),
    ("사전등록제", "임플란트를 시작하기 전에 치과가 공단에 대상자 등록을 하는 절차. 2027-01-01부터는 <b>사전등록을 마친 뒤 시술을 시작해야만 급여</b>가 돼요. 의료급여 수급권자는 시·군·구에 등록해요."),
    ("부분틀니", "남은 치아나 임플란트를 이용해 빈자리를 채우는 틀니. <b>임플란트와 부분틀니는 중복 급여가 가능</b>해요. 반면 임플란트 급여를 받은 턱에 완전틀니 급여는 함께 받기 어려워요."),
]


def main() -> int:
    src = (ROOT / "index.src.html").read_text(encoding="utf-8")
    css = (ROOT / "assets" / "app.css").read_text(encoding="utf-8")
    js = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
    mate = M.guide(MATE_LINE, note=MATE_NOTE, c1="#0E756E", c2="#66E5CC", sfx="ig") + "\n" + \
        M.words(MATE_WORDS, sfx="ig", c1="#0E756E", lead="어려운 용어 14개를 한 줄로 풀었습니다.")

    out = src
    out = out.replace("__SITE_URL__", SITE_URL)
    out = out.replace("__APP_CSS__", css)
    out = out.replace("__PF_MATE_CSS__", M.CSS)
    out = out.replace("__PF_MOTION__", M.MOTION_JS)
    out = out.replace("__APP_JS__", js)
    out = out.replace("<!--PF_MATE-->", '<div class="pf-mate-wrap no-print">\n' + mate + "\n</div>")
    out = out.replace("<!--PF_BRAND_MARK-->", mark(HERE, 34, suffix="hd"))
    out = out.replace("<!--PF_BRAND_MARK_FOOT-->", mark(HERE, 34, suffix="ft"))
    out = out.replace("<!--PF_FAMILY-->", family_bar())
    for ph in ("__APP_CSS__", "__APP_JS__", "<!--PF_MATE-->", "<!--PF_FAMILY-->", "<!--PF_BRAND_MARK-->",
               "<!--PF_BRAND_MARK_FOOT-->", "__PF_MATE_CSS__", "__SITE_URL__", "__PF_MOTION__"):
        if ph in out:
            raise SystemExit(f"자리표시자 남음: {ph}")
    (ROOT / "index.html").write_text(out, encoding="utf-8")

    # 파비콘은 고유 마크에서 생성(40x40).
    fav = mark(HERE, 40, suffix="fv")
    (ROOT / "assets" / "favicon.svg").write_text(fav, encoding="utf-8")

    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    today = datetime.date.today().isoformat()
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url>\n    <loc>{SITE_URL}</loc>\n    <lastmod>{today}</lastmod>\n'
        '    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>\n</urlset>\n',
        encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "CNAME").write_text("implant.pickteller.com\n", encoding="utf-8")

    manifest = (
        '{\n'
        '  "name": "임플란트 문턱 — 65세 완전 무치악 임플란트 급여 판정·본인부담 계산기",\n'
        '  "short_name": "임플란트 문턱",\n'
        '  "description": "65세 이상 완전 무치악 임플란트 급여 대상과 남은 평생 개수, 완전틀니 7년 조건, 2026 수가 기준 예상 본인부담을 계산합니다. 확정 고시 제2026-297호·2027-01-01 시행·확인일 2027-01-01. 입력값은 서버로 전송되지 않습니다.",\n'
        '  "lang": "ko",\n'
        '  "dir": "ltr",\n'
        '  "start_url": "./",\n'
        '  "scope": "./",\n'
        '  "display": "standalone",\n'
        '  "display_override": ["standalone", "minimal-ui"],\n'
        '  "orientation": "portrait-primary",\n'
        '  "background_color": "#F2F5EF",\n'
        '  "theme_color": "#073A37",\n'
        '  "categories": ["health", "medical", "utilities"],\n'
        '  "icons": [\n'
        '    { "src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },\n'
        '    { "src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },\n'
        '    { "src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" },\n'
        '    { "src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any" }\n'
        '  ]\n'
        '}\n'
    )
    (ROOT / "manifest.webmanifest").write_text(manifest, encoding="utf-8")
    print(f"index.html {len(out)/1024:.1f}KB · 패밀리 칩 {len(TOOLS)}개 · 용어 {len(MATE_WORDS)}개 · SITE_URL {SITE_URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
