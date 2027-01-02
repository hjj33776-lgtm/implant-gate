# 임플란트 문턱 (IMPLANT GATE)

65세 이상 완전 무치악 임플란트 급여 판정·본인부담 계산기.
**2027-01-01 확인 · 확정 고시 제2026-297호(2027-01-01 시행)** — 보건복지부 고시 제2026-297호(2026-12-30 발령, 2027-01-01 시행)로 확정된 치과임플란트 급여기준과 2026년 공시 수가를 바탕으로 한 참고용 도구입니다.

- 배포 주소: https://implant.pickteller.com/ (CNAME `implant.pickteller.com` → 카페24 별칭 CNAME → GitHub Pages, Enforce HTTPS)
- 구 주소 https://hjj33776-lgtm.github.io/implant-gate/ → 301 → https://implant.pickteller.com/
- 저장소: `hjj33776-lgtm/implant-gate`
- 패밀리 바 24칩(23개 도구 + 허브) — 모든 딸깍공방 도구 저장소와 같은 순서, 이 사이트 칩이 `is-here`.
- 허브 `pickteller.com` 22번째 카드(`임플란트문턱`, 돌봄·복지, NEW)로 편입.

## 핵심 기준 (확인일 2027-01-01 KST)

| 항목 | 내용 |
|---|---|
| 시행 | 2027-01-01 진료분부터(확정 고시 제2026-297호, 1단계 진단·치료계획 시작일 기준). 의료급여 수급자는 2027-02-01부터(고시 제2026-309호) |
| 대상 | 만 65세 이상 건강보험 가입자·피부양자, 위턱 또는 아래턱 한쪽 완전 무치악(2027년 만 65세는 1962년생까지) |
| 개수 | 위·아래 합산 1인당 평생 2개(기존 사용 개수 반영, 의학적 중단은 미포함) |
| 본인부담률 | 일반 30% / 차상위 C 10%·E·F 20% / 의료급여 1종 10%·2종 20% (종별·입원외래 무관, 본인부담상한제 제외) |
| 완전틀니 | 건강보험 급여일부터 7년 경과 후 대상(예외 2 — 의학적 소견·천재지변) |
| 사전등록 | 2027-01-01부터는 시술 전 사전등록을 마친 뒤 시작한 시술만 급여(의료급여 수급권자는 시·군·구 등록) |
| 급여 재료 | 분리형 식립재료(고정체·지대주), PFM 또는 지르코니아 크라운(2025-02-01 확대) |
| 비급여 | 오버덴처 전 과정, 뼈이식·상악동거상술·잇몸치료, 맞춤형 지대주, 관골/일체형, PFM·지르코니아 외 보철 등 |
| 소급 | 2027-01-01 이전 시작 시 소급 없음. 환자 개인 사유로 다른 요양기관에서 1단계 재진단 시 전액 본인부담(환자 요청 이동은 1회 한정) |
| 2026 수가 | 치과의원 1,351,040원(30% 405,100원) / 치과병원 1,409,790원(30% 422,700원) · 행위료 기준, 재료비 별도 |
| 2027 수가 | 점수당 단가 101.1원→103.5원(고시 제2026-217호, 2027-01-01 시행) → 실제 금액 변동 가능 |
| 같은 고시 | 광중합형 복합레진 급여 만 5~12세→13세(2027-01-01, 1인당 약 22만 원 경감 추산) |

### 확정 고시 상태

- 보건복지부 **고시 제2026-297호** 「요양급여의 적용기준 및 방법에 관한 세부사항」 일부개정(2026-12-30 발령, **2027-01-01 시행**)으로 찬11 치과임플란트 급여대상이 ‘부분 무치악’에서 **‘완전 무치악 또는 부분 무치악’**으로 확대됨.
- 같은 고시에서 환자의 개인적인 사유로 다른 요양기관에서 1단계 진단·치료계획을 다시 받으면 그 요양급여비용을 **전액 본인부담**하는 조항이 신설되고, 차13다 광중합형 복합레진 급여대상이 **만 5~13세**로 확대됨.
- 의료급여 수급권자는 전산 개발 일정으로 **2027-02-01**부터 시행 예정(고시 제2026-309호).
- 화면 상단·판정 결과·푸터·출처에 `확정 고시 제2026-297호 · 2027-01-01 시행`, `확인일 2027-01-01`을 표시한다. OG 이미지(`assets/og.png`)도 같은 라벨로 생성한다.
- 아직 모르는 것: 2027년 새 수가가 적용된 실제 본인부담 총액, 재료비 포함 평균 총액.

## 구성

- `index.src.html` — 원본 HTML(본문·FAQ·출처·인라인 히어로 SVG)
- `assets/app.css` — 딥 틸·민트·소프트 웜 디자인, 반응형(320~1440), 강제 다크 방어, 인쇄
- `assets/app.js` — 판정·본인부담·7년 날짜·비급여 견적·체크리스트·복사
- `build.py` — 공방 공통 안내 레이어(`pf_mate`)·브랜드 마크·manifest·robots·sitemap 생성
- `tools/make_icons.py` — 파비콘 SVG에서 PNG 아이콘·OG 이미지 생성
- `verify.py` — 자체 검수(로컬/`--live`)
- `tools/live_shots.py` — 라이브 필수 스크린샷 4장

## 빌드·검수

```bash
python3 work/venture/implant_gate/build.py
python3 work/venture/implant_gate/tools/make_icons.py
python3 work/venture/implant_gate/verify.py            # LOCAL
python3 work/venture/implant_gate/verify.py --live     # LIVE
python3 work/venture/implant_gate/tools/live_shots.py
```

`verify.py` 검사 범위:
- 정적: 자리표시자, SEO/JSON-LD, 필수 문구·고지, 공식 출처 링크, 패밀리 바 24칩·CNAME, 색 대비, manifest·robots·sitemap·아이콘
- 엔진: `calc` 2×4×3×5×2×3×6 = **4,320건** 전수 대조, 부담률·종별 단가 8건, 7년 날짜 경계·윤년 12건, 판정 5상태, 상수
- 화면: 기본 결과, 65세 미만·부분 무치악·최근 틀니·7년 날짜·소진·부담률·종별·비급여 견적·초기화, 공유 텍스트, 체크리스트 저장·복원, A4 PDF
- 폭: 320/360/390/412/768/1280/1440 — 가로 스크롤 0, 넘침 0, 칩·버튼·패밀리 칩 말줄임 0, 콘솔 오류 0
- 다크모드 390: `prefers-color-scheme: dark`에서도 라이트 테마 유지
- 라이브: HTTPS 200, canonical·robots·sitemap·manifest·아이콘/OG

## 갱신 트리거

2027년 수가표 적용, 의료급여 2027-02-01 시행, 추가 고시가 확인되면:
1. 고시 번호·시행일·문구(대상·7년 기산·본인부담률·재료비·사전등록·재진단)를 원문과 재대조
2. `index.src.html`의 상단·결과·타임라인·출처 라벨과 `build.py`의 `MATE_*` 문구, `tools/make_icons.py`의 OG 라벨 교체
3. 2027 수가 반영 여부 확인 후 `assets/app.js`의 `D.CLINIC`·`D.RATE` 갱신
4. `build.py` → `make_icons.py` → `verify.py` → `--live` → `live_shots.py`
5. 도메인은 이미 `https://implant.pickteller.com/` — `SITE_URL`·CNAME·robots·sitemap 그대로 두고 재빌드

## 공식 출처

- 보건복지부 보도자료 「새해부터 치아 없는 65세 이상 어르신도 임플란트 2개 지원」(2026-12-31): https://www.korea.kr/news/policyNewsView.do?newsId=148979109
- 대한병원협회 고시 개정 안내(제2026-297호, 2026-12-30): https://www.kha.or.kr/kha_home/notice_view.do?articleNo=47973&mode=view
- 보건복지부 보도자료 「2027년부터 치아 없는 어르신에게도 임플란트 2개 지원」(2026-12-30): https://www.korea.kr/briefing/pressReleaseView.do?newsId=156796006
- 대한병원협회 「보험 2026-449」 2027년 의료급여 치과임플란트 급여기준 확대 안내(2026-12-31, 고시 제2026-309호): https://www.kha.or.kr/kha_home/notice_view.do?articleNo=47990&mode=view
- 보건복지부 제15차 건정심 보도자료(2026-09-08): https://www.mohw.go.kr/gallery.es?act=view&bid=0003&list_no=380402&mid=a10505000000&tag=
- 공고 제2026-0914호 행정예고(2026-11-24, 공고문 게재): http://www.kmdianews.com/news/articleView.html?idxno=71515
- 대한병원협회 의견조회(2026-11-25): https://www.kha.or.kr/kha_home/notice_list.do?articleNo=47796&mode=view
- 국가법령정보센터 요양급여 세부사항 제2026-254호: https://www.law.go.kr/admRulInfoP.do?admRulSeq=2100000289388
- 보건복지부 고시 목록: https://www.mohw.go.kr/board.es?bid=0026&mid=a10409020000
- 치의신보 2026 수가(2026-01-07): https://www.dailydental.co.kr/news/article.html?no=136277
- 국가법령정보센터 요양급여비용 내역 제2026-217호(2027-01-01): https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000287058
- 국민건강보험공단 치과임플란트 급여안내: https://www.nhis.or.kr/nhis/policy/wbhada13600m01.do
- 심평원 찬11 치과임플란트 인정기준(고시 제2025-23호): https://www.hira.or.kr/rc/insu/insuadtcrtr/InsuAdtCrtrPopup.do?mtgHmeDd=20250201&mtgMtrRegSno=3&sno=5
- 국민건강보험공단 노인틀니 급여안내: https://www.nhis.or.kr/static/html/wbma/c/wbmac0217.html

## 주의

이 도구는 의료 진단·유인·중개가 아닌 참고용 정보 도구입니다. 특정 치과를 연결하지 않으며, 최종 급여 여부와 금액은 확정 고시·치과 진단·국민건강보험공단(1577-1000) 사전등록 결과로 정해집니다.
