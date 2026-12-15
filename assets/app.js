(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const slides = Array.from(document.querySelectorAll('.slide'));
  const slots = Array.from(document.querySelectorAll('.draft-slot'));
  const draftKey = 'performance-tools-talk-draft-v1';
  let current = 0, editing = false, startTime = null, elapsed = 0, imageTarget = null, statusTimeout;
  document.body.classList.remove('editing');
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
    $('timer').classList.toggle('overtime', total >= 1800);
    $('timer').setAttribute('aria-label', '발표 타이머 ' + stamp(total) + (startTime === null ? ', 시작' : ', 일시 정지'));
    const s = slides[current];
    $('schedule').textContent = s.dataset.start === '' ? '부록 · 시간 외' : '계획 ' + stamp(Number(s.dataset.start)) + '–' + stamp(Number(s.dataset.end));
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
    $('notes-panel').scrollTop = 0;
    $('notes-time').textContent = slide.dataset.start === '' ? '부록 · 본 발표 시간에 포함하지 않음' : stamp(Number(slide.dataset.start)) + '–' + stamp(Number(slide.dataset.end)) + ' / 배정 ' + stamp(Number(slide.dataset.end) - Number(slide.dataset.start));
    $('next-title').textContent = slides[current + 1]?.dataset.title || '마지막 슬라이드입니다.';
    document.querySelectorAll('#overview-list button').forEach((b, i) => {
      b.classList.toggle('current', i === current);
      if (i === current) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
    });
    document.title = (current + 1) + '. ' + slide.dataset.title + ' | 성능 관측 발표';
    updateTimer();
  }
  function toggleNotes() {
    $('notes-panel').hidden = !$('notes-panel').hidden;
    $('notes-button').setAttribute('aria-pressed', String(!$('notes-panel').hidden));
    resize();
  }
  async function fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen();
      else say('이 브라우저에서는 브라우저 메뉴의 전체 화면을 사용하세요.');
    } catch { say('브라우저 메뉴의 전체 화면을 사용하세요.'); }
  }
  function draftData() {
    const data = {};
    slots.forEach(slot => {
      const img = slot.querySelector('img');
      if (img) data[slot.dataset.key] = { image: img.src };
      else if (slot.textContent.trim()) data[slot.dataset.key] = { text: slot.textContent };
    });
    return data;
  }
  function persist() {
    try { localStorage.setItem(draftKey, JSON.stringify(draftData())); }
    catch { say('브라우저 저장 공간이 부족합니다. HTML 저장으로 내용을 보관하세요.'); }
  }
  function applyDraft(data) {
    if (!data || typeof data !== 'object' || Array.isArray(data)) return;
    slots.forEach(slot => {
      slot.replaceChildren();
      const value = data[slot.dataset.key];
      if (value && typeof value.image === 'string' && /^data:image\/(png|jpeg|webp|gif);base64,/.test(value.image)) {
        const img = document.createElement('img');
        img.src = value.image;
        img.alt = slot.getAttribute('aria-label');
        slot.append(img);
      } else if (value && typeof value.text === 'string') slot.textContent = value.text;
    });
  }
  function toggleEdit() {
    editing = !editing;
    document.body.classList.toggle('editing', editing);
    $('edit-button').setAttribute('aria-pressed', String(editing));
    slots.forEach(slot => { slot.contentEditable = String(editing); });
    if (editing) say('래핑툴 슬라이드의 빈 영역을 편집할 수 있습니다. 텍스트는 자동 저장됩니다.');
  }
  function exportHtml() {
    const clone = document.documentElement.cloneNode(true);
    clone.querySelector('#saved-draft').textContent = JSON.stringify(draftData()).replace(/</g, '\\u003c');
    clone.querySelector('body').classList.remove('editing');
    clone.querySelectorAll('.draft-slot').forEach(slot => slot.setAttribute('contenteditable', 'false'));
    clone.querySelectorAll('dialog').forEach(d => d.removeAttribute('open'));
    clone.querySelector('#notes-panel').hidden = true;
    clone.querySelector('#status').hidden = true;
    clone.querySelector('#notes-button').setAttribute('aria-pressed', 'false');
    clone.querySelector('#edit-button').setAttribute('aria-pressed', 'false');
    const blob = new Blob(['<!doctype html>\n' + clone.outerHTML], {type:'text/html;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url; link.download = 'performance-tools-talk.html'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    say('작성 내용을 포함한 HTML을 저장했습니다. 게시된 원본은 바뀌지 않습니다.');
  }

  slots.forEach(slot => {
    slot.contentEditable = 'false';
    slot.addEventListener('input', persist);
    slot.addEventListener('paste', event => {
      if (!editing) return;
      event.preventDefault();
      const text = event.clipboardData.getData('text/plain');
      const selection = window.getSelection();
      if (selection.rangeCount && slot.contains(selection.anchorNode) && slot.contains(selection.focusNode)) {
        const range = selection.getRangeAt(0); range.deleteContents();
        const node = document.createTextNode(text); range.insertNode(node);
        range.setStartAfter(node); range.collapse(true); selection.removeAllRanges(); selection.addRange(range);
      }
      persist();
    });
  });
  try {
    const embedded = JSON.parse($('saved-draft').textContent);
    if (Object.keys(embedded).length) applyDraft(embedded);
    else {
      let local = {};
      try { local = JSON.parse(localStorage.getItem(draftKey) || '{}'); } catch { /* Storage is optional. */ }
      applyDraft(local);
    }
  } catch { /* Empty draft remains usable without storage. */ }
  document.querySelectorAll('.image-insert').forEach(button => button.addEventListener('click', () => {
    imageTarget = slots.find(s => s.dataset.key === button.dataset.slot);
    $('image-file').value = ''; $('image-file').click();
  }));
  $('image-file').addEventListener('change', () => {
    const file = $('image-file').files[0];
    if (!file || !imageTarget) return;
    if (!['image/png','image/jpeg','image/webp','image/gif'].includes(file.type)) return say('PNG, JPEG, WebP, GIF 파일을 선택하세요.');
    if (file.size > 5 * 1024 * 1024) return say('이미지는 5MB 이하로 줄여서 넣어주세요.');
    const target = imageTarget;
    const reader = new FileReader();
    reader.onload = () => {
      const img = document.createElement('img'); img.src = reader.result; img.alt = target.getAttribute('aria-label');
      target.replaceChildren(img); persist();
    };
    reader.readAsDataURL(file);
  });

  slides.forEach((s, i) => {
    const b = document.createElement('button');
    b.textContent = String(i + 1).padStart(2, '0') + '  ' + s.dataset.title;
    const meta = document.createElement('span');
    meta.textContent = s.dataset.start === '' ? s.dataset.section : s.dataset.section + ' / ' + stamp(Number(s.dataset.start));
    b.append(meta); b.addEventListener('click', () => { go(i); $('overview').close(); });
    $('overview-list').append(b);
  });
  document.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => $(b.dataset.close).close()));
  $('prev').addEventListener('click', () => go(current - 1));
  $('next').addEventListener('click', () => go(current + 1));
  $('notes-button').addEventListener('click', toggleNotes);
  $('close-notes').addEventListener('click', toggleNotes);
  $('overview-button').addEventListener('click', () => $('overview').showModal());
  $('help-button').addEventListener('click', () => $('help').showModal());
  $('edit-button').addEventListener('click', toggleEdit);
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
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey || event.target.isContentEditable || event.target.closest('input,textarea,select') || document.querySelector('dialog[open]')) return;
    if (event.target.closest('button,a') && ['Enter',' '].includes(event.key)) return;
    const key = event.key.toLowerCase();
    const actions = {
      arrowright: () => go(current + 1), arrowdown: () => go(current + 1), pagedown: () => go(current + 1), ' ': () => go(current + 1),
      arrowleft: () => go(current - 1), arrowup: () => go(current - 1), pageup: () => go(current - 1),
      home: () => go(0), end: () => go(slides.length - 1), f: fullscreen, n: toggleNotes,
      o: () => $('overview').showModal(), e: toggleEdit, p: () => window.print(), '?': () => $('help').showModal()
    };
    if (actions[key]) { event.preventDefault(); actions[key](); }
  });
  let touchStart = null;
  $('deck').addEventListener('touchstart', e => {
    if (editing || e.target.closest('a,button,[contenteditable=true]')) return;
    touchStart = {x:e.changedTouches[0].clientX, y:e.changedTouches[0].clientY};
  }, {passive:true});
  $('deck').addEventListener('touchend', e => {
    if (!touchStart || editing) return;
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
