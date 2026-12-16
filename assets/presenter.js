(() => {
  const toc = document.querySelector('.toc');
  const articles = Array.from(document.querySelectorAll('main article'));
  const status = document.getElementById('shortcut-status');
  const fullscreenButton = document.getElementById('guide-fullscreen');

  function focusScript() {
    const article = articles.find(section => section.getBoundingClientRect().bottom > 100) || articles.at(-1);
    const title = article.querySelector('.script h3');
    title.focus({ preventScroll: true });
    title.scrollIntoView({ block: 'center' });
  }

  async function toggleFullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
      status.textContent = '';
    } catch {
      status.textContent = '전체 화면은 브라우저 메뉴에서 열 수 있습니다.';
    }
  }

  const actions = { f: toggleFullscreen, n: focusScript, o: () => { toc.open = !toc.open; } };
  const shortcutKeys = { KeyF: 'f', KeyN: 'n', KeyO: 'o' };
  fullscreenButton.addEventListener('click', toggleFullscreen);
  fullscreenButton.hidden = false;
  document.addEventListener('fullscreenchange', () => {
    fullscreenButton.textContent = document.fullscreenElement ? '전체 화면 닫기' : '전체 화면';
  });
  window.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey || event.isComposing || event.repeat) return;
    if (event.target.isContentEditable || event.target.closest('input,textarea,select')) return;
    const key = shortcutKeys[event.code] || event.key.toLowerCase();
    if (!Object.hasOwn(actions, key)) return;
    event.preventDefault();
    actions[key]();
  });
})();
