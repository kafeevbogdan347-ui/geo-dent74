(function () {
  var S = window.SITE || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var telHref = function (p) { return 'tel:+' + p.replace(/\D/g, ''); };
  var store = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} } };

  /* ---------- mobile menu ---------- */
  var burger = $('.burger'), drawer = $('.drawer');
  if (burger) {
    burger.addEventListener('click', function () {
      var open = drawer.classList.toggle('show');
      burger.setAttribute('aria-expanded', open);
      document.body.style.overflow = open ? 'hidden' : '';
    });
    $$('a', drawer).forEach(function (a) { a.addEventListener('click', function () { drawer.classList.remove('show'); document.body.style.overflow = ''; }); });
  }

  /* ---------- open now (время Челябинска, UTC+5) ---------- */
  function nowChel() {
    var d = new Date(Date.now() + (new Date().getTimezoneOffset() + 300) * 60000);
    return { day: (d.getDay() + 6) % 7, min: d.getHours() * 60 + d.getMinutes() };
  }
  function toMin(t) { var p = t.split(':'); return +p[0] * 60 + +p[1]; }
  var DAYS = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс'];
  function deptStatus(dep) {
    var n = nowChel(), h = dep.hours[n.day];
    if (h && n.min >= toMin(h[0]) && n.min < toMin(h[1])) return { open: true, text: 'Открыто до ' + h[1] };
    if (h && n.min < toMin(h[0])) return { open: false, text: 'Откроется сегодня в ' + h[0] };
    for (var i = 1; i <= 7; i++) {
      var dd = (n.day + i) % 7, hh = dep.hours[dd];
      if (hh) return { open: false, text: 'Закрыто · откроется ' + (i === 1 ? 'завтра' : 'в ' + DAYS[dd]) + ' в ' + hh[0] };
    }
    return { open: false, text: 'Закрыто' };
  }
  function paintStatus() {
    $$('.status[data-dept]').forEach(function (el) {
      var dep = (S.depts || []).filter(function (d) { return d.id === el.dataset.dept; })[0];
      if (!dep) return;
      var st = deptStatus(dep);
      el.textContent = st.text;
      el.classList.toggle('open', st.open);
    });
  }
  paintStatus(); setInterval(paintStatus, 60000);

  /* ---------- modals ---------- */
  function openModal(m) { m.classList.add('show'); document.body.style.overflow = 'hidden'; var c = $('.close', m); if (c) c.focus(); }
  function closeModal(m) { m.classList.remove('show'); document.body.style.overflow = ''; }
  $$('.modal').forEach(function (m) {
    m.addEventListener('click', function (e) { if (e.target === m || e.target.classList.contains('close')) closeModal(m); });
  });

  /* ---------- doctors ---------- */
  var docModal = $('#docModal');
  function showDoctor(id) {
    var d = (S.doctors || []).filter(function (x) { return x.id === id; })[0];
    if (!d || !docModal) return;
    var ini = d.name.split(' ').slice(0, 2).map(function (w) { return w[0]; }).join('');
    $('.ph', docModal).innerHTML = d.photo ? '<img src="img/doctors/' + d.photo + '" alt="' + esc(d.name) + '">' : '<div class="ini">' + ini + '</div>';
    var dep = (S.depts || []).filter(function (x) { return x.id === d.dept; })[0];
    var html = '<h3>' + esc(d.name) + '</h3><div class="role">' + esc(d.role) + '</div><div class="meta">';
    if (d.exp) html += '<span>Стаж ' + esc(d.exp) + '</span>';
    html += '<span class="sch">🕒 ' + esc(d.schedule) + '</span></div>';
    if (d.note) html += '<p style="margin-bottom:18px">' + esc(d.note) + '</p>';
    if (d.edu && d.edu.length) html += '<h4>Образование и квалификация</h4><ul>' + d.edu.map(function (e) { return '<li>' + esc(e) + '</li>'; }).join('') + '</ul>';
    html += '<div class="cta">';
    if (dep) html += '<a class="btn btn-t btn-sm" href="' + telHref(dep.phone) + '">📞 ' + dep.phone + '</a>';
    if (d.cat !== 'adm') html += '<a class="btn btn-p btn-sm" href="index.html#zapis" data-book="' + d.dept + '" data-book-doc="' + d.id + '">Записаться к врачу</a>';
    html += '</div>';
    $('.bd', docModal).innerHTML = html;
    openModal(docModal);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-doc]');
    if (b) { e.preventDefault(); showDoctor(b.dataset.doc); return; }
    var bk = e.target.closest('[data-book]');
    if (bk) {
      store.set('bookDept', bk.dataset.book);
      store.set('bookDoc', bk.dataset.bookDoc || '');
      if ($('#bookForm')) { e.preventDefault(); if (docModal) closeModal(docModal); applyBooking(); $('#zapis').scrollIntoView({ behavior: 'smooth' }); }
    }
  });
  var filt = $('#docFilter');
  if (filt) filt.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    $$('button', filt).forEach(function (x) { x.classList.toggle('on', x === b); });
    $$('#docGrid .doc').forEach(function (c) { c.hidden = !(b.dataset.f === 'all' || c.dataset.cat === b.dataset.f); });
  });

  /* ---------- gallery + lightbox ---------- */
  var gal = $('#gallery'), lb = $('#lightbox'), cur = 0;
  function showImg(i) {
    var g = S.gallery || []; if (!g.length) return;
    cur = (i + g.length) % g.length; $('img', lb).src = g[cur]; openModal(lb);
  }
  if (gal) {
    gal.addEventListener('click', function (e) { var b = e.target.closest('button[data-i]'); if (b) showImg(+b.dataset.i); });
    $$('[data-g]').forEach(function (b) { b.addEventListener('click', function () { gal.scrollBy({ left: +b.dataset.g * (gal.clientWidth * 0.8), behavior: 'smooth' }); }); });
  }
  if (lb) {
    $('.prev', lb).addEventListener('click', function (e) { e.stopPropagation(); showImg(cur - 1); });
    $('.next', lb).addEventListener('click', function (e) { e.stopPropagation(); showImg(cur + 1); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') $$('.modal.show').forEach(closeModal);
    if (lb && lb.classList.contains('show')) { if (e.key === 'ArrowLeft') showImg(cur - 1); if (e.key === 'ArrowRight') showImg(cur + 1); }
  });

  /* ---------- prices ---------- */
  var plist = $('#plist'), pq = $('#pq'), ptabs = $('#ptabs'), tab = 'all', expanded = false, LIMIT = 10;
  function norm(s) { return s.toLowerCase().replace(/ё/g, 'е'); }
  function renderPrices() {
    if (!plist) return;
    var q = norm(pq.value.trim()), out = '', n = 0;
    (S.prices || []).forEach(function (s) {
      if (tab !== 'all' && s.slug !== tab) return;
      s.groups.forEach(function (g) {
        var rows = g.rows.filter(function (r) { return !q || norm(r[0] + ' ' + g.g + ' ' + s.title).indexOf(q) > -1; });
        if (!rows.length) return;
        var limited = !q && tab === 'all' && !expanded;
        var head = '<div class="pgroup">' + esc(s.title) + (g.g !== s.title ? ' · ' + esc(g.g) : '') + '</div>', added = false;
        rows.forEach(function (r) {
          n++;
          if (limited && n > LIMIT) return;
          if (!added) { out += head; added = true; }
          out += '<div class="prow"><span>' + esc(r[0]) + '</span><b>' + esc(r[1]) + '</b></div>';
        });
      });
    });
    if (!q && tab === 'all' && !expanded && n > LIMIT) out += '<button type="button" class="btn btn-o btn-sm" id="pmore" style="margin-top:18px">Показать весь прайс — ещё ' + (n - LIMIT) + ' услуг</button>';
    plist.innerHTML = n ? out : '<div class="pempty">Ничего не нашлось. Попробуйте другое слово или позвоните нам — подскажем.</div>';
    var more = $('#pmore'); if (more) more.addEventListener('click', function () { expanded = true; renderPrices(); });
  }
  if (plist) {
    pq.addEventListener('input', renderPrices);
    ptabs.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      tab = b.dataset.t; $$('button', ptabs).forEach(function (x) { x.classList.toggle('on', x === b); }); renderPrices();
    });
    renderPrices();
  }

  /* ---------- booking ---------- */
  var form = $('#bookForm'), fDept = $('#fDept'), fDoc = $('#fDoc'), out = $('#formOut');
  function fillDocs() {
    if (!fDoc) return;
    var list = (S.doctors || []).filter(function (d) { return d.dept === fDept.value && d.cat !== 'adm'; });
    fDoc.innerHTML = '<option value="">Любой</option>' + list.map(function (d) { return '<option value="' + d.id + '">' + esc(d.name) + ' — ' + esc(d.role) + '</option>'; }).join('');
  }
  function applyBooking() {
    if (!form) return;
    var dep = store.get('bookDept'), doc = store.get('bookDoc');
    if (dep) { fDept.value = dep; fillDocs(); }
    if (doc) fDoc.value = doc;
  }
  if (form) {
    fDept.addEventListener('change', fillDocs);
    fillDocs(); applyBooking();
    var dt = form.elements.date; if (dt) dt.min = new Date().toISOString().slice(0, 10);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var f = form.elements, bad = [];
      if (!f.name.value.trim()) bad.push(f.name);
      if (f.phone.value.replace(/\D/g, '').length < 10) bad.push(f.phone);
      if (!f.agree.checked) bad.push(f.agree);
      $$('input,select', form).forEach(function (i) { i.style.outline = ''; });
      if (bad.length) { bad.forEach(function (i) { i.style.outline = '2px solid #d9534f'; }); bad[0].focus(); return; }
      var dep = (S.depts || []).filter(function (d) { return d.id === f.dept.value; })[0];
      var docName = f.doctor.value ? f.doctor.options[f.doctor.selectedIndex].text : 'любой';
      var date = f.date.value ? f.date.value.split('-').reverse().join('.') : 'любая';
      var text = 'Заявка на приём\nИмя: ' + f.name.value.trim() + '\nТелефон: ' + f.phone.value.trim() + '\nОтделение: ' + dep.name +
        '\nВрач: ' + docName + '\nЖелаемая дата: ' + date + (f.msg.value.trim() ? '\nКомментарий: ' + f.msg.value.trim() : '');
      var mail = 'mailto:' + S.email + '?subject=' + encodeURIComponent('Запись на приём: ' + dep.name) + '&body=' + encodeURIComponent(text);
      out.innerHTML = '<b>Заявка готова.</b> Выберите, как отправить её в клинику — администратор перезвонит и подтвердит время.' +
        '<pre style="white-space:pre-wrap;font:inherit;font-size:14px;background:#fff;border-radius:10px;padding:12px;margin-top:10px">' + esc(text) + '</pre>' +
        '<div class="acts"><a class="btn btn-p btn-sm" href="' + mail + '">✉️ Отправить на e-mail</a>' +
        '<button type="button" class="btn btn-t btn-sm" id="copyMax">💬 Скопировать и открыть MAX</button>' +
        '<a class="btn btn-o btn-sm" href="' + telHref(dep.phone) + '">📞 Позвонить: ' + dep.phone + '</a></div>';
      out.classList.add('show');
      $('#copyMax').addEventListener('click', function () {
        var go = function () { window.open(S.max, '_blank', 'noopener'); };
        if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { this.textContent = '✓ Скопировано — вставьте в чат'; go(); }.bind(this), go);
        else go();
      });
    });
  }
})();
