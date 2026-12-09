// Ask AppleMind popup: a button under the sidebar search opens a window with the /ask page in it.
// Added on its own so the existing pages stay unchanged apart from one <script> tag.
(function () {
  function init() {
    var search = document.querySelector('.sidebar .search-container');
    if (!search || document.getElementById('applemindBtn')) return;
    var css = document.createElement('style');
    css.textContent =
      '#applemindBtn{display:block;width:100%;margin:.5rem 0 .7rem;padding:.55rem .8rem;background:#2e7d32;color:#fff;' +
      'border:0;border-radius:8px;font:inherit;font-weight:bold;cursor:pointer}#applemindBtn:hover{background:#256528}' +
      '#applemindOverlay{position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.45);display:none;align-items:center;justify-content:center}' +
      '#applemindOverlay.open{display:flex}' +
      '#applemindWin{position:relative;width:min(920px,94vw);height:min(86vh,900px);background:#f8f9fa;border-radius:12px;' +
      'box-shadow:0 10px 40px rgba(0,0,0,.35);overflow:hidden;display:flex;flex-direction:column}' +
      '#applemindBar{display:flex;align-items:center;padding:.6rem 1rem;background:#fff;border-bottom:1px solid #dde3dd}' +
      '#applemindBar b{flex:1;color:#2e7d32;font-size:1.05rem}' +
      '#applemindClose{background:none;border:0;font-size:1.6rem;line-height:1;cursor:pointer;color:#555}' +
      '#applemindFrame{flex:1;border:0;width:100%}';
    document.head.appendChild(css);

    var btn = document.createElement('button');
    btn.id = 'applemindBtn'; btn.type = 'button';
    btn.textContent = '💬 Ask a question';
    search.parentNode.insertBefore(btn, search.nextSibling);

    var ov = document.createElement('div');
    ov.id = 'applemindOverlay';
    ov.innerHTML = '<div id="applemindWin" role="dialog" aria-label="Ask a question">' +
      '<div id="applemindBar"><b>Ask a question</b><button id="applemindClose" type="button" aria-label="Close">&times;</button></div>' +
      '<iframe id="applemindFrame" title="Ask a question"></iframe></div>';
    document.body.appendChild(ov);

    var frame = ov.querySelector('#applemindFrame');
    // ?answer_server=https://xxxx.trycloudflare.com (the link the Docker answer server prints) connects
    // this browser to that server and opens the window.
    var own = new URLSearchParams(location.search).get('answer_server') || '';
    own = /^https:\/\/[a-z0-9-]+\.trycloudflare\.com\/?$/i.test(own) ? own.replace(/\/+$/, '').toLowerCase() : '';
    function open() {
      if (!frame.src) frame.src = '/ask?embed=1' + (own ? '&answer_server=' + encodeURIComponent(own) : '');
      ov.classList.add('open');
    }
    function close() { ov.classList.remove('open'); }
    btn.addEventListener('click', open);
    ov.querySelector('#applemindClose').addEventListener('click', close);
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    if (own) open();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
