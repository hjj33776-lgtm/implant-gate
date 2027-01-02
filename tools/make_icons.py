#!/usr/bin/env python3
"""임플란트 문턱 아이콘(PNG)·OG 이미지 생성 — favicon.svg를 브라우저로 렌더해 PNG로 저장.

사용: python3 work/venture/implant_gate/build.py && python3 work/venture/implant_gate/tools/make_icons.py
"""
from __future__ import annotations

import os
import pathlib

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ.setdefault("FONTCONFIG_FILE", "/workspace/work/venture/fonts.conf")
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SVG = (ASSETS / "favicon.svg").read_text(encoding="utf-8")


def page_html(body: str, w: int, h: int, bg: str = "transparent") -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
  html,body{{margin:0;padding:0;background:{bg};}}
  .box{{width:{w}px;height:{h}px;display:grid;place-items:center;overflow:hidden}}
  .box svg{{width:100%;height:100%;display:block}}
  body{{font-family:"Pretendard Variable",Pretendard,sans-serif;-webkit-font-smoothing:antialiased}}
</style></head><body>{body}</body></html>"""


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=1)

        for size in (192, 512):
            pg.set_viewport_size({"width": size, "height": size})
            pg.set_content(page_html(f'<div class="box" style="width:{size}px;height:{size}px">{SVG}</div>', size, size))
            pg.wait_for_timeout(120)
            pg.screenshot(path=str(ASSETS / f"icon-{size}.png"), omit_background=True,
                          clip={"x": 0, "y": 0, "width": size, "height": size})
            print(f"icon-{size}.png")

        size = 512
        pg.set_viewport_size({"width": size, "height": size})
        inner = int(size * 0.78)
        pg.set_content(page_html(
            f'<div class="box" style="width:{size}px;height:{size}px;background:linear-gradient(150deg,#0B504B,#03211F)">'
            f'<div style="width:{inner}px;height:{inner}px">{SVG}</div></div>', size, size, "#073A37"))
        pg.wait_for_timeout(120)
        pg.screenshot(path=str(ASSETS / "icon-maskable-512.png"), clip={"x": 0, "y": 0, "width": size, "height": size})
        print("icon-maskable-512.png")

        size = 180
        pg.set_viewport_size({"width": size, "height": size})
        inner = int(size * 0.92)
        pg.set_content(page_html(
            f'<div class="box" style="width:{size}px;height:{size}px;background:#073A37">'
            f'<div style="width:{inner}px;height:{inner}px">{SVG}</div></div>', size, size, "#073A37"))
        pg.wait_for_timeout(120)
        pg.screenshot(path=str(ASSETS / "apple-touch-icon.png"), clip={"x": 0, "y": 0, "width": size, "height": size})
        print("apple-touch-icon.png")

        og = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#03211F;
  font-family:"Pretendard Variable",Pretendard,sans-serif;-webkit-font-smoothing:antialiased}}
.wrap{{position:relative;width:1200px;height:630px;padding:56px 66px;box-sizing:border-box;color:#D9EBE6;
  background:
    radial-gradient(85% 120% at 100% 0%,rgba(102,229,204,.24),transparent 55%),
    radial-gradient(70% 100% at 0% 100%,rgba(255,231,180,.11),transparent 60%),
    linear-gradient(151deg,#0A4B47,#073A37 56%,#03211F);overflow:hidden}}
.line{{position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,#66E5CC,#FFE7B4,transparent)}}
.brand{{display:flex;align-items:center;gap:15px;position:relative}}
.brand svg{{width:68px;height:68px}}
.brand b{{display:block;font-size:30px;font-weight:820;letter-spacing:-.03em;line-height:1.1;color:#fff}}
.brand i{{display:block;font-style:normal;font-size:12px;letter-spacing:.2em;color:#8CEBD8;font-weight:720;margin-top:5px}}
.pre{{position:absolute;right:66px;top:66px;display:inline-flex;align-items:center;gap:8px;padding:10px 18px;border-radius:999px;background:#FFE7B4;color:#553402;font-size:16px;font-weight:820}}
h1{{position:relative;margin:34px 0 0;font-size:64px;line-height:1.1;letter-spacing:-.05em;font-weight:840;color:#fff}}
h1 em{{font-style:normal;color:#8AEFDB;text-shadow:0 0 34px rgba(102,229,204,.26)}}
p{{position:relative;margin:18px 0 0;font-size:19px;color:#B9D8D1;letter-spacing:-.025em;line-height:1.52;max-width:570px}}
.chips{{position:absolute;left:66px;bottom:54px;display:flex;gap:10px}}
.chip{{font-size:15px;font-weight:700;color:#DCEFEA;background:rgba(255,255,255,.075);
  border:1px solid rgba(255,255,255,.16);border-radius:999px;padding:9px 16px;letter-spacing:-.01em}}
.panel{{position:absolute;right:64px;top:154px;width:374px;border-radius:25px;padding:24px 24px 22px;
  background:rgba(10,73,68,.8);border:1px solid rgba(102,229,204,.36);box-shadow:0 30px 60px -30px rgba(0,0,0,.7)}}
.panel .ph{{display:flex;justify-content:space-between;align-items:baseline;color:#BEDDD5;font-size:14px;font-weight:680}}
.panel .ph b{{font-size:22px;color:#FFE7B4;font-weight:800;letter-spacing:-.03em}}
.row{{display:grid;grid-template-columns:96px 1fr 52px;gap:10px;align-items:center;margin-top:17px}}
.row span{{font-size:13.5px;color:#DCEFEA;font-weight:660}}
.row i{{height:14px;border-radius:99px;background:rgba(255,255,255,.09);display:block;position:relative;overflow:hidden}}
.row i:after{{content:"";position:absolute;left:0;top:0;bottom:0;border-radius:99px;width:var(--w)}}
.row.r1 i:after{{background:linear-gradient(90deg,#79E9D4,#24B99B)}}
.row.r2 i:after{{background:linear-gradient(90deg,#FFE1A3,#D99A2B)}}
.row.r3 i:after{{background:linear-gradient(90deg,#8CEBD8,#3DBBA6)}}
.row em{{font-style:normal;text-align:right;font-size:13.5px;font-weight:760;color:#fff}}
.total{{margin-top:20px;padding-top:15px;border-top:1px solid rgba(255,255,255,.12);display:flex;justify-content:space-between;align-items:baseline}}
.total span{{font-size:13.5px;color:#BEDDD5;font-weight:660}}
.total b{{font-size:28px;color:#FFE7B4;font-weight:830;letter-spacing:-.03em}}
.foot{{position:absolute;right:64px;bottom:36px;font-size:12.5px;color:#7FAFA4;font-weight:600}}
</style></head><body><div class="wrap">
<div class="line"></div>
<div class="brand">{SVG}<span><b>임플란트 문턱</b><i>IMPLANT GATE</i></span></div>
<div class="pre">확정 고시 제2026-297호 · 2027-01-01 시행</div>
<h1>이가 없어도,<br><em>2개는 문턱을 넘습니다</em></h1>
<p>65세 이상 · 위턱 또는 아래턱 완전 무치악<br>3개만 고르면 대상 여부와 예상 본인부담까지</p>
<div class="chips"><span class="chip">평생 2개</span><span class="chip">의원 40만 5,100원</span><span class="chip">완전틀니 7년</span></div>
<div class="panel">
  <div class="ph"><span>2026 수가 · 일반 30%</span><b>2개 810,200원</b></div>
  <div class="row r1"><span>나이</span><i style="--w:100%"></i><em>65세+</em></div>
  <div class="row r2"><span>빈 턱</span><i style="--w:72%"></i><em>한쪽</em></div>
  <div class="row r3"><span>평생 한도</span><i style="--w:100%"></i><em>2개</em></div>
  <div class="total"><span>재료비·비급여 별도</span><b>행위료 기준</b></div>
</div>
<div class="foot">확인일 2027-01-01 · 확정 고시 제2026-297호 · 2027-01-01 시행 · 참고용</div>
</div></body></html>"""
        pg.set_viewport_size({"width": 1200, "height": 630})
        pg.set_content(og)
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(ASSETS / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        print("og.png")
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
