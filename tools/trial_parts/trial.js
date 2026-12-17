  /* ============================================================
     체험판(TRIAL) — 입구 코드 게이트 · 4일 기간 잠금
     ------------------------------------------------------------
     · 받은 코드를 구글 Apps Script(체험 코드 서버)에서 확인한다.
       코드 하나는 기기 2대(PC·폰)까지 묶인다. 세 번째 기기에서는 열리지 않는다.
       두 번째 기기도 첫 사용 시각부터 같은 4일을 쓴다(4일이 늘지 않는다).
     · 그 코드의 첫 사용 시각부터 4일. 4일이 지나면 PNG 저장만 잠근다.
     · 서버에 닿지 않으면 저장해 둔 허가로 그대로 쓸 수 있다(수업 중 와이파이 문제 대비).
     ============================================================ */
  var TRIAL_CFG = window.MAGAZINE_TRIAL || {};
  var TRIAL = {
    apiUrl: String(TRIAL_CFG.apiUrl || '').replace(/\s+/g, ''),
    days: Number(TRIAL_CFG.days) || 4,
    contact: String(TRIAL_CFG.contact || ''),
    contactHref: String(TRIAL_CFG.contactHref || ''),
    licenseKey: 'daon_magazine_trial_license_v1',
    deviceKey: 'daon_magazine_device_v1',
    lic: null,
    locked: false,
    busy: false,
    seq: 0
  };

  TRIAL.dayMs = function(){ return TRIAL.days * 24 * 60 * 60 * 1000; };

  TRIAL.ready = function(){ return /^https?:\/\//i.test(TRIAL.apiUrl); };

  /* 이 브라우저의 기기 ID — 한 번 만들면 계속 같은 값 */
  TRIAL.deviceId = function(){
    var id = '';
    try { id = localStorage.getItem(TRIAL.deviceKey) || ''; } catch(e){}
    if (!id){
      id = 'd-' + TRIAL.rand() + TRIAL.rand();
      try { localStorage.setItem(TRIAL.deviceKey, id); } catch(e){}
    }
    return id;
  };

  TRIAL.rand = function(){
    var s = '';
    try {
      var a = new Uint8Array(6);
      (window.crypto || window.msCrypto).getRandomValues(a);
      for (var i = 0; i < a.length; i++) s += ('0' + a[i].toString(36)).slice(-2);
    } catch(e){
      s = Math.random().toString(36).slice(2, 10);
    }
    return s;
  };

  TRIAL.normalize = function(v){
    return String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  };

  /* 브라우저에 남긴 허가 — 이 기기의 것이고, 만료 시각이 있어야 유효 */
  TRIAL.readLicense = function(){
    var raw = '';
    try { raw = localStorage.getItem(TRIAL.licenseKey) || ''; } catch(e){ return null; }
    if (!raw) return null;
    var obj;
    try { obj = JSON.parse(raw); } catch(e){ return null; }
    if (!obj || !obj.expiresAt || !obj.code) return null;
    if (obj.device !== TRIAL.deviceId()) return null;
    return obj;
  };

  TRIAL.writeLicense = function(obj){
    try { localStorage.setItem(TRIAL.licenseKey, JSON.stringify(obj)); } catch(e){}
  };

  /* 서버 시각 기준으로 남은 기간을 세기 위한 보정 */
  TRIAL.now = function(){ return Date.now() + (TRIAL.lic ? (Number(TRIAL.lic.skew) || 0) : 0); };

  /* ---- 서버 호출 (JSONP: 파일로 열어도·CORS 없이 동작) ---- */
  TRIAL.call = function(params, cb){
    if (!TRIAL.ready()){ cb({ err: 'nourl' }); return; }
    var name = '__magTrial' + (++TRIAL.seq) + '_' + Math.floor(Math.random() * 1e6);
    var script = document.createElement('script');
    var done = false;
    var timer = setTimeout(function(){ finish({ err: 'timeout' }); }, 15000);
    function finish(res){
      if (done) return;
      done = true;
      clearTimeout(timer);
      try { delete window[name]; } catch(e){ window[name] = undefined; }
      if (script.parentNode) script.parentNode.removeChild(script);
      cb(res || { err: 'empty' });
    }
    window[name] = function(res){ finish(res); };
    script.onerror = function(){ finish({ err: 'network' }); };
    params.callback = name;
    params._ = String(Date.now());
    var q = [];
    for (var k in params){
      if (Object.prototype.hasOwnProperty.call(params, k)){
        q.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
      }
    }
    script.src = TRIAL.apiUrl + (TRIAL.apiUrl.indexOf('?') >= 0 ? '&' : '?') + q.join('&');
    document.head.appendChild(script);
  };

  /* ---- 게이트 화면 ---- */
  TRIAL.gateMsg = function(text, kind){
    var el = $('tgMsg');
    if (!el) return;
    el.textContent = text || '';
    el.className = 'tg-msg' + (kind ? ' ' + kind : '');
  };

  TRIAL.busySubmit = function(on){
    var btn = $('tgSubmit'), input = $('tgCode');
    if (btn){ btn.disabled = !!on; btn.textContent = on ? '확인 중…' : '체험 시작'; }
    if (input) input.disabled = !!on;
  };

  TRIAL.openGate = function(){
    var gate = $('trialGate');
    if (!gate) return;
    gate.hidden = false;
    gate.classList.remove('closing');
    document.documentElement.classList.add('trial-gated');
    if (!TRIAL.ready()){
      TRIAL.gateMsg('체험 코드 확인 서버가 아직 연결되지 않았습니다. 잠시 후 다시 열어 주세요.', 'err');
      TRIAL.busySubmit(true);
      return;
    }
    var input = $('tgCode');
    if (input) setTimeout(function(){ try { input.focus(); } catch(e){} }, 120);
  };

  TRIAL.closeGate = function(){
    var gate = $('trialGate');
    if (!gate) return;
    gate.classList.add('closing');
    setTimeout(function(){ gate.hidden = true; gate.classList.remove('closing'); }, 240);
    document.documentElement.classList.remove('trial-gated');
    var input = $('tgCode');
    if (input) input.blur();
  };

  TRIAL.contactTarget = function(){
    if (TRIAL.contactHref) return TRIAL.contactHref;
    var digits = String(TRIAL.contact || '').replace(/[^0-9+]/g, '');
    return digits ? 'tel:' + digits : '';
  };

  TRIAL.paintContact = function(){
    var href = TRIAL.contactTarget();
    var ids = ['tgContact', 'trialBuy'];
    for (var i = 0; i < ids.length; i++){
      var a = $(ids[i]);
      if (!a) continue;
      if (href){ a.href = href; a.hidden = false; }
      else { a.hidden = true; }
    }
    if (!href){
      var note = $('trialModalNote');
      if (note) note.textContent = '정식판 문의는 이 체험판을 보내드린 곳에 연락해 주세요. 정식판은 워터마크 없이 저장되고, 도장마다 따로 쓸 수 있습니다.';
    }
  };

  /* ---- 코드 확인 ---- */
  TRIAL.verify = function(rawCode){
    var code = TRIAL.normalize(rawCode);
    if (code.length < 6){ TRIAL.gateMsg('코드를 다시 확인해 주세요.', 'err'); return; }
    if (!TRIAL.ready()){ TRIAL.gateMsg('체험 코드 확인 서버가 아직 연결되지 않았습니다.', 'err'); return; }
    if (TRIAL.busy) return;
    TRIAL.busy = true;
    TRIAL.busySubmit(true);
    TRIAL.gateMsg('코드를 확인하는 중…', '');
    TRIAL.call({ action: 'verify', code: code, device: TRIAL.deviceId() }, function(res){
      TRIAL.busy = false;
      TRIAL.busySubmit(false);
      if (!res || res.err){
        TRIAL.gateMsg('서버에 연결하지 못했습니다. 인터넷 연결을 확인하고 다시 시도해 주세요.', 'err');
        return;
      }
      if (res.ok && res.status === 'ok'){
        var now = Date.now();
        TRIAL.lic = {
          code: code,
          label: res.label || '',
          device: TRIAL.deviceId(),
          expiresAt: Number(res.expiresAt) || (now + TRIAL.dayMs()),
          skew: (Number(res.serverNow) || now) - now,
          verifiedAt: now
        };
        TRIAL.writeLicense(TRIAL.lic);
        TRIAL.gateMsg('확인됐습니다. 체험을 시작합니다.', 'ok');
        var used = Number(res.devices) || 1;
        var maxD = Number(res.maxDevices) || 2;
        var startToast = (used >= maxD)
          ? '체험 ' + TRIAL.days + '일 시작 · 이제 기기 ' + maxD + '대(PC·폰)에 모두 등록됐습니다'
          : '체험 ' + TRIAL.days + '일 시작 · 같은 코드로 다른 기기 ' + (maxD - used) + '대에 더 열 수 있어요';
        setTimeout(function(){
          TRIAL.closeGate();
          TRIAL.refresh();
          toast(startToast);
        }, 420);
        return;
      }
      if (res.status === 'expired'){
        TRIAL.gateMsg(res.msg || ('이 코드의 체험 ' + TRIAL.days + '일이 끝났습니다.'), 'err');
        return;
      }
      if (res.status === 'already_used'){
        TRIAL.gateMsg(res.msg || '이미 기기 2대(PC·폰)에 등록된 코드입니다.', 'err');
        return;
      }
      TRIAL.gateMsg(res.msg || '코드가 맞지 않습니다. 받으신 코드를 다시 확인해 주세요.', 'err');
    });
  };

  /* ---- 남은 기간 배지 · 만료 잠금 ---- */
  TRIAL.leftText = function(rem){
    if (rem >= 86400000) return '체험 ' + Math.ceil(rem / 86400000) + '일 남음';
    if (rem >= 3600000) return '체험 ' + Math.ceil(rem / 3600000) + '시간 남음';
    return '체험 ' + Math.max(1, Math.ceil(rem / 60000)) + '분 남음';
  };

  TRIAL.setLocked = function(on){
    on = !!on;
    if (TRIAL.locked === on) return;
    TRIAL.locked = on;
    var ids = ['saveBtn', 'saveBtn2'];
    for (var i = 0; i < ids.length; i++){
      var b = $(ids[i]);
      if (!b) continue;
      if (on){
        if (!b.getAttribute('data-label')) b.setAttribute('data-label', b.textContent);
        b.textContent = '🔒 저장 잠김';
        b.setAttribute('aria-disabled', 'true');
        b.classList.add('is-locked');
        b.title = '체험 ' + TRIAL.days + '일이 끝나 저장이 잠겼습니다';
      } else {
        var label = b.getAttribute('data-label');
        if (label){ b.textContent = label; b.removeAttribute('data-label'); }
        b.removeAttribute('aria-disabled');
        b.classList.remove('is-locked');
        b.removeAttribute('title');
      }
    }
    var banner = $('trialBanner');
    if (banner) banner.hidden = !on;
  };

  TRIAL.refresh = function(){
    var badge = $('trialBadge');
    if (!TRIAL.lic){ if (badge) badge.hidden = true; return; }
    var rem = TRIAL.lic.expiresAt - TRIAL.now();
    if (rem <= 0){
      TRIAL.setLocked(true);
      if (badge){
        badge.hidden = false;
        badge.className = 'trial-badge ended';
        badge.innerHTML = '<i aria-hidden="true"></i>체험 종료';
      }
      return;
    }
    TRIAL.setLocked(false);
    if (badge){
      badge.hidden = false;
      badge.className = 'trial-badge' + (rem < 86400000 ? ' soon' : '');
      badge.innerHTML = '<i aria-hidden="true"></i>' + TRIAL.leftText(rem);
    }
  };

  /* ---- 만료 안내 모달 ---- */
  TRIAL.showEnded = function(){
    var m = $('trialModal');
    if (!m) return;
    TRIAL.paintContact();
    m.hidden = false;
    document.documentElement.classList.add('trial-open');
    var ok = $('trialOk');
    if (ok) setTimeout(function(){ try { ok.focus(); } catch(e){} }, 60);
  };

  TRIAL.hideEnded = function(){
    var m = $('trialModal');
    if (!m) return;
    m.hidden = true;
    document.documentElement.classList.remove('trial-open');
  };

  /* ---- 앱을 열 때: 저장된 허가가 있으면 바로, 없으면 코드 화면 ---- */
  TRIAL.init = function(){
    TRIAL.paintContact();
    var note = $('trialNote');
    if (note){
      note.innerHTML = '체험판 안내 — 받으신 <b>코드</b>를 넣은 때부터 <b>' + TRIAL.days + '일</b> 동안 표지 6종과 모든 기능을 그대로, 워터마크 없이 저장할 수 있어요. 남은 기간은 오른쪽 위 배지에 나옵니다.';
    }
    TRIAL.lic = TRIAL.readLicense();
    if (TRIAL.lic){
      TRIAL.closeGate();
      TRIAL.refresh();
      TRIAL.recheck();
    } else {
      TRIAL.openGate();
    }
    setInterval(function(){ TRIAL.refresh(); }, 30000);
  };

  /* 6시간 넘게 지난 허가만 서버에 한 번 더 물어본다 — 실패해도 잠그지 않는다 */
  TRIAL.recheck = function(){
    if (!TRIAL.lic || !TRIAL.ready()) return;
    if (Date.now() - (Number(TRIAL.lic.verifiedAt) || 0) < 6 * 60 * 60 * 1000) return;
    TRIAL.call({ action: 'verify', code: TRIAL.lic.code, device: TRIAL.deviceId() }, function(res){
      if (!res || res.err) return;
      if (res.status === 'expired'){
        var nowE = Date.now();
        TRIAL.lic.skew = (Number(res.serverNow) || nowE) - nowE;
        TRIAL.lic.expiresAt = Number(res.expiresAt) || TRIAL.lic.expiresAt;
        TRIAL.lic.verifiedAt = nowE;
        TRIAL.writeLicense(TRIAL.lic);
        TRIAL.refresh();
        return;
      }
      if (res.ok && res.status === 'ok'){
        var now = Date.now();
        TRIAL.lic.expiresAt = Number(res.expiresAt) || TRIAL.lic.expiresAt;
        TRIAL.lic.skew = (Number(res.serverNow) || now) - now;
        TRIAL.lic.verifiedAt = now;
        TRIAL.writeLicense(TRIAL.lic);
        TRIAL.refresh();
      }
    });
  };

  TRIAL.wire = function(){
    var form = $('tgForm');
    if (form) form.addEventListener('submit', function(e){
      e.preventDefault();
      TRIAL.verify($('tgCode') ? $('tgCode').value : '');
    });
    var input = $('tgCode');
    if (input) input.addEventListener('input', function(){
      var pos = input.value.length;
      input.value = input.value.toUpperCase();
      try { input.setSelectionRange(pos, pos); } catch(e){}
    });
    var openers = ['trialBannerBtn'];
    for (var i = 0; i < openers.length; i++){
      if ($(openers[i])) $(openers[i]).addEventListener('click', TRIAL.showEnded);
    }
    var closers = ['trialOk', 'trialModalClose'];
    for (var j = 0; j < closers.length; j++){
      if ($(closers[j])) $(closers[j]).addEventListener('click', TRIAL.hideEnded);
    }
    var backdrop = document.querySelector('[data-trial-close]');
    if (backdrop) backdrop.addEventListener('click', TRIAL.hideEnded);
    document.addEventListener('keydown', function(e){
      if (e.key === 'Escape' && $('trialModal') && !$('trialModal').hidden) TRIAL.hideEnded();
    });
  };

