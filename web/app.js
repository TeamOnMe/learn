/* Обучение: Python · SQL · AI — сайт курса (v2: случайные вопросы, код в браузере) */
(function () {
  'use strict';

  var LS_KEY = 'learn_key';
  var params = new URLSearchParams(location.search);
  var KEY = params.get('k') || localStorage.getItem(LS_KEY) || '';
  if (params.get('k')) {
    localStorage.setItem(LS_KEY, params.get('k'));
    history.replaceState(null, '', location.pathname + location.hash);
  }
  if (!KEY) {
    document.getElementById('app').hidden = true;
    document.getElementById('denied').hidden = false;
    return;
  }

  var content = null;
  var state = { topics: {}, weeks: {}, tasks: {} };
  var view = document.getElementById('view');

  // ================= утилиты =================
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c];
    });
  }
  function norm(s) {
    return String(s || '').toLowerCase().replace(/ё/g, 'е').replace(/,/g, '.').replace(/\s+/g, '').trim();
  }
  function pct(score, total) {
    return total > 0 ? Math.round(score / total * 100) : null;
  }
  function badge(p) {
    if (p === null || p === undefined) return '<span class="badge b-pend">нет теста</span>';
    var cls = p >= 85 ? 'b-ok' : (p >= 60 ? 'b-mid' : 'b-low');
    return '<span class="badge ' + cls + '">' + p + '%</span>';
  }
  function rec(p) {
    if (p >= 90) return { title: 'Отлично', text: 'Тема усвоена — можно идти дальше.', cls: 'good' };
    if (p >= 70) return { title: 'Хорошо', text: 'Тема в целом понятна. Просмотри объяснение к ошибке и иди дальше.', cls: 'good' };
    if (p >= 50) return { title: 'Есть пробелы', text: 'Перечитай теорию по разделам, где ошибся, и пройди тест ещё раз — вопросы будут другие.', cls: 'bad' };
    return { title: 'Пока слабо', text: 'Вернись к теории и разбери каждый вопрос — потом тест заново. Не спеши.', cls: 'bad' };
  }
  function api(path, body) {
    var url = 'api/' + path + '?k=' + encodeURIComponent(KEY);
    var opts = body ? {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    } : {};
    return fetch(url, opts).then(function (r) {
      if (r.status === 404) {
        document.getElementById('app').hidden = true;
        document.getElementById('denied').hidden = false;
        throw new Error('denied');
      }
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    });
  }
  function apply(res) {
    if (res && res.topics) state.topics = res.topics;
    if (res && res.weeks) state.weeks = res.weeks;
    if (res && res.tasks) state.tasks = res.tasks;
  }
  function rnd(n) { return Math.floor(Math.random() * n); }
  function pick(a) { return a[rnd(a.length)]; }
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = rnd(i + 1), t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function uniq(arr) {
    var out = [];
    arr.forEach(function (v) { v = String(v); if (out.indexOf(v) < 0) out.push(v); });
    return out;
  }
  function mk(q, right, wrongs, e) {
    right = String(right);
    var opts = uniq([right].concat(wrongs.map(String)));
    var k = 0;
    while (opts.length < 4) { k++; opts = uniq(opts.concat([String(1 + rnd(99)), String(k), 'ошибку', 'None'])); if (opts.length >= 4) break; }
    opts = opts.slice(0, 4);
    shuffle(opts);
    return { q: q, o: opts, a: opts.indexOf(right), e: e };
  }

  // ================= генераторы: числа меняются при каждом заходе =================
  var GEN = {
    len_list: function () {
      var a = [], n = 4 + rnd(3);
      for (var i = 0; i < n; i++) a.push(1 + rnd(3));
      var uniqN = {};
      a.forEach(function (x) { uniqN[x] = 1; });
      return mk('Что вернёт len([' + a.join(', ') + '])?', a.length,
        [a.length - 1, Object.keys(uniqN).length, a.length + 1], 'len считает все элементы, повторы тоже.');
    },
    slice_list: function () {
      var a = [];
      while (a.length < 6) { var v = 1 + rnd(9); if (a.indexOf(v) < 0) a.push(v); }
      var i = 1 + rnd(2), j = 4 + rnd(2);
      var f = function (x) { return '[' + x.join(', ') + ']'; };
      return mk('Что вернёт ' + f(a) + '[' + i + ':' + j + ']?', f(a.slice(i, j)),
        [f(a.slice(i, j + 1)), f(a.slice(i - 1, j)), f(a.slice(j, i))],
        'Срез берёт с индекса ' + i + ' включительно по ' + j + ' не включительно.');
    },
    sum_positive: function () {
      var a = [], sum = 0;
      for (var i = 0; i < 5; i++) { var v = rnd(9) - 3; a.push(v); if (v > 0) sum += v; }
      return mk('Чему равна сумма положительных чисел списка [' + a.join(', ') + ']?', sum,
        [sum + 2, sum - 1, sum + Math.abs(a[0])], 'Отрицательные и нули не считаются.');
    },
    unique_count: function () {
      var letters = ['а', 'б', 'в', 'г'], a = [];
      for (var i = 0; i < 6; i++) a.push(pick(letters));
      var u = uniq(a).length;
      return mk('Сколько уникальных значений в списке [' + a.map(function (x) { return "'" + x + "'"; }).join(', ') + ']?',
        u, [a.length, u - 1, u + 1], 'Уникальные — это set(список).');
    },
    func_default: function () {
      var k = 2 + rnd(3), a = 2 + rnd(5);
      return mk('def f(a, b=' + k + '): return a * b. Что вернёт f(' + a + ')?', a * k,
        [a * k + a, a + k, a * (k + 1)], 'b по умолчанию равно ' + k + '.');
    },
    revenue_calc: function () {
      var qty = 10 + rnd(90), price = pick([450, 620, 780, 950]), disc = pick([0, 5, 10]);
      var right = Math.round(qty * price * (1 - disc / 100));
      return mk('Сколько составит выручка: кол-во ' + qty + ', цена ' + price + ' ₽, скидка ' + disc + '%?', right,
        [qty * price, Math.round(right / 2), Math.round(right * 1.1)], 'кол-во × цена × (1 − скидка/100).');
    },
    group_max: function () {
      var names = ['Базис', 'Стандарт', 'Комфорт'];
      var vals = []; for (var i = 0; i < 3; i++) vals.push(100 + rnd(900));
      var bi = vals.indexOf(Math.max.apply(null, vals));
      return mk('Продажи по продуктам: ' + names.map(function (n, i) { return n + ' — ' + vals[i]; }).join(', ') +
        '. Какой продукт дал больше всего?', names[bi], names.filter(function (n) { return n !== names[bi]; }),
        'Больше всего у «' + names[bi] + '» — ' + vals[bi] + '.');
    },
    max_month: function () {
      var ms = ['2026-02', '2026-05', '2026-08', '2026-11'];
      var vals = []; for (var i = 0; i < 4; i++) vals.push(100 + rnd(500));
      var bi = vals.indexOf(Math.max.apply(null, vals));
      return mk('Выручка по месяцам: ' + ms.map(function (m, i) { return m + ' — ' + vals[i]; }).join(', ') +
        '. Какой месяц лучший?', ms[bi], ms.filter(function (m) { return m !== ms[bi]; }),
        'Максимум у ' + ms[bi] + ' — ' + vals[bi] + '.');
    },
    avg_check_metric: function () {
      var orders = 20 + rnd(60), per = 500 + rnd(1500), rev = orders * per;
      return mk('Выручка ' + rev + ' ₽, заказов ' + orders + '. Чему равен средний чек (₽)?', per,
        [Math.round(per / 2), per * 2, rev], 'Средний чек = выручка / число заказов.');
    },
    pct_share: function () {
      var total = 500 + rnd(1500), part = 50 + rnd(total - 100);
      var right = Math.round(part / total * 100);
      return mk('Какую долю (в %) составляет ' + part + ' от ' + total + '? Округли до целого.', right,
        [Math.round(right / 2), right + 10, 100 - right], 'part / total × 100.');
    },
    mean_median: function () {
      var a = []; for (var i = 0; i < 5; i++) a.push(1 + rnd(50));
      a.sort(function (x, y) { return x - y; });
      var med = a[2];
      return mk('Список чисел: ' + a.join(', ') + '. Чему равна медиана?', med,
        [a[1], a[3], Math.round(a.reduce(function (s, x) { return s + x; }, 0) / 5)],
        'Медиана — значение в середине упорядоченного списка: ' + med + '.');
    },
    pr_metric: function () {
      var tp = 4 + rnd(8), fp = 1 + rnd(5), fn = 1 + rnd(5);
      var right = Math.round(tp / (tp + fp) * 100);
      return mk('TP=' + tp + ', FP=' + fp + ', FN=' + fn + '. Чему равен precision в процентах (округли)?', right,
        [Math.round(tp / (tp + fn) * 100), Math.round(fp / (tp + fp) * 100), right + 15],
        'precision = TP / (TP + FP).');
    },
    sql_count: function () {
      var n = 20 + rnd(60), k = 5 + rnd(15), cond = pick(['скидка > 5%', 'оплачено = "нет"', 'регион = "Москва"']);
      return mk('В таблице ' + n + ' строк, условию (' + cond + ') удовлетворяют ' + k +
        '. Сколько вернёт SELECT COUNT(*) с этим условием?', k, [n, n - k, k + 1], 'COUNT(*) считает строки под условием.');
    }
  };

  function genQuestion(name) {
    try { return GEN[name] ? GEN[name]() : null; } catch (e) { return null; }
  }

  // ================= выбор вопросов =================
  function sample(arr, n) {
    var c = arr.slice();
    shuffle(c);
    return c.slice(0, Math.min(n, c.length));
  }
  function shuffleOptions(q) {
    var right = q.o[q.a];
    var o = q.o.slice();
    shuffle(o);
    return { q: q.q, o: o, a: o.indexOf(right), e: q.e };
  }
  function topicQuestions(t) {
    var qs = sample(t.quiz || [], 4).map(shuffleOptions);
    (t.dyn || []).forEach(function (g) { var d = genQuestion(g); if (d) qs.push(d); });
    return shuffle(qs);
  }
  function weekQuestions(n) {
    var wt = content.weekTests[String(n)];
    var dyn = [];
    (wt.dyn || []).forEach(function (g) { var d = genQuestion(g); if (d) dyn.push(d); });
    var base = sample(wt.bank || [], Math.max(4, (wt.pick || 8) - dyn.length)).map(shuffleOptions);
    return shuffle(base.concat(dyn));
  }

  // ================= поиск =================
  function weekByN(n) { return content.weeks.filter(function (w) { return w.n === Number(n); })[0]; }
  function findTopic(id) {
    for (var i = 0; i < content.weeks.length; i++) {
      var w = content.weeks[i];
      for (var j = 0; j < w.topics.length; j++) if (w.topics[j].id === id) return { week: w, topic: w.topics[j] };
    }
    return null;
  }
  function weekTasksDone(w) {
    var tasks = (content.weekTests[String(w.n)].tasks || []);
    var done = 0;
    tasks.forEach(function (t, i) { if (state.tasks[String(w.n) + '-' + i]) done++; });
    return { done: done, total: tasks.length };
  }

  // ================= главная =================
  function renderHome() {
    var totalTopics = 0, doneTopics = 0, sumP = 0, cntP = 0;
    content.weeks.forEach(function (w) {
      w.topics.forEach(function (t) {
        totalTopics++;
        var p = state.topics[t.id] || {};
        if (p.done) doneTopics++;
        var s = pct(p.score, p.total);
        if (s !== null) { sumP += s; cntP++; }
      });
    });
    var html = '<h1>Учимся по шагам</h1>' +
      '<div class="goal">' + content.weeks.length + ' недель · ' + totalTopics + ' тем · теория, тест с меняющимися вопросами и практика; в конце недели — общий тест и 4 задания, включая код. Неделя 9 — бонус про оконные функции.</div>' +
      '<div class="card">' +
      '<div class="hrow"><span>Пройдено тем</span><span class="hval">' + doneTopics + ' из ' + totalTopics + '</span></div>' +
      '<div class="pbar"><i style="width:' + Math.round(doneTopics / totalTopics * 100) + '%"></i></div>' +
      '<div class="hrow"><span>Средний результат тестов</span><span class="hval">' + (cntP ? Math.round(sumP / cntP) + '%' : '—') + '</span></div>' +
      '</div>';

    content.weeks.forEach(function (w) {
      var done = 0, sc = 0, ct = 0;
      w.topics.forEach(function (t) {
        var p = state.topics[t.id] || {};
        if (p.done) done++;
        var s = pct(p.score, p.total);
        if (s !== null) { sc += s; ct++; }
      });
      var wt = state.weeks[String(w.n)] || {};
      var wtP = pct(wt.score, wt.total);
      var tk = weekTasksDone(w);
      html += '<a class="card" href="#/w/' + w.n + '">' +
        '<div class="week"><div class="num">' + w.n + '</div><div style="flex:1;min-width:0">' +
        '<div class="t">' + esc(w.title) + '</div>' +
        '<div class="g">' + done + ' из 3 тем' + (ct ? ' · тесты ' + Math.round(sc / ct) + '%' : '') +
        (wtP !== null ? ' · итог ' + wtP + '%' : '') + ' · задания ' + tk.done + '/' + tk.total + '</div></div>' +
        '<div class="chev">›</div></div>' +
        '<div class="pbar"><i style="width:' + Math.round(done / 3 * 100) + '%"></i></div>' +
        '</a>';
    });

    html += '<div class="links">Документы: <a href="files/plan.pdf">план на 8 недель</a> · ' +
      '<a href="files/otgruzki.csv">otgruzki.csv</a> · ' +
      '<a href="/sql/">тренажёр SQL</a> · <a href="/functions/">функции Python</a> · <a href="/sber/">квиз</a></div>';

    view.innerHTML = html;
  }

  // ================= неделя =================
  function renderWeek(n) {
    var w = weekByN(n);
    if (!w) { location.hash = '#/'; return; }
    var html = '<a class="back" href="#/">‹ Все недели</a>' +
      '<h1>Неделя ' + w.n + '. ' + esc(w.title) + '</h1>' +
      '<div class="goal">' + esc(w.goal) + '</div>';

    w.topics.forEach(function (t) {
      var p = state.topics[t.id] || {};
      var s = pct(p.score, p.total);
      html += '<div class="card topic">' +
        '<div class="body" data-go="#/t/' + t.id + '">' +
        '<div class="tt">' + esc(t.title) + (s !== null ? badge(s) : '') + '</div>' +
        '<div class="meta">' + t.mins + ' мин' + (p.practice ? ' · практика ✓' : '') + '</div>' +
        '</div>' +
        '<button class="tbtn' + (p.done ? ' done' : '') + '" data-done="' + t.id + '" aria-label="тема пройдена">' +
        (p.done ? '✓' : '○') + '</button>' +
        '</div>';
    });

    var wt = state.weeks[String(w.n)] || {};
    var wtP = pct(wt.score, wt.total);
    var tk = weekTasksDone(w);
    html += '<h2>Конец недели</h2>';
    html += '<a class="card" href="#/wt/' + w.n + '"><div class="hrow"><div>' +
      '<div class="t" style="font-weight:700">Итоговый тест недели</div>' +
      '<div class="g" style="font-size:13px;color:#55665b">вопросы каждый раз другие · лучший результат сохраняется</div></div>' +
      '<div>' + (wtP !== null ? badge(wtP) : '<span class="chev">›</span>') + '</div></div></a>';
    html += '<a class="card" href="#/wp/' + w.n + '"><div class="hrow"><div>' +
      '<div class="t" style="font-weight:700">Практика недели</div>' +
      '<div class="g" style="font-size:13px;color:#55665b">' + tk.total + ' задания: код, вопросы, разбор · сделано ' + tk.done + ' из ' + tk.total + '</div></div>' +
      '<div class="chev">›</div></div></a>';

    view.innerHTML = html;
  }

  // ================= тест =================
  function quizHtml(questions) {
    var h = '';
    questions.forEach(function (q, i) {
      h += '<div class="q" data-qi="' + i + '"><div class="qt">' + (i + 1) + '. ' + esc(q.q) + '</div>';
      q.o.forEach(function (opt, k) {
        h += '<button class="opt" data-q="' + i + '" data-o="' + k + '">' + esc(opt) + '</button>';
      });
      h += '<div class="expl"></div></div>';
    });
    return h;
  }

  function bindQuiz(root, questions, onDone) {
    var answered = {}, correct = 0;
    root.addEventListener('click', function (e) {
      var b = e.target.closest('.opt');
      if (!b || b.disabled) return;
      var qi = Number(b.dataset.q), oi = Number(b.dataset.o);
      if (answered[qi]) return;
      var q = questions[qi], box = b.closest('.q');
      answered[qi] = true;
      var good = oi === q.a;
      if (good) correct++;
      Array.prototype.forEach.call(box.querySelectorAll('.opt'), function (btn) {
        btn.disabled = true;
        var k = Number(btn.dataset.o);
        if (k === q.a) btn.classList.add('right');
        else if (k === oi) btn.classList.add('wrong');
      });
      var exEl = box.querySelector('.expl');
      exEl.textContent = (good ? 'Верно. ' : 'Неверно. ') + q.e;
      exEl.classList.add('show');
      if (Object.keys(answered).length === questions.length) onDone(correct, questions.length);
    });
  }

  function resultHtml(score, total) {
    var p = pct(score, total), r = rec(p);
    return '<div class="big">' + p + '%</div><div>правильно ' + score + ' из ' + total + '</div>' +
      '<div class="rec"><b>' + r.title + '.</b> ' + r.text + '</div>';
  }

  // ================= тема =================
  function renderTopic(id) {
    var f = findTopic(id);
    if (!f) { location.hash = '#/'; return; }
    var t = f.topic, w = f.week, p = state.topics[t.id] || {};
    var h = '<a class="back" href="#/w/' + w.n + '">‹ Неделя ' + w.n + '</a>' +
      '<h1>' + esc(t.title) + '</h1>' +
      '<div class="goal">' + t.mins + ' минут · теория → тест → практика</div>';

    h += '<div class="done-toggle' + (p.done ? ' on' : '') + '" id="doneToggle">' +
      '<div class="box">' + (p.done ? '✓' : '') + '</div>' +
      '<div><div class="lbl">' + (p.done ? 'Тема пройдена' : 'Отметить тему пройденной') + '</div>' +
      '<div class="sub2">галочка видна в списке недели</div></div></div>';

    h += '<div class="theory">';
    t.theory.forEach(function (b) {
      if (b.h) h += '<h3>' + esc(b.h) + '</h3>';
      if (b.p) h += '<p>' + esc(b.p) + '</p>';
      if (b.ul) h += '<ul>' + b.ul.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>';
      if (b.code) h += '<pre>' + esc(b.code) + '</pre>';
    });
    h += '</div>';

    var qs = topicQuestions(t);
    h += '<h2>Тест по теме</h2>' +
      '<div class="goal" style="margin-top:-4px">Вопросы берутся из банка случайно и каждый раз другие — можно проходить сколько угодно.</div>' +
      '<div id="quiz">' + quizHtml(qs) + '</div>' +
      '<div class="result" id="qres"></div>' +
      '<div class="row"><button class="btn ghost" id="retry">Пройти ещё раз (новые вопросы)</button></div>';

    h += '<h2>Практика</h2><div id="practice"></div>';

    view.innerHTML = h;

    var qres = document.getElementById('qres');
    if (p.total > 0) {
      var oldP = pct(p.score, p.total), r = rec(oldP);
      qres.className = 'result show ' + r.cls;
      qres.innerHTML = '<div class="big">' + oldP + '%</div><div>лучший результат: ' + p.score + ' из ' + p.total + '</div>' +
        '<div class="rec"><b>' + r.title + '.</b> ' + r.text + '</div>';
    }

    bindQuiz(document.getElementById('quiz'), qs, function (score, total) {
      qres.className = 'result show ' + rec(pct(score, total)).cls;
      qres.innerHTML = resultHtml(score, total);
      api('topic', { topic: t.id, score: score, total: total }).then(function (res) {
        apply(res);
      }).catch(function () {});
    });

    document.getElementById('retry').onclick = function () { renderTopic(id); };
    document.getElementById('doneToggle').onclick = function () {
      var now = !(state.topics[t.id] || {}).done;
      api('topic', { topic: t.id, done: now }).then(function (res) {
        apply(res); renderTopic(id);
      }).catch(function () {});
    };

    renderPractice('topic', t.id, t.practice, p.practice);
  }

  // ================= практика темы (короткая) =================
  function renderPractice(kind, id, pr, isDone) {
    var box = document.getElementById('practice');
    if (!pr) { box.innerHTML = '<div class="card">Практики нет — переходи к практическим заданиям недели.</div>'; return; }
    var h = '<div class="practice"><div class="pt">' + (kind === 'week' ? 'Задание недели' : 'Задание') + '</div>' +
      '<div class="tx">' + esc(pr.text) + '</div>';
    if (pr.mode === 'open') {
      h += '<textarea id="pOpen" placeholder="Напиши ответ здесь..."></textarea>' +
        '<div class="row"><button class="btn" id="pShow">Показать разбор</button></div>' +
        '<div id="pExp" style="display:none">' +
        '<div class="card" style="margin-top:4px">' + esc(pr.expl || '') + '</div>' +
        '<button class="btn" id="pOk">Сверился — засчитать</button></div>';
    } else {
      h += '<input type="text" id="pIn" placeholder="Ответ" autocomplete="off">' +
        '<div class="row"><button class="btn" id="pCheck">Проверить</button></div>' +
        '<div id="pMsg" class="hint"></div>';
    }
    if (pr.hint) h += '<div class="hint"><details><summary>Подсказка</summary>' + esc(pr.hint) + '</details></div>';
    if (isDone) h += '<div class="ok-msg" style="margin-top:8px">Практика выполнена ✓</div>';
    h += '</div>';
    box.innerHTML = h;

    function mark() {
      var body = kind === 'week' ? { week: Number(id), practice: true } : { topic: id, practice: true };
      api(kind === 'week' ? 'week' : 'topic', body).then(function (res) {
        apply(res);
        if (kind === 'week') renderWeek(id); else renderTopic(id);
      }).catch(function () {});
    }

    if (pr.mode === 'open') {
      document.getElementById('pShow').onclick = function () {
        document.getElementById('pExp').style.display = 'block';
        document.getElementById('pShow').style.display = 'none';
      };
      document.getElementById('pOk').onclick = mark;
    } else {
      document.getElementById('pCheck').onclick = function () {
        var v = norm(document.getElementById('pIn').value);
        var ok = (pr.answers || []).some(function (a) { return norm(a) === v; });
        var msg = document.getElementById('pMsg');
        if (ok) {
          msg.innerHTML = '<span class="ok-msg">Верно! ' + esc(pr.expl || '') + '</span>';
          mark();
        } else {
          msg.innerHTML = '<span style="color:#a12b2b">Не сходится. Попробуй ещё раз или открой подсказку.</span>';
        }
      };
    }
  }

  // ================= Python в браузере =================
  var wk = null, wkSeq = 0, wkWait = {};

  function getWorker() {
    if (wk) return wk;
    wk = new Worker('worker.js');
    wk.onmessage = function (e) {
      var m = e.data || {};
      if (m.type === 'ready') return;
      if (m.type === 'fatal') {
        Object.keys(wkWait).forEach(function (id) {
          var w = wkWait[id]; clearTimeout(w.timer);
          w.resolve({ passed: 0, total: 0, error: 'Не удалось запустить Python: ' + m.message });
          delete wkWait[id];
        });
        return;
      }
      if (m.type === 'result' && wkWait[m.id]) {
        var w = wkWait[m.id]; clearTimeout(w.timer);
        w.resolve(m.result);
        delete wkWait[m.id];
      }
    };
    wk.onerror = function () {};
    return wk;
  }

  function runPython(code, func, tests) {
    return new Promise(function (resolve) {
      var w = getWorker();
      var id = ++wkSeq;
      var timer = setTimeout(function () {
        if (wkWait[id]) {
          delete wkWait[id];
          try { wk.terminate(); } catch (e) {}
          wk = null;
          resolve({ passed: 0, total: tests.length, error: 'Слишком долго — похоже на бесконечный цикл. Проверь условие выхода.' });
        }
      }, 25000);
      wkWait[id] = { resolve: resolve, timer: timer };
      w.postMessage({ type: 'check', id: id, code: code, func: func, tests: tests });
    });
  }

  // ================= практика недели: 4 задания =================
  function renderWeekTasks(n) {
    var w = weekByN(n), wt = content.weekTests[String(n)];
    if (!w || !wt) { location.hash = '#/'; return; }
    var tasks = wt.tasks || [];
    var tk = weekTasksDone(w);
    view.innerHTML = '<a class="back" href="#/w/' + n + '">‹ Неделя ' + n + '</a>' +
      '<h1>Практика недели ' + n + '</h1>' +
      '<div class="goal" id="wgoal">' + esc(w.title) + ' · сделано ' + tk.done + ' из ' + tk.total + '</div>' +
      '<div id="tasks"></div>';
    var root = document.getElementById('tasks');

    tasks.forEach(function (task, i) {
      var tid = n + '-' + i;
      var done = !!state.tasks[tid];
      var kindLabel = task.kind === 'code' ? 'код' : (task.kind === 'open' ? 'разбор' : 'вопрос');
      var card = document.createElement('div');
      card.className = 'practice';
      var inner = '<div class="pt">Задание ' + (i + 1) + '<span class="badge b-pend" style="margin-left:8px">' + kindLabel + '</span></div>' +
        '<div class="tx">' + esc(task.text) + '</div>';
      if (task.kind === 'code') {
        inner += '<textarea class="code" id="code-' + i + '" spellcheck="false">' + esc(task.starter || '') + '</textarea>' +
          '<div class="row"><button class="btn" id="run-' + i + '">Проверить код</button></div>' +
          '<div class="hint" id="msg-' + i + '"></div>';
      } else if (task.kind === 'open') {
        inner += '<textarea id="open-' + i + '" placeholder="Напиши ответ..."></textarea>' +
          '<div class="row"><button class="btn" id="show-' + i + '">Показать разбор</button></div>' +
          '<div id="exp-' + i + '" style="display:none">' +
          '<div class="card">' + esc(task.expl || '') + '</div>' +
          '<button class="btn" id="ok-' + i + '">Сверился — засчитать</button></div>';
      } else {
        inner += '<input type="text" id="in-' + i + '" placeholder="Ответ" autocomplete="off">' +
          '<div class="row"><button class="btn" id="chk-' + i + '">Проверить</button></div>' +
          '<div class="hint" id="msg-' + i + '"></div>';
      }
      if (task.hint) inner += '<div class="hint"><details><summary>Подсказка</summary>' + esc(task.hint) + '</details></div>';
      inner += '<div class="ok-msg" id="done-' + i + '" style="margin-top:8px' + (done ? '' : ';display:none') + '">Выполнено ✓</div>';
      card.innerHTML = inner;
      root.appendChild(card);

      function markDone() {
        api('task', { task_id: tid, done: true }).then(function (res) {
          apply(res);
          document.getElementById('done-' + i).style.display = 'block';
          var t2 = weekTasksDone(w);
          document.getElementById('wgoal').textContent = w.title + ' · сделано ' + t2.done + ' из ' + t2.total;
        }).catch(function () {});
      }

      if (task.kind === 'code') {
        document.getElementById('run-' + i).onclick = function () {
          var msg = document.getElementById('msg-' + i);
          msg.innerHTML = '<span style="color:#55665b">Запускаю Python… первый запуск занимает несколько секунд.</span>';
          runPython(document.getElementById('code-' + i).value, task.func, task.tests).then(function (r) {
            if (r.error) {
              msg.innerHTML = '<span style="color:#a12b2b">' + esc(r.error) + '</span>';
            } else {
              msg.innerHTML = '<span class="ok-msg">Все тесты прошли (' + r.passed + ' из ' + r.total + ').</span>';
              markDone();
            }
          });
        };
      } else if (task.kind === 'open') {
        document.getElementById('show-' + i).onclick = function () {
          document.getElementById('exp-' + i).style.display = 'block';
          document.getElementById('show-' + i).style.display = 'none';
        };
        document.getElementById('ok-' + i).onclick = markDone;
      } else {
        document.getElementById('chk-' + i).onclick = function () {
          var v = norm(document.getElementById('in-' + i).value);
          var ok = (task.answers || []).some(function (a) { return norm(a) === v; });
          var msg = document.getElementById('msg-' + i);
          if (ok) {
            msg.innerHTML = '<span class="ok-msg">Верно! ' + esc(task.expl || '') + '</span>';
            markDone();
          } else {
            msg.innerHTML = '<span style="color:#a12b2b">Не сходится. Попробуй ещё раз или открой подсказку.</span>';
          }
        };
      }
    });
  }

  // ================= итоговый тест недели =================
  function renderWeekTest(n) {
    var w = weekByN(n);
    if (!w || !content.weekTests[String(n)]) { location.hash = '#/'; return; }
    var saved = state.weeks[String(n)] || {};
    var qs = weekQuestions(n);
    view.innerHTML = '<a class="back" href="#/w/' + n + '">‹ Неделя ' + n + '</a>' +
      '<h1>Итоговый тест · неделя ' + n + '</h1>' +
      '<div class="goal">' + esc(w.title) + ' · ' + qs.length + ' вопросов · вопросы берутся случайно, каждый раз другие</div>' +
      '<div id="quiz">' + quizHtml(qs) + '</div>' +
      '<div class="result" id="qres"></div>' +
      '<div class="row"><button class="btn ghost" id="retry">Пройти ещё раз (новые вопросы)</button></div>';

    var qres = document.getElementById('qres');
    if (saved.total > 0) {
      var p = pct(saved.score, saved.total), r = rec(p);
      qres.className = 'result show ' + r.cls;
      qres.innerHTML = '<div class="big">' + p + '%</div><div>лучший результат: ' + saved.score + ' из ' + saved.total + '</div>' +
        '<div class="rec"><b>' + r.title + '.</b> ' + r.text + '</div>';
    }

    bindQuiz(document.getElementById('quiz'), qs, function (score, total) {
      var p = pct(score, total), r = rec(p);
      qres.className = 'result show ' + r.cls;
      var html = resultHtml(score, total);
      if (p < 70) {
        var weak = w.topics.filter(function (t) {
          var tp = state.topics[t.id] || {};
          var s = pct(tp.score, tp.total);
          return s === null || s < 70;
        });
        if (weak.length) {
          html += '<div class="rec">Повторить темы: ' + weak.map(function (t) {
            return '<a href="#/t/' + t.id + '">' + esc(t.title) + '</a>';
          }).join(', ') + '</div>';
        }
      }
      qres.innerHTML = html;
      api('week', { week: Number(n), score: score, total: total }).then(apply).catch(function () {});
    });
    document.getElementById('retry').onclick = function () { renderWeekTest(n); };
  }

  // ================= роутер =================
  function route() {
    var h = location.hash.replace(/^#/, '') || '/';
    window.scrollTo(0, 0);
    if (h === '/' || h === '') return renderHome();
    var m;
    if ((m = h.match(/^\/w\/(\d+)$/))) return renderWeek(m[1]);
    if ((m = h.match(/^\/t\/(\w+)$/))) return renderTopic(m[1]);
    if ((m = h.match(/^\/wt\/(\d+)$/))) return renderWeekTest(m[1]);
    if ((m = h.match(/^\/wp\/(\d+)$/))) return renderWeekTasks(m[1]);
    location.hash = '#/';
  }

  view.addEventListener('click', function (e) {
    var done = e.target.closest('[data-done]');
    if (done) {
      e.stopPropagation();
      var id = done.getAttribute('data-done');
      var now = !(state.topics[id] || {}).done;
      api('topic', { topic: id, done: now }).then(function (res) {
        apply(res); route();
      }).catch(function () {});
      return;
    }
    var go = e.target.closest('[data-go]');
    if (go) location.hash = go.getAttribute('data-go');
  });

  window.addEventListener('hashchange', route);

  // ================= старт =================
  Promise.all([
    fetch('content.json').then(function (r) { return r.json(); }),
    api('state')
  ]).then(function (res) {
    content = res[0];
    apply(res[1]);
    route();
  }).catch(function (err) {
    if (String(err) !== 'Error: denied') {
      view.innerHTML = '<div class="card center">Не загрузилось. Проверь связь и обнови страницу.</div>';
    }
  });
})();
