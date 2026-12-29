// Proxy Ledger hero sentence, built from existing computed metric values.
// Additive only: reads metric text, writes into the ledger hero if present.
(function () {
  var lastSeen = '';
  function build() {
    var el = document.getElementById('ledger-hero-sentence');
    if (!el || el.dataset.done) return;
    var median = (document.getElementById('metric-median') || {}).textContent || '';
    var ratio = (document.getElementById('metric-ratio') || {}).textContent || '';
    median = median.trim(); ratio = ratio.trim();
    if (!median || median === '\u2014' || median === '$0' || ratio === '0:1') return;
    if (median + ratio !== lastSeen) { lastSeen = median + ratio; return; }
    var text = 'The median S&P 500 CEO made <strong>' + median + '</strong>';
    if (ratio && ratio !== '\u2014') text += ', or <strong>' + ratio + '</strong> the median worker';
    text += '. Every figure below traces to a proxy filing.';
    el.innerHTML = text;
    el.dataset.done = '1';
  }
  var tries = 0;
  var timer = setInterval(function () {
    build();
    if (++tries > 40 || (document.getElementById('ledger-hero-sentence') || {}).dataset?.done) clearInterval(timer);
  }, 500);
})();
