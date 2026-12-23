// 새 예루살렘 선교회 — 영상 바로 재생, 자료실 거르기, 찾기
(function () {
  // 방문 통계(GoatCounter) 기록 — 숫자는 화면에 보이지 않고 통계 화면에서만 봅니다
  function track(path, title) {
    var go = function () { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({path: path, title: title || path, event: true}); };
    if (window.goatcounter && window.goatcounter.count) go(); else setTimeout(go, 2500);
  }
  window.__track = track;
  function vtitle(b) { var a = b.closest('.vf-slide'), t = a && a.querySelector('.vf-acts'); return t ? t.getAttribute('data-title') : (b.getAttribute('aria-label') || '').replace(/^영상 재생: /, ''); }

  // 영상 그림을 누르면 그 자리에서 재생
  function embed(b) {
    var id = b.getAttribute('data-yt'), inFeed = !!b.closest('[data-feed]');
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&playsinline=1' + (inFeed ? '&enablejsapi=1' : '');
    f.title = b.getAttribute('aria-label') || '영상';
    f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture';
    f.allowFullscreen = true;
    if (inFeed) {
      f._btn = b;
      f.addEventListener('load', function () {
        try { f.contentWindow.postMessage(JSON.stringify({event: 'listening', id: id}), '*'); } catch (e) {}
      });
    }
    b.replaceWith(f);
    track('재생/' + id, '재생: ' + vtitle(b));
    return f;
  }
  // 넘기는 묶음 안에서 재생 중인 영상을 멈추고 다시 그림으로
  function stopFeeds(scope) {
    (scope || document).querySelectorAll('[data-feed] iframe').forEach(function (f) { if (f._btn) f.replaceWith(f._btn); });
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.vplay');
    if (!b) return;
    var feed = b.closest('[data-feed]');
    if (feed) { stopFeeds(); if (feed._activate) feed._activate(); }
    embed(b);
  });

  // 옆으로 넘기면 다음 영상이 올라와 이어서 재생
  document.querySelectorAll('[data-feed]').forEach(function (feed) {
    var track = feed.querySelector('.vf-track'), slides = [].slice.call(track.children);
    var count = feed.querySelector('.vf-count b'), prev = feed.querySelector('.vf-prev'), next = feed.querySelector('.vf-next');
    var cur = 0, active = false, timer = null;
    function idx() { return Math.round(track.scrollLeft / Math.max(1, track.clientWidth)); }
    function go(i) {
      i = Math.max(0, Math.min(slides.length - 1, i));
      track.scrollTo({left: i * track.clientWidth, behavior: 'smooth'});
    }
    function update() {
      var i = idx();
      if (i === cur) return;
      cur = i;
      if (count) count.textContent = i + 1;
      if (prev) prev.disabled = i === 0;
      if (next) next.disabled = i === slides.length - 1;
      stopFeeds(feed);
      if (active) {
        var b = slides[i].querySelector('.vplay');
        if (b) { stopFeeds(); embed(b); }
      }
    }
    track.addEventListener('scroll', function () { clearTimeout(timer); timer = setTimeout(update, 140); }, {passive: true});
    ['pointerdown', 'touchstart', 'wheel', 'keydown'].forEach(function (ev) {
      track.addEventListener(ev, function () { active = true; }, {passive: true});
    });
    if (prev) { prev.disabled = true; prev.addEventListener('click', function () { active = true; go(cur - 1); }); }
    if (next) next.addEventListener('click', function () { active = true; go(cur + 1); });
    feed._activate = function () { active = true; };
    feed._next = function () { if (cur < slides.length - 1) go(cur + 1); };
  });
  // 아멘(좋아요) · 공유하기 — 한 기기에서 한 번만 기록
  function liked(id) { try { return localStorage.getItem('amen-' + id) === '1'; } catch (e) { return false; } }
  document.querySelectorAll('.vf-like').forEach(function (b) {
    var id = b.parentNode.getAttribute('data-id');
    if (liked(id)) { b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); }
  });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.vf-act');
    if (!b) return;
    var box = b.parentNode, id = box.getAttribute('data-id'), t = box.getAttribute('data-title');
    if (b.classList.contains('vf-like')) {
      if (liked(id)) return;
      try { localStorage.setItem('amen-' + id, '1'); } catch (x) {}
      b.classList.add('on'); b.setAttribute('aria-pressed', 'true');
      track('아멘/' + id, '아멘: ' + t);
    } else {
      track('공유/' + id, '공유: ' + t);
      if (window.__openShare) window.__openShare(location.origin + '/v/' + id + '/', t + ' · 새 예루살렘 선교회');
    }
  });

  // 영상이 끝나면 다음 영상으로
  window.addEventListener('message', function (e) {
    if (!/(^|\.)youtube(-nocookie)?\.com$/.test((e.origin || '').replace(/^https?:\/\//, ''))) return;
    var d; try { d = typeof e.data === 'string' ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (!d) return;
    var ended = (d.event === 'onStateChange' && d.info === 0) || (d.event === 'infoDelivery' && d.info && d.info.playerState === 0);
    if (!ended) return;
    var frames = document.querySelectorAll('[data-feed] iframe');
    for (var i = 0; i < frames.length; i++) {
      if (frames[i].contentWindow === e.source) { var feed = frames[i].closest('[data-feed]'); if (feed && feed._next) feed._next(); break; }
    }
  });

  // 자료실 세부 칸 거르기
  var filter = document.querySelector('.filter');
  if (filter) {
    filter.addEventListener('click', function (e) {
      var c = e.target.closest('[data-filter]');
      if (!c) return;
      var v = c.getAttribute('data-filter');
      filter.querySelectorAll('.chip').forEach(function (x) { x.classList.toggle('on', x === c); });
      document.querySelectorAll('.plist li').forEach(function (li) { li.hidden = v && li.getAttribute('data-sub') !== v; });
    });
  }

  // 휴대폰 메뉴 열고 닫기
  var menu = document.querySelector('.menu'), mbtn = document.querySelector('.menu-btn');
  if (mbtn) mbtn.addEventListener('click', function () {
    var open = menu.classList.toggle('open');
    mbtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.addEventListener('click', function (e) {
    if (menu && menu.classList.contains('open') && !menu.contains(e.target)) { menu.classList.remove('open'); mbtn.setAttribute('aria-expanded', 'false'); }
  });

  // 찾기
  var form = document.getElementById('sform');
  if (form) {
    var input = document.getElementById('q'), info = document.getElementById('sinfo'), list = document.getElementById('sresults'), data = null;
    var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
    var norm = function (s) { return String(s).toLowerCase().replace(/\s+/g, ''); };
    var run = function () {
      var q = input.value.trim();
      if (!q) return;
      history.replaceState(null, '', '?q=' + encodeURIComponent(q));
      var go = function () {
        // "마태복음 5장" 처럼 책과 장으로 찾으면 그 장만 정확히 (25장은 빼고)
        var sm = q.match(/^\s*(\S+?)\s*(\d+)\s*장/), chRe = null, book = null;
        if (sm) { book = norm(sm[1]); chRe = new RegExp('(^|[^0-9])' + sm[2] + '\\s*장'); }
        var words = (sm ? q.replace(sm[0], ' ') : q).split(/\s+/).map(norm).filter(Boolean);
        var res = data.map(function (d) {
          if (chRe && (norm(d.t + d.s).indexOf(book) < 0 || !chRe.test(d.t))) return null;
          var t = norm(d.t), x = norm(d.x + d.s), score = 0;
          for (var i = 0; i < words.length; i++) {
            var w = words[i];
            if (t.indexOf(w) >= 0) score += 3; else if (x.indexOf(w) >= 0) score += 1; else return null;
          }
          if (t.indexOf(norm(q)) >= 0) score += 5;
          if (chRe) score += 10;
          return {d: d, s: score};
        }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 200);
        info.textContent = '"' + q + '" — ' + res.length + (res.length === 200 ? '편 이상' : '편') + ' 찾았습니다.';
        list.innerHTML = res.map(function (r) {
          return '<li><a href="' + esc(r.d.u) + '"><span class="pl-t">' + esc(r.d.t) + '</span><span class="pl-m">' + esc(r.d.c) + (r.d.s ? ' · ' + esc(r.d.s) : '') + (r.d.d ? ' · ' + esc(r.d.d) : '') + '</span></a></li>';
        }).join('');
      };
      if (data) go(); else { info.textContent = '찾는 중…'; fetch((document.documentElement.getAttribute('data-base') || '') + '/search.json').then(function (r) { return r.json(); }).then(function (j) { data = j; go(); }); }
    };
    form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) { input.value = q0; run(); }
  }

  // ── 앱(홈 화면 설치) ──────────────────────────────
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
    navigator.serviceWorker.register('/sw.js').catch(function () {});
  }
  var box = document.getElementById('app-install'), btn = document.getElementById('app-install-btn'),
      txt = document.getElementById('app-install-text'), deferred = null;
  var standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  var isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent);
  var isMobile = /android|iphone|ipad|ipod/i.test(navigator.userAgent);
  var dismissed = false;
  try { dismissed = localStorage.getItem('appBannerClosed') === '1'; } catch (e) {}

  function showBanner(label, onClick) {
    if (dismissed || standalone || !isMobile || document.querySelector('.app-banner')) return;
    var b = document.createElement('div');
    b.className = 'app-banner';
    b.innerHTML = '<div class="wrap"><span>' + label + '</span><span><button type="button" class="go">앱 설치</button><button type="button" class="x" aria-label="닫기">닫기</button></span></div>';
    document.body.insertBefore(b, document.body.firstChild);
    b.querySelector('.go').addEventListener('click', onClick);
    b.querySelector('.x').addEventListener('click', function () {
      b.remove();
      try { localStorage.setItem('appBannerClosed', '1'); } catch (e) {}
    });
  }
  var ua = navigator.userAgent;
  var isKakao = /KAKAOTALK/i.test(ua), isSamsung = /SamsungBrowser/i.test(ua), isAndroid = /android/i.test(ua);
  function guide() {
    if (isKakao && isAndroid) {
      location.href = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(location.origin + '/');
      return '카카오톡 안에서는 설치가 되지 않아 크롬으로 엽니다. 크롬에서 다시 「앱 설치」를 눌러 주세요.';
    }
    if (isKakao) return '카카오톡 안에서는 설치가 되지 않습니다. 오른쪽 아래 공유 단추에서 「Safari로 열기」를 고른 뒤, 사파리 공유 단추 → 「홈 화면에 추가」를 누르세요.';
    if (isIOS) return '아이폰: 사파리 아래쪽의 공유 단추(네모에 위 화살표)를 누르고 「홈 화면에 추가」를 고르세요.';
    if (isSamsung) return '삼성 인터넷: 아래쪽 ≡ 메뉴 → 「현재 페이지 추가」 → 「홈 화면」을 고르세요.';
    if (isAndroid) return '크롬 오른쪽 위 ⋮ 단추를 누르고 「앱 설치」 또는 「홈 화면에 추가」를 고르세요. (이미 설치되어 있으면 바탕화면의 「새예루살렘」 아이콘을 누르시면 됩니다)';
    return '핸드폰에서 이 홈페이지를 열면 앱으로 설치할 수 있습니다. 컴퓨터 크롬에서는 주소창 오른쪽의 설치 아이콘을 누르세요.';
  }
  function install() {
    if (deferred) {
      deferred.prompt();
      deferred.userChoice.finally(function () { deferred = null; });
      return;
    }
    if (!box) return;
    txt.textContent = guide();
    box.hidden = false;
    box.scrollIntoView({behavior: 'smooth', block: 'center'});
  }
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    if (box && !standalone) { box.hidden = false; }
    showBanner('「새 예루살렘 선교회」를 핸드폰 앱으로 설치할 수 있습니다', install);
  });
  if (btn) btn.addEventListener('click', install);
  if (isMobile && !standalone && box) box.hidden = false;
  var navApp = document.querySelector('.nav-app');
  if (navApp) {
    if (standalone || !isMobile) navApp.remove();
    else navApp.addEventListener('click', function (e) {
      e.preventDefault();
      var mb = document.querySelector('.menu-btn'), nav = document.getElementById('mainnav');
      if (mb && mb.getAttribute('aria-expanded') === 'true') mb.click();
      install();
    });
  }
  window.addEventListener('appinstalled', function () {
    if (box) box.hidden = true;
    var b = document.querySelector('.app-banner'); if (b) b.remove();
  });
})();

/* 링크 공유: 카카오톡·페이스북·인스타그램·밴드·X·메시지·주소 복사 */
(function () {
  var btn = document.querySelector('.share-btn'), panel = document.querySelector('.share-panel'), toast = document.querySelector('.toast');
  if (!btn || !panel) return;
  var touch = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
  function say(msg) { if (!toast) return; toast.textContent = msg; toast.hidden = false; clearTimeout(say.t); say.t = setTimeout(function () { toast.hidden = true; }, 3200); }
  var target = null;  // 영상 공유 단추로 열면 그 영상 주소를 공유
  function url() { if (target) return target.u; var c = document.querySelector('link[rel="canonical"]'); return c ? c.href : location.href.split('#')[0]; }
  function title() { if (target) return target.t; var m = document.querySelector('meta[property="og:title"]'); return m ? m.content : document.title; }
  function copy(msg) {
    var u = url();
    function ok() { say(msg || '주소가 복사되었습니다. 원하는 곳에 붙여 넣으세요.'); }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(u).then(ok, fallback);
    fallback();
    function fallback() { var t = document.createElement('textarea'); t.value = u; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); ok(); } catch (e) { prompt('아래 주소를 복사하세요', u); } document.body.removeChild(t); }
  }
  function nativeShare(fallbackMsg) {
    if (navigator.share) { navigator.share({ title: title(), url: url() }).catch(function () {}); return; }
    copy(fallbackMsg);
  }
  function open_(u) { window.open(u, '_blank', 'noopener,width=620,height=640'); }
  function show() { panel.querySelector('.share-h, #share-h').textContent = target ? '이 영상 공유하기' : '이 페이지 공유하기'; panel.querySelector('.share-url').textContent = url(); panel.hidden = false; panel.querySelector('.sh').focus(); }
  function hide() { panel.hidden = true; target = null; btn.focus(); }
  btn.addEventListener('click', function () { target = null; show(); });
  window.__openShare = function (u, t) { target = {u: u, t: t}; show(); };
  panel.addEventListener('click', function (e) { if (e.target === panel || e.target.closest('.share-x')) hide(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) hide(); });
  panel.querySelectorAll('.sh').forEach(function (b) {
    b.addEventListener('click', function () {
      var u = encodeURIComponent(url()), t = encodeURIComponent(title());
      switch (b.dataset.s) {
        case 'kakao': if (touch) nativeShare('주소가 복사되었습니다. 카카오톡 대화방에 붙여 넣으세요.'); else copy('주소가 복사되었습니다. 카카오톡 대화방에 붙여 넣으세요.'); break;
        case 'facebook': open_('https://www.facebook.com/sharer/sharer.php?u=' + u); break;
        case 'instagram': if (touch && navigator.share) nativeShare(); else copy('주소가 복사되었습니다. 인스타그램은 링크 공유 단추를 따로 주지 않아, 게시물·DM·프로필에 붙여 넣으셔야 합니다.'); break;
        case 'band': open_('https://band.us/plugin/share?body=' + encodeURIComponent(title() + '\n' + url()) + '&route=' + encodeURIComponent(location.host)); break;
        case 'x': open_('https://twitter.com/intent/tweet?text=' + t + '&url=' + u); break;
        case 'sms': if (touch) location.href = 'sms:?&body=' + encodeURIComponent(title() + ' ' + url()); else copy('주소가 복사되었습니다. 메시지 창에 붙여 넣으세요.'); break;
        case 'copy': copy(); break;
        default: nativeShare();
      }
    });
  });
})();

// 맨 위로 단추
document.querySelectorAll('.to-top').forEach(function (a) {
  a.addEventListener('click', function (e) {
    e.preventDefault();
    var start = window.scrollY;
    window.scrollTo({top: 0, behavior: 'smooth'});
    // 부드러운 스크롤이 움직이지 않는 브라우저에서는 바로 맨 위로
    setTimeout(function () {
      if (window.scrollY >= start - 2) {
        var h = document.documentElement, old = h.style.scrollBehavior;
        h.style.scrollBehavior = 'auto';
        window.scrollTo(0, 0);
        h.style.scrollBehavior = old;
      }
    }, 350);
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
  });
});
