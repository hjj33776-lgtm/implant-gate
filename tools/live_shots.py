#!/usr/bin/env python3
"""라이브(https://implant.pickteller.com/) 필수 스크린샷 4장 + 결과 전체.

  screenshots/shot_live_pc_top.png          1280×900 상단 (= shot_implant_domain_pc.png)
  screenshots/shot_implant_domain_pc.png    1280×900 도메인 상단
  screenshots/shot_live_pc_result.png       1280×900 결과 카드
  screenshots/shot_live_mobile_390.png      390×844 모바일 상단 (= shot_implant_mobile_390.png)
  screenshots/shot_implant_mobile_390.png   390×844 도메인 모바일
  screenshots/shot_live_dark_390.png        390×844 다크모드(강제 다크 방어, 상단)
  screenshots/shot_live_dark_390_result.png (보조) 다크모드 결과
  screenshots/shot_live_mobile_390_result.png (보조) 모바일 결과
  screenshots/shot_live_pc_result_full.png  (보조) 결과 카드 전체
"""
import os
import pathlib

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ.setdefault("FONTCONFIG_FILE", "/workspace/work/venture/fonts.conf")
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
URL = "https://implant.pickteller.com/"


def goto(pg):
    last = None
    for _ in range(5):
        try:
            return pg.goto(URL, wait_until="load", timeout=45000)
        except Exception as e:  # noqa: BLE001
            last = e
            pg.wait_for_timeout(2000)
    raise last


def scroll_to_result(pg):
    pg.evaluate("""() => {
      const el = document.getElementById('result');
      const y = el.getBoundingClientRect().top + scrollY - 76;
      window.scrollTo(0, Math.max(0, y));
    }""")


def main() -> int:
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])

        # 1) PC 1280×900 상단
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        goto(pg)
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(SHOTS / "shot_live_pc_top.png"))
        pg.screenshot(path=str(SHOTS / "shot_implant_domain_pc.png"))
        print("pc_top", pg.title(), "scrollWidth", pg.evaluate("document.documentElement.scrollWidth"), "errs", errs[:2])
        ctx.close()

        # 2) PC 1280×900 결과
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        goto(pg)
        pg.wait_for_timeout(1000)
        # 세부 조정·비급여 300만 예시도 한 번 펼쳐 확인
        pg.click("#extra-box > summary")
        pg.click('.qchip[data-extra="300"]')
        pg.wait_for_timeout(250)
        scroll_to_result(pg)
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(SHOTS / "shot_live_pc_result.png"))
        print("pc_result", "scrollY", pg.evaluate("Math.round(scrollY)"), "errs", errs[:2])
        pg.locator("#result").screenshot(path=str(SHOTS / "shot_live_pc_result_full.png"))
        ctx.close()

        # 3) 모바일 390×844
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="ko-KR",
                            is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        goto(pg)
        pg.wait_for_timeout(1100)
        pg.screenshot(path=str(SHOTS / "shot_live_mobile_390.png"))
        pg.screenshot(path=str(SHOTS / "shot_implant_mobile_390.png"))
        pg.evaluate("document.getElementById('result').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(SHOTS / "shot_live_mobile_390_result.png"))
        print("mobile", pg.evaluate("document.documentElement.scrollWidth"), "errs", errs[:2])
        ctx.close()

        # 4) 다크모드 390×844 (강제 다크 방어 → 라이트 유지)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="ko-KR",
                            color_scheme="dark", is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        goto(pg)
        pg.wait_for_timeout(1100)
        pg.screenshot(path=str(SHOTS / "shot_live_dark_390.png"))
        pg.evaluate("document.getElementById('result').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(SHOTS / "shot_live_dark_390_result.png"))
        print("dark", pg.evaluate("getComputedStyle(document.body).backgroundColor"), "errs", errs[:2])
        ctx.close()
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
