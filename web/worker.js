/* Проверка кода Python в браузере: Pyodide лежит в /functions/pyodide/ */
importScripts('/functions/pyodide/pyodide.js');

const HARNESS = `
import json

def _cmp(a, b):
    if isinstance(b, float) or isinstance(a, float):
        try:
            return abs(float(a) - float(b)) <= 1e-6
        except Exception:
            return False
    if isinstance(b, (list, tuple)) and isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_cmp(x, y) for x, y in zip(a, b))
    if isinstance(b, dict) and isinstance(a, dict):
        return set(a.keys()) == set(b.keys()) and all(_cmp(a[k], b[k]) for k in b)
    if isinstance(b, bool) or isinstance(a, bool):
        return a is b
    return a == b

def _short(v):
    s = repr(v)
    return s if len(s) <= 90 else s[:87] + '...'

def _check(code, func, tests):
    ns = {}
    try:
        exec(code, ns)
    except Exception as e:
        return {"passed": 0, "total": len(tests), "error": "Ошибка в коде: " + type(e).__name__ + ": " + str(e)[:200]}
    fn = ns.get(func)
    if not callable(fn):
        return {"passed": 0, "total": len(tests), "error": "Функция " + func + " не найдена. Имя менять нельзя."}
    for i, t in enumerate(tests):
        try:
            got = fn(*t["args"])
        except Exception as e:
            return {"passed": i, "total": len(tests),
                    "error": "Тест %d: ошибка %s: %s" % (i + 1, type(e).__name__, str(e)[:120])}
        if not _cmp(got, t["want"]):
            return {"passed": i, "total": len(tests),
                    "error": "Тест %d: при %s получилось %s, а ждали %s" % (i + 1, _short(t["args"]), _short(got), _short(t["want"]))}
    return {"passed": len(tests), "total": len(tests), "error": None}
`;

let pyodide = null;
let ready = null;

async function init() {
  pyodide = await loadPyodide({ indexURL: '/functions/pyodide/' });
  pyodide.runPython(HARNESS);
  postMessage({ type: 'ready' });
}

ready = init().catch(function (e) {
  postMessage({ type: 'fatal', message: String(e && e.message ? e.message : e) });
});

self.onmessage = async function (event) {
  const msg = event.data;
  if (msg.type !== 'check') return;
  try {
    await ready;
    pyodide.globals.set('__code', msg.code || '');
    pyodide.globals.set('__func', msg.func || '');
    pyodide.globals.set('__tests', JSON.stringify(msg.tests || []));
    const raw = pyodide.runPython(
      "import json as _j\n_j.dumps(_check(__code, __func, _j.loads(__tests)))"
    );
    postMessage({ type: 'result', id: msg.id, result: JSON.parse(raw) });
  } catch (e) {
    postMessage({
      type: 'result', id: msg.id,
      result: { passed: 0, total: (msg.tests || []).length, error: String(e && e.message ? e.message : e) }
    });
  }
};
