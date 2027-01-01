/* 임플란트 문턱 IMPLANT GATE — 판정·본인부담 계산 엔진
   확정 고시 제2026-297호(2026-12-30 발령, 2027-01-01 시행) 기준 · 확인일 2027-01-01 */
(function () {
  'use strict';

  var D = {
    AS_OF: '2027-01-01',
    START: '2027-01-01',
    CONFIRM_DATE: '2027-01-01',
    MAX_LIFE: 2,
    DENTURE_YEARS: 7,
    RATE: {
      general: { label: '일반 가입자', short: '일반 30%', rate: 30, sub: '건강보험 가입자·피부양자' },
      cs_c: { label: '차상위 희귀난치(C)', short: '차상위 C 10%', rate: 10, sub: '차상위 희귀난치성질환' },
      cs_ef: { label: '차상위 만성(E·F)', short: '차상위 E·F 20%', rate: 20, sub: '차상위 만성질환 등' },
      med1: { label: '의료급여 1종', short: '의료급여 1종 10%', rate: 10, sub: '의료급여 수급권자' },
      med2: { label: '의료급여 2종', short: '의료급여 2종 20%', rate: 20, sub: '의료급여 수급권자' }
    },
    CLINIC: {
      clinic: { label: '치과의원', fee: 1351040, pay30: 405100 },
      hospital: { label: '치과병원', fee: 1409790, pay30: 422700 }
    },
    TEETH: {
      upper: { label: '위턱만', phrase: '위턱 완전 무치악', sub: '윗니가 하나도 없어요' },
      lower: { label: '아래턱만', phrase: '아래턱 완전 무치악', sub: '아랫니가 하나도 없어요' },
      both: { label: '위·아래 모두', phrase: '위·아래 모두 완전 무치악', sub: '양쪽 다 치아가 없어요' },
      partial: { label: '일부 남아 있음', phrase: '부분 무치악', sub: '기존 부분 무치악 기준' }
    },
    DENTURE: {
      none: { label: '없음', phrase: '완전틀니 급여 이력 없음' },
      old: { label: '7년 지남', phrase: '완전틀니 7년 경과' },
      recent: { label: '최근 7년 내', phrase: '완전틀니 7년 미경과' }
    }
  };

  function num(v) {
    if (v === '' || v === null || typeof v === 'undefined') return 0;
    var n = Number(v);
    return Number.isFinite(n) ? n : 0;
  }
  function clampInt(v, lo, hi, fallback) {
    var n = Math.round(num(v));
    if (n < lo) return fallback === undefined ? lo : fallback;
    if (n > hi) return hi;
    return n;
  }
  function pick(obj, key, fallback) {
    return Object.prototype.hasOwnProperty.call(obj, key) ? key : fallback;
  }
  function floor100(n) {
    return Math.floor(Math.max(0, n) / 100) * 100;
  }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function parseYmd(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(s || ''))) return null;
    var p = String(s).split('-').map(Number);
    var d = new Date(Date.UTC(p[0], p[1] - 1, p[2]));
    if (d.getUTCFullYear() !== p[0] || d.getUTCMonth() !== p[1] - 1 || d.getUTCDate() !== p[2]) return null;
    return { y: p[0], m: p[1], d: p[2] };
  }
  function isoFrom(y, m, d) { return y + '-' + pad2(m) + '-' + pad2(d); }
  function addYears(s, years) {
    var p = parseYmd(s);
    if (!p) return '';
    var y = p.y + years;
    var m = p.m;
    var maxDay = new Date(Date.UTC(y, m, 0)).getUTCDate();
    var d = Math.min(p.d, maxDay);
    return isoFrom(y, m, d);
  }
  function maxYmd(a, b) { return a >= b ? a : b; }

  /* 완전틀니 급여일 → 7년 경과일·시작 가능일. 오늘(2027-01-01) 이후 날짜는 무효. */
  function dateInfo(dateStr) {
    var p = parseYmd(dateStr);
    if (!p) return null;
    if (dateStr > D.AS_OF) return null;
    var anniv = addYears(dateStr, D.DENTURE_YEARS);
    var passed = anniv <= D.AS_OF;
    return {
      date: dateStr,
      anniversary: anniv,
      passed: passed,
      canStart: maxYmd(D.START, anniv)
    };
  }

  /* 2026년 공시 30% 본인부담금을 기준으로 부담률에 맞춰 100원 미만 절사한 추정치. */
  function oneCost(clinicKey, rateKey) {
    clinicKey = pick(D.CLINIC, clinicKey, 'clinic');
    rateKey = pick(D.RATE, rateKey, 'general');
    var base = D.CLINIC[clinicKey].pay30;
    var rate = D.RATE[rateKey].rate;
    if (rate === 30) return base;
    return floor100(base * rate / 30);
  }

  function calc(st) {
    st = st || {};
    var age = st.age === 'under' ? 'under' : '65';
    var teeth = pick(D.TEETH, st.teeth, 'upper');
    var denture = pick(D.DENTURE, st.denture, 'none');
    var rateKey = pick(D.RATE, st.rate, 'general');
    var clinicKey = pick(D.CLINIC, st.clinic, 'clinic');
    var used = clampInt(st.used, 0, D.MAX_LIFE, 0);
    var extraMan = Math.max(0, num(st.extra));
    var extraWon = Math.round(extraMan * 10000);
    var dinfo = dateInfo(st.dentureDate);
    if (dinfo) {
      denture = dinfo.passed ? 'old' : 'recent';
    }

    var remaining = Math.max(0, D.MAX_LIFE - used);
    var ageOk = age === '65';
    var complete = teeth !== 'partial';
    var status;
    if (!ageOk) status = 'underage';
    else if (remaining === 0) status = 'exhausted';
    else if (!complete) status = 'existing';
    else if (denture === 'recent') status = 'waiting';
    else status = 'eligible';

    var payableCount = (status === 'eligible' || status === 'existing' || status === 'waiting') ? remaining : 0;
    var unit = oneCost(clinicKey, rateKey);
    var rate = D.RATE[rateKey].rate;
    var fee = D.CLINIC[clinicKey].fee;
    var covered = unit * payableCount;
    var gross = fee * payableCount;
    var totalEstimate = covered + extraWon;
    var eligibleFrom = D.START;
    if (dinfo) eligibleFrom = dinfo.canStart;
    else if (denture === 'old') eligibleFrom = D.START;
    else if (denture === 'recent') eligibleFrom = '';

    return {
      age: age, teeth: teeth, denture: denture, dentureDate: st.dentureDate || '',
      rateKey: rateKey, clinicKey: clinicKey, used: used, extraMan: extraMan, extraWon: extraWon,
      remaining: remaining, status: status, payableCount: payableCount,
      unit: unit, rate: rate, fee: fee, covered: covered, gross: gross,
      totalEstimate: totalEstimate, eligibleFrom: eligibleFrom,
      dinfo: dinfo, complete: complete
    };
  }

  function won(n) {
    return Math.round(num(n)).toLocaleString('ko-KR') + '원';
  }
  function manwon(n) {
    var v = num(n) / 10000;
    return (Math.round(v * 100) / 100).toLocaleString('ko-KR', { maximumFractionDigits: 2 }) + '만원';
  }
  function wonShort(n) {
    var w = Math.round(num(n));
    var man = Math.floor(w / 10000);
    var rest = w % 10000;
    if (man === 0) return rest.toLocaleString('ko-KR') + '원';
    if (rest === 0) return man.toLocaleString('ko-KR') + '만원';
    return man.toLocaleString('ko-KR') + '만 ' + rest.toLocaleString('ko-KR') + '원';
  }
  function prettyDate(s) {
    var p = parseYmd(s);
    if (!p) return s || '';
    return p.y + '년 ' + p.m + '월 ' + p.d + '일';
  }

  /* ── DOM ─────────────────────────────────── */
  function $(id) { return document.getElementById(id); }
  function setText(id, t) { var e = $(id); if (e) e.textContent = t; }
  function setHTML(id, h) { var e = $(id); if (e) e.innerHTML = h; }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function radioVal(name, fallback) {
    var el = document.querySelector('input[name="' + name + '"]:checked');
    return el ? el.value : fallback;
  }

  function state() {
    return {
      age: radioVal('age', '65'),
      teeth: radioVal('teeth', 'upper'),
      denture: radioVal('denture', 'none'),
      dentureDate: $('denture-date') ? $('denture-date').value : '',
      rate: radioVal('rate', 'general'),
      clinic: radioVal('clinic', 'clinic'),
      used: radioVal('used', '0'),
      extra: $('extra-cost') ? $('extra-cost').value : '0'
    };
  }

  function statusCopy(r) {
    var teethPhrase = D.TEETH[r.teeth].phrase;
    if (r.status === 'underage') {
      return {
        tone: 'coral', tag: '대상 아님', main: '만 65세 <em>미만</em>',
        sub: '임플란트 급여는 <b>만 65세 이상</b>이어야 해요. 1단계 진단·치료계획을 시작하는 날 기준으로 나이를 봐요.'
      };
    }
    if (r.status === 'exhausted') {
      return {
        tone: 'coral', tag: '한도 소진', main: '추가 급여 <em>0개</em>',
        sub: '평생 급여 <b>2개</b>를 이미 받았어요. 이번 개정은 대상을 넓히는 제도이지, 개수를 늘리는 개정이 아니에요.'
      };
    }
    if (r.status === 'existing') {
      return {
        tone: 'green', tag: '기존 기준', main: '기존 기준으로 <em>대상</em>',
        sub: '치아가 일부 남아 있는 <b>부분 무치악</b>은 지금도 급여 대상이에요. 이번 확대 대상은 아니지만 남은 한도 <b>' + r.remaining + '개</b> 안에서 급여 가능해요.'
      };
    }
    if (r.status === 'waiting') {
      var when = r.eligibleFrom ? prettyDate(r.eligibleFrom) + '부터 가능' : '완전틀니 급여 후 7년';
      return {
        tone: 'amber', tag: '7년 조건', main: esc(when),
        sub: '건강보험으로 <b>완전틀니</b>를 받은 경우, 받은 날부터 <b>7년</b>이 지나야 해요. ' +
             (r.dinfo
               ? '7년 경과일은 <b>' + r.dinfo.anniversary + '</b>, 이번 제도 시작일(2027-01-01)과 견줘 더 늦은 날부터 가능해요.'
               : '정확한 틀니 급여일을 ‘7년 계산’에 넣으면 가능 시점을 알려드려요.')
      };
    }
    return {
      tone: 'green', tag: r.complete ? '확정 고시 기준' : '기존 기준',
      main: '가능성 있음 <em>최대 ' + r.remaining + '개</em>',
      sub: '만 65세 이상 · <b>' + esc(teethPhrase) + '</b> · <b>' + esc(D.DENTURE[r.denture].phrase) + '</b> 조건을 충족해요. 확정 고시(제2026-297호) 기준이며, 최종 대상·금액은 치과 진단과 공단 사전등록 결과로 정해져요.'
    };
  }

  function render() {
    var st = state();
    var r = calc(st);
    var sc = statusCopy(r);

    var verdict = $('verdict');
    if (verdict) verdict.setAttribute('data-tone', sc.tone);
    setHTML('v-main', sc.main);
    setHTML('v-sub', sc.sub);
    setText('v-tag', sc.tag);

    var chips = [
      '<span class="pre">확정 고시 제2026-297호 · 2027-01-01 시행</span>',
      '<span>' + (r.age === '65' ? '만 65세 이상' : '만 65세 미만') + '</span>',
      '<span>' + esc(D.TEETH[r.teeth].phrase) + '</span>',
      '<span>' + esc(D.DENTURE[r.denture].phrase) + '</span>',
      '<span>' + esc(D.RATE[r.rateKey].short) + '</span>',
      '<span>' + esc(D.CLINIC[r.clinicKey].label) + '</span>'
    ];
    setHTML('v-chips', chips.join(''));

    /* KPI */
    setText('k-limit', r.remaining + '개');
    setText('k-limit-s', '평생 2개 − 이미 사용 ' + r.used + '개');
    var costLabel = '예상 본인부담 (행위료)';
    if (r.status === 'waiting') costLabel += ' · 7년 후';
    setText('k-cost-k', costLabel);
    setText('k-cost', wonShort(r.covered));
    setText('k-cost-s', r.payableCount > 0
      ? r.payableCount + '개 × ' + won(r.unit) + ' · 재료비·비급여 별도'
      : '지금 계산되는 급여 본인부담 없음');
    setText('k-rate', r.rate + '%');
    setText('k-rate-s', D.RATE[r.rateKey].label + ' · ' + D.CLINIC[r.clinicKey].label);
    setText('k-gross', wonShort(r.gross));
    setText('k-gross-s', r.payableCount > 0
      ? r.payableCount + '개 × ' + won(r.fee) + ' (2026 수가)'
      : '급여 행위료 0원');

    var extraBox = $('k-extra-box');
    if (extraBox) {
      if (r.extraWon > 0) {
        extraBox.hidden = false;
        setText('k-extra', wonShort(r.totalEstimate));
        setText('k-extra-s', '급여 본인부담 ' + won(r.covered) + ' + 입력한 비급여 견적 ' + won(r.extraWon));
      } else {
        extraBox.hidden = true;
      }
    }

    /* 치과의원 vs 치과병원 */
    var cmp = '';
    ['clinic', 'hospital'].forEach(function (k) {
      var c = D.CLINIC[k];
      var unit = oneCost(k, r.rateKey);
      var sum = unit * r.payableCount;
      cmp += '<article class="cmp-card' + (k === r.clinicKey ? ' is-on' : '') + '">' +
        '<div class="cc-top"><b>' + c.label + '</b>' + (k === r.clinicKey ? '<span>선택</span>' : '') + '</div>' +
        '<strong class="cc-cost">' + wonShort(sum) + '</strong>' +
        '<p class="cc-sub">' + r.payableCount + '개 기준 · 1개 ' + won(unit) + '</p>' +
        '<p class="cc-fee">2026 수가 ' + won(c.fee) + ' × ' + r.rate + '%</p></article>';
    });
    setHTML('cmp-cards', cmp);

    /* 자격별 한눈에(치과의원 기준) */
    var rows = '';
    Object.keys(D.RATE).forEach(function (k) {
      var rt = D.RATE[k];
      var unit = oneCost('clinic', k);
      var sum = unit * r.payableCount;
      rows += '<tr' + (k === r.rateKey ? ' class="is-on"' : '') + ' data-rate="' + k + '">' +
        '<th scope="row"><b>' + esc(rt.label) + '</b><span>' + esc(rt.sub) + '</span></th>' +
        '<td>' + rt.rate + '%</td><td>' + won(unit) + '</td><td><b>' + won(sum) + '</b></td></tr>';
    });
    setHTML('rate-body', rows);

    /* 결과 고지 */
    var notes = [];
    notes.push('<b>재료비는 별도예요.</b> 고정체·지대주 값은 행위료와 따로 산정되고, 본인부담률이 함께 적용돼요. 재료 선택·상한에 따라 금액이 달라져요.');
    notes.push('<b>오버덴처(피개의치)는 전 과정 비급여</b>예요. 뼈이식·상악동거상술·잇몸치료, 맞춤형 지대주 등도 시술 전체 또는 해당 부분이 비급여예요.');
    notes.push('<b>치과임플란트 본인부담금은 본인부담상한제에서 빠져요.</b> 연간 의료비 환급 대상에 넣지 마세요.');
    notes.push('<b>2027-01-01 이전에 1단계 진단·치료계획을 시작하면 소급되지 않아요.</b> 환자의 개인적인 사유로 다른 기관에서 1단계를 다시 받으면 그 비용은 전액 본인부담이에요(환자 요청 이동 1회 한정).');
    notes.push('<b>확정 고시 제2026-297호(2026-12-30 발령, 2027-01-01 시행)가 시행 중이에요.</b> 2027-01-01부터는 시술 전 사전등록을 마친 뒤 시작한 시술만 급여가 돼요. 의료급여 수급권자는 2027-02-01부터 시행 예정이에요.');
    if (r.used > 0) notes.push('<b>이미 급여 임플란트 ' + r.used + '개를 사용</b>한 것으로 계산했어요. 실제 사용 개수는 공단(1577-1000)에서 확인하세요.');
    if (r.status === 'waiting') notes.push('<b>7년 조건</b>은 건강보험으로 완전틀니를 지원받은 완전 무치악 환자에게 적용돼요. 기산일은 치과·공단 급여 이력으로 확인하세요.');
    if (r.extraWon > 0) notes.push('<b>비급여 견적 ' + won(r.extraWon) + '은 입력한 값</b>이에요. 도구가 추정한 금액이 아니며, 급여·비급여 항목을 분리한 견적서가 기준이에요.');
    notes.push('이 결과는 <b>참고용</b>이에요. 공식 서비스가 아니며, 최종 대상·금액은 치과 진단·공단 사전등록으로 정해져요.');
    setHTML('notes', notes.map(function (n) { return '<li>' + n + '</li>'; }).join(''));

    updateChecklist();
    return r;
  }

  /* ── 7년 계산 ─────────────────────────────── */
  function updateDateResult() {
    var input = $('denture-date');
    var out = $('denture-result');
    if (!input || !out) return;
    var v = input.value;
    if (!v) {
      out.textContent = '완전틀니 급여일을 입력하면 7년 경과일과 가능 시점이 나와요.';
      out.className = 'date-out';
      return;
    }
    if (v > D.AS_OF) {
      out.textContent = '오늘(2027-01-01) 이후 날짜예요. 이미 받은 완전틀니 급여일을 입력하세요.';
      out.className = 'date-out warn';
      return;
    }
    var d = dateInfo(v);
    if (!d) {
      out.textContent = '날짜를 YYYY-MM-DD 형식으로 정확히 입력하세요.';
      out.className = 'date-out warn';
      return;
    }
    if (d.passed) {
      out.innerHTML = '<b>7년 경과</b> — 7년 경과일 ' + d.anniversary + '. 이번 제도가 시행되면 <b>' + d.canStart + '</b>부터 가능해요.';
      out.className = 'date-out ok';
    } else {
      out.innerHTML = '<b>아직 7년 전</b> — 7년 경과일 ' + d.anniversary + '. 이번 제도가 시행돼도 <b>' + d.canStart + '</b>부터 가능해요.';
      out.className = 'date-out wait';
    }
  }

  function onDateInput() {
    var input = $('denture-date');
    if (!input) return;
    var d = dateInfo(input.value);
    if (d) {
      var target = document.querySelector('input[name="denture"][value="' + (d.passed ? 'old' : 'recent') + '"]');
      if (target) target.checked = true;
    }
    updateDateResult();
    render();
  }

  /* ── 체크리스트 ───────────────────────────── */
  var CHECK_KEY = 'implant_gate_check_v1';
  var CHECK_ITEMS = 8;
  function getChecks() {
    try { return JSON.parse(localStorage.getItem(CHECK_KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function saveChecks(c) {
    try { localStorage.setItem(CHECK_KEY, JSON.stringify(c)); } catch (e) { /* ignore */ }
  }
  function loadChecks() {
    var c = getChecks();
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      if (el) el.checked = !!c[String(i)];
    }
    updateChecklist();
  }
  function updateChecklist() {
    var n = 0;
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      if (el && el.checked) n++;
    }
    var bar = $('cl-bar-i');
    if (bar) bar.style.width = (n / CHECK_ITEMS * 100) + '%';
    setText('cl-count', n + ' / ' + CHECK_ITEMS + ' 완료');
  }
  function checklistText() {
    var c = getChecks();
    var lines = [];
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      var span = el ? el.closest('label').querySelector('span:last-child') : null;
      var label = span ? (span.innerText || '') : '';
      label = label.replace(/\s+/g, ' ').trim();
      lines.push((c[String(i)] ? '[x] ' : '[ ] ') + label);
    }
    return lines.join('\n');
  }

  function shareText(withChecklist) {
    var st = state();
    var r = calc(st);
    var sc = statusCopy(r);
    var cleanMain = sc.main.replace(/<[^>]+>/g, '');
    var cleanSub = sc.sub.replace(/<[^>]+>/g, '').replace(/&gt;/g, '>').replace(/&lt;/g, '<');
    var lines = [
      '임플란트 문턱 — 치과 상담 전 확인',
      '확인일 2027-01-01 · 확정 고시 제2026-297호 · 2027-01-01 시행',
      '',
      '판정: ' + cleanMain + ' (' + sc.tag + ')',
      cleanSub,
      '',
      '• 나이: ' + (r.age === '65' ? '만 65세 이상' : '만 65세 미만'),
      '• 치아 상태: ' + D.TEETH[r.teeth].phrase,
      '• 완전틀니 급여: ' + D.DENTURE[r.denture].phrase + (r.dinfo ? ' (급여일 ' + r.dinfo.date + ')' : ''),
      '• 이미 받은 급여 임플란트: ' + r.used + '개 / 남은 한도: ' + r.remaining + '개',
      '• 자격: ' + D.RATE[r.rateKey].label + ' · 본인부담률 ' + r.rate + '%',
      '• 치과 종별: ' + D.CLINIC[r.clinicKey].label + ' · 2026 수가 ' + won(r.fee),
      '',
      '예상 본인부담(행위료): ' + won(r.covered) + ' / ' + r.payableCount + '개',
      '급여 행위료 총액: ' + won(r.gross),
      '※ 재료비(고정체·지대주) 별도 · 오버덴처·뼈이식·잇몸치료 비급여 · 본인부담상한제 제외',
      '※ 2027-01-01 이전 1단계 진단·치료계획 시작 시 소급 불가',
      '※ 확정 고시 제2026-297호(2027-01-01 시행). 최종 대상·금액은 치과 진단과 공단 사전등록으로 확인'
    ];
    if (r.extraWon > 0) {
      lines.push('비급여 견적(입력값): ' + won(r.extraWon));
      lines.push('견적 포함 예상 총액: ' + won(r.totalEstimate));
    }
    if (withChecklist) {
      lines.push('', '[치과 상담 전 체크리스트]', checklistText(),
        '',
        '[치과에 물어볼 것]',
        '1. 확정 고시(제2026-297호)대로 시술 전 사전등록을 해 주실 수 있나요? 1단계를 2027-01-01 이후에 시작할 수 있나요?',
        '2. 급여 대상·남은 평생 개수를 공단에서 조회·등록할 수 있나요?',
        '3. 급여와 비급여를 나눠 견적서에 적어 주실 수 있나요?',
        '4. 오버덴처 없이 임플란트+부분틀니로 치료할 수 있나요?');
    }
    return lines.join('\n');
  }

  function toast(msg) {
    var t = $('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toast._tm);
    toast._tm = setTimeout(function () { t.classList.remove('show'); }, 2400);
  }

  function copyText(text, msg) {
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        toast(msg);
      } catch (e) {
        toast('복사가 막혔어요. 길게 눌러 직접 복사해 주세요.');
      }
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { toast(msg); }, fallback);
    } else {
      fallback();
    }
  }

  function init() {
    var form = $('form');
    if (form) {
      form.addEventListener('submit', function (e) { e.preventDefault(); });
      form.addEventListener('change', function (e) {
        if (e.target && e.target.name === 'denture') {
          var di = $('denture-date');
          if (di) { di.value = ''; updateDateResult(); }
        }
        render();
      });
      form.addEventListener('input', function (e) {
        if (e.target && e.target.id === 'extra-cost') render();
      });
    }
    var dateInput = $('denture-date');
    if (dateInput) dateInput.addEventListener('input', onDateInput);

    var reset = $('reset');
    if (reset) reset.addEventListener('click', function () {
      if (form) HTMLFormElement.prototype.reset.call(form);
      var di = $('denture-date');
      if (di) di.value = '';
      updateDateResult();
      render();
      toast('기본 예시값으로 되돌렸어요.');
    });

    document.querySelectorAll('.qchip[data-extra]').forEach(function (b) {
      b.addEventListener('click', function () {
        var el = $('extra-cost');
        if (!el) return;
        el.value = b.getAttribute('data-extra');
        document.querySelectorAll('.qchip[data-extra]').forEach(function (x) {
          x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
        });
        render();
      });
    });
    var ec = $('extra-cost');
    if (ec) ec.addEventListener('input', function () {
      document.querySelectorAll('.qchip[data-extra]').forEach(function (x) {
        x.setAttribute('aria-pressed', x.getAttribute('data-extra') === ec.value ? 'true' : 'false');
      });
    });

    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      if (el) el.addEventListener('change', function () {
        var c = getChecks();
        for (var j = 1; j <= CHECK_ITEMS; j++) {
          var x = $('cl' + j);
          if (x) c[String(j)] = !!x.checked;
        }
        saveChecks(c);
        updateChecklist();
      });
    }
    var clr = $('cl-reset');
    if (clr) clr.addEventListener('click', function () {
      try { localStorage.removeItem(CHECK_KEY); } catch (e) { /* ignore */ }
      for (var j = 1; j <= CHECK_ITEMS; j++) { var x = $('cl' + j); if (x) x.checked = false; }
      updateChecklist();
      toast('체크를 비웠어요.');
    });

    var s1 = $('share-btn'); if (s1) s1.addEventListener('click', function () { copyText(shareText(false), '결과 요약을 복사했어요.'); });
    var s2 = $('share-btn2'); if (s2) s2.addEventListener('click', function () { copyText(shareText(false), '결과 요약을 복사했어요.'); });
    var cc = $('copy-check-btn'); if (cc) cc.addEventListener('click', function () { copyText(shareText(true), '결과와 체크리스트를 복사했어요.'); });
    var cc2 = $('copy-check-btn2'); if (cc2) cc2.addEventListener('click', function () { copyText(shareText(true), '결과와 체크리스트를 복사했어요.'); });
    var p1 = $('print-btn'); if (p1) p1.addEventListener('click', function () { window.print(); });
    var p2 = $('print-btn2'); if (p2) p2.addEventListener('click', function () { window.print(); });

    var pd = $('print-date');
    if (pd) pd.textContent = new Date().toLocaleDateString('ko-KR');
    loadChecks();
    updateDateResult();
    render();
  }

  window.ImplantGate = {
    D: D, calc: calc, oneCost: oneCost, dateInfo: dateInfo, state: state,
    render: render, shareText: shareText, checklistText: checklistText,
    won: won, wonShort: wonShort
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
