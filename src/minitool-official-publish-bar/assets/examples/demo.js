/* Isolated demo: no save/upload/postNote integration or network requests. */
(function () {
  var bar = document.querySelector('.minitool-publish-bar');
  var status = document.querySelector('[data-demo-status]');
  bar.addEventListener('click', function (event) {
    var button = event.target.closest('button[data-action]');
    if (button && bar.contains(button)) {
      status.textContent = '仅记录 UI 动作：' + button.textContent.trim() + '（未调用平台接口）';
    }
  });
  var dock = document.querySelector('.publish-dock');
  if (!dock) return;
  function syncCoveredHeight() {
    document.documentElement.style.setProperty('--publish-covered-height', dock.getBoundingClientRect().height + 'px');
  }
  var toggle = document.querySelector('#toggle-safe-area');
  toggle.addEventListener('click', function () {
    var enabled = toggle.getAttribute('aria-pressed') !== 'true';
    dock.style.setProperty('--publish-safe-bottom', enabled ? '34px' : '0px');
    toggle.setAttribute('aria-pressed', String(enabled));
    toggle.textContent = '模拟安全区：' + (enabled ? '34px' : '0px');
    syncCoveredHeight();
  });
  if (typeof ResizeObserver === 'function') new ResizeObserver(syncCoveredHeight).observe(dock);
  window.addEventListener('resize', syncCoveredHeight);
  syncCoveredHeight();
}());
