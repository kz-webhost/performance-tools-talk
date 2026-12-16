(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const slides = Array.from(document.querySelectorAll('.slide'));
  const talkTitle = slides[0].dataset.title;
  let current = 0, startTime = null, elapsed = 0, statusTimeout;
  $('notes-panel').hidden = true;
  document.querySelectorAll('dialog').forEach(d => d.removeAttribute('open'));

  function say(text) {
    $('status').textContent = text;
    $('status').hidden = false;
    clearTimeout(statusTimeout);
    statusTimeout = setTimeout(() => { $('status').hidden = true; }, 5000);
  }
  function stamp(seconds) {
    seconds = Math.max(0, Math.floor(seconds));
    return String(Math.floor(seconds / 60)).padStart(2, '0') + ':' + String(seconds % 60).padStart(2, '0');
  }
  function resize() {
    const bounds = $('workspace').getBoundingClientRect();
    const small = window.innerWidth <= 760;
    const notesWidth = !$('notes-panel').hidden && !small ? $('notes-panel').getBoundingClientRect().width + 20 : 0;
    const pad = small ? 20 : 44;
    const scale = Math.max(.1, Math.min((bounds.width - notesWidth - pad) / 1600, (bounds.height - pad) / 900));
    document.documentElement.style.setProperty('--scale', String(scale));
  }
  function updateTimer() {
    const total = elapsed + (startTime === null ? 0 : (performance.now() - startTime) / 1000);
    $('timer').textContent = (startTime === null ? '▶ ' : 'Ⅱ ') + stamp(total);
    $('timer').classList.toggle('running', startTime !== null);
    $('timer').setAttribute('aria-label', '발표 타이머 ' + stamp(total) + (startTime === null ? ', 시작' : ', 일시 정지'));
  }
  function go(index, updateHash = true) {
    current = Math.min(slides.length - 1, Math.max(0, index));
    slides.forEach((s, i) => {
      const active = i === current;
      s.classList.toggle('active', active);
      s.setAttribute('aria-hidden', String(!active));
      s.inert = !active;
    });
    if (updateHash) history.replaceState(null, '', '#slide-' + (current + 1));
    $('counter').textContent = (current + 1) + ' / ' + slides.length;
    $('prev').disabled = current === 0;
    $('next').disabled = current === slides.length - 1;
    $('progress').setAttribute('aria-valuenow', String(current + 1));
    $('progress').setAttribute('aria-valuemax', String(slides.length));
    $('progress').firstElementChild.style.width = ((current + 1) / slides.length * 100) + '%';
    const slide = slides[current];
    $('notes-title').textContent = slide.dataset.title;
    $('notes-copy').textContent = slide.querySelector('.speaker-notes').textContent;
    $('study-link').setAttribute('href', 'presenter-guide.html#' + slide.id);
    $('notes-panel').scrollTop = 0;
    $('next-title').textContent = slides[current + 1]?.dataset.title || '마지막 슬라이드입니다.';
    document.querySelectorAll('#overview-list button').forEach((b, i) => {
      b.classList.toggle('current', i === current);
      if (i === current) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
    });
    document.title = current === 0 ? talkTitle : `${current + 1}. ${slide.dataset.title} | ${talkTitle}`;
    updateTimer();
  }
  function toggleNotes() {
    $('notes-panel').hidden = !$('notes-panel').hidden;
    $('notes-button').setAttribute('aria-pressed', String(!$('notes-panel').hidden));
    resize();
  }
  function toggleOverview() {
    const overview = $('overview');
    if (overview.open) overview.close();
    else overview.showModal();
  }
  async function fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen();
      else say('이 브라우저에서는 브라우저 메뉴의 전체 화면을 사용하세요.');
    } catch { say('브라우저 메뉴의 전체 화면을 사용하세요.'); }
  }
  function exportHtml() {
    const clone = document.documentElement.cloneNode(true);
    clone.querySelectorAll('dialog').forEach(d => d.removeAttribute('open'));
    clone.querySelector('#overview-list').replaceChildren();
    clone.querySelector('#notes-panel').hidden = true;
    clone.querySelector('#status').hidden = true;
    clone.querySelector('#notes-button').setAttribute('aria-pressed', 'false');
    const blob = new Blob(['<!doctype html>\n' + clone.outerHTML], {type:'text/html;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url; link.download = 'performance-tools-talk.html'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    say('발표 슬라이드를 HTML 파일로 저장했습니다.');
  }

  slides.forEach((s, i) => {
    const b = document.createElement('button');
    b.textContent = String(i + 1).padStart(2, '0') + '  ' + s.dataset.title;
    const meta = document.createElement('span');
    meta.textContent = s.dataset.section;
    b.append(meta); b.addEventListener('click', () => { go(i); $('overview').close(); });
    $('overview-list').append(b);
  });
  document.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => $(b.dataset.close).close()));
  $('prev').addEventListener('click', () => go(current - 1));
  $('next').addEventListener('click', () => go(current + 1));
  $('notes-button').addEventListener('click', toggleNotes);
  $('close-notes').addEventListener('click', toggleNotes);
  $('overview-button').addEventListener('click', toggleOverview);
  $('help-button').addEventListener('click', () => $('help').showModal());
  $('export-button').addEventListener('click', exportHtml);
  $('print-button').addEventListener('click', () => window.print());
  $('fullscreen-button').addEventListener('click', fullscreen);
  $('timer').addEventListener('click', () => {
    if (startTime === null) startTime = performance.now();
    else { elapsed += (performance.now() - startTime) / 1000; startTime = null; }
    updateTimer();
  });
  $('timer-reset').addEventListener('click', () => { elapsed = 0; startTime = null; updateTimer(); });
  window.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey || event.isComposing || event.target.isContentEditable || event.target.closest('input,textarea,select')) return;
    if (event.target.closest('button,a') && ['Enter',' '].includes(event.key)) return;
    const shortcutKeys = { KeyF: 'f', KeyN: 'n', KeyO: 'o' };
    const key = shortcutKeys[event.code] || event.key.toLowerCase();
    if (event.repeat && ['f', 'n', 'o'].includes(key)) return;
    const openDialog = document.querySelector('dialog[open]');
    if (openDialog && !(openDialog.id === 'overview' && key === 'o')) return;
    const actions = {
      arrowright: () => go(current + 1), arrowdown: () => go(current + 1), pagedown: () => go(current + 1), ' ': () => go(current + 1),
      arrowleft: () => go(current - 1), arrowup: () => go(current - 1), pageup: () => go(current - 1),
      home: () => go(0), end: () => go(slides.length - 1), f: fullscreen, n: toggleNotes,
      o: toggleOverview, p: () => window.print(), '?': () => $('help').showModal()
    };
    if (actions[key]) { event.preventDefault(); actions[key](); }
  });
  let touchStart = null;
  $('deck').addEventListener('touchstart', e => {
    if (e.target.closest('a,button')) return;
    touchStart = {x:e.changedTouches[0].clientX, y:e.changedTouches[0].clientY};
  }, {passive:true});
  $('deck').addEventListener('touchend', e => {
    if (!touchStart) return;
    const dx = e.changedTouches[0].clientX - touchStart.x, dy = e.changedTouches[0].clientY - touchStart.y;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) go(current + (dx < 0 ? 1 : -1));
    touchStart = null;
  }, {passive:true});
  window.addEventListener('hashchange', () => { const n = Number(location.hash.replace('#slide-', '')); if (Number.isInteger(n) && n > 0) go(n - 1, false); });
  window.addEventListener('resize', resize);
  document.addEventListener('fullscreenchange', resize);
  // Include all slides in print accessibility trees, then restore the current view.
  window.addEventListener('beforeprint', () => slides.forEach(s => { s.inert = false; s.removeAttribute('aria-hidden'); }));
  window.addEventListener('afterprint', () => go(current, false));
  setInterval(updateTimer, 1000);
  const initial = Number(location.hash.replace('#slide-', ''));
  go(Number.isInteger(initial) && initial >= 1 ? initial - 1 : 0, false);
  resize();
})();
