/* 호별 · 연간 종합 페이지 보기 도구: 축소 · 확대 · 100% · 폭 맞춤 · 쪽 맞춤
   페이지에서 window.VIEWER = {key, w, h, pages} 를 먼저 정의한다.
   w: 시트 폭(px), h: 한 쪽 높이(px, 쪽 사이 간격 포함), pages: 쪽 요소 선택자 */
(function () {
  const cfg = window.VIEWER || {};
  const sheet = document.getElementById('sheet');
  if (!sheet) return;
  const bar = document.querySelector('.bar');
  const pct = document.getElementById('vz-pct');
  const KEY = 'lb-zoom-' + (cfg.key || 'page');
  const STEPS = [0.25, 0.33, 0.5, 0.67, 0.75, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2, 2.5, 3];
  let mode = 'auto', z = 1;
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (s && s.m) { mode = s.m; z = s.z || 1; }
  } catch (e) {}

  const avail = () => ({
    w: document.documentElement.clientWidth - 24,
    h: window.innerHeight - (bar ? bar.offsetHeight : 0) - 20,
  });
  function target() {
    const a = avail();
    if (mode === 'width') return a.w / cfg.w;
    if (mode === 'page') return Math.min(a.w / cfg.w, a.h / cfg.h);
    if (mode === 'auto') return Math.min(1, a.w / cfg.w);
    return z;
  }
  // 지금 보고 있는 쪽 (막대 아래 처음 보이는 쪽)
  function currentPage() {
    const top = bar ? bar.getBoundingClientRect().bottom : 0;
    const ps = [...document.querySelectorAll(cfg.pages || '#sheet')];
    return ps.find(p => p.getBoundingClientRect().bottom > top + 40) || ps[0];
  }
  function apply(keep) {
    const barB = () => (bar ? bar.getBoundingClientRect().bottom : 0);
    const pg = keep ? currentPage() : null;
    let f = 0;
    if (pg) { const r = pg.getBoundingClientRect(); f = Math.max(0, Math.min(1, (barB() - r.top) / r.height)); }
    z = Math.max(0.25, Math.min(3, target()));
    sheet.style.zoom = String(z);
    if (pct) pct.textContent = Math.round(z * 100) + '%';
    document.querySelectorAll('[data-vz]').forEach(b => b.classList.toggle('on', b.dataset.vz === mode));
    if (pg) {
      const r = pg.getBoundingClientRect();
      const y = mode === 'page' ? r.top - barB() - 10 : r.top + f * r.height - barB();
      window.scrollTo(window.scrollX, Math.max(0, window.scrollY + y));
    }
    try { localStorage.setItem(KEY, JSON.stringify({ m: mode, z: z })); } catch (e) {}
  }
  function step(dir) {
    const cur = z;
    let next = dir > 0 ? STEPS.find(s => s > cur + 0.001) : [...STEPS].reverse().find(s => s < cur - 0.001);
    if (next === undefined) next = cur;
    mode = 'manual'; z = next; apply(true);
  }
  document.querySelectorAll('[data-vz]').forEach(b => b.addEventListener('click', () => {
    const v = b.dataset.vz;
    if (v === 'in') return step(1);
    if (v === 'out') return step(-1);
    if (v === '100') { mode = 'manual'; z = 1; }
    else mode = v;
    apply(true);
  }));
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA/.test((e.target || {}).tagName || '')) return;
    if (e.key === '+' || e.key === '=') { e.preventDefault(); step(1); }
    else if (e.key === '-') { e.preventDefault(); step(-1); }
    else if (e.key === '0') { mode = 'manual'; z = 1; apply(true); }
  });
  let t;
  window.addEventListener('resize', () => { if (mode !== 'manual') { clearTimeout(t); t = setTimeout(() => apply(true), 80); } });
  window.addEventListener('beforeprint', () => { sheet.style.zoom = ''; });
  window.addEventListener('afterprint', () => apply(false));
  apply(false);
})();
