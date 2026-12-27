"""Собирает одну HTML-таблицу со всеми бесплатными моделями из
RitOnchain/awesome-free-ai-apis (data/providers.json + data/models.json)."""
import json, sys, pathlib

OUT = pathlib.Path(__file__).parent
rows = json.loads((OUT / 'rows.json').read_text())

TYPES = {'chat': 'чат', 'embedding': 'эмбеддинги', 'transcription': 'расшифровка аудио',
         'moderation': 'модерация', 'image': 'картинки', 'speech': 'озвучка (TTS)',
         'ocr': 'распознавание текста', 'video': 'видео', 'rerank': 'реранк'}

html_doc = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Бесплатные AI API — таблица моделей</title>
<style>
  :root { color-scheme: light dark; --bd:#d0d7de; --bg:#fff; --fg:#1f2328; --mut:#57606a; --hl:#fff8c5; }
  @media (prefers-color-scheme: dark) { :root { --bd:#30363d; --bg:#0d1117; --fg:#e6edf3; --mut:#8b949e; --hl:#3b2e00; } }
  body { font: 14px/1.4 -apple-system, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 16px; background: var(--bg); color: var(--fg); }
  h1 { font-size: 20px; margin: 0 0 4px; }
  .sub { color: var(--mut); margin-bottom: 12px; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; position: sticky; top: 0; background: var(--bg); padding: 8px 0; z-index: 2; }
  input, select { padding: 6px 8px; border: 1px solid var(--bd); border-radius: 6px; background: var(--bg); color: var(--fg); font: inherit; }
  input[type=search] { min-width: 240px; flex: 1 1 240px; }
  .count { align-self: center; color: var(--mut); }
  table { border-collapse: collapse; width: 100%; font-size: 13px; }
  th, td { border-bottom: 1px solid var(--bd); padding: 5px 7px; text-align: left; vertical-align: top; }
  th { cursor: pointer; white-space: nowrap; position: sticky; top: 46px; background: var(--bg); user-select: none; }
  th span { color: var(--mut); font-size: 10px; }
  tbody tr:hover { background: var(--hl); }
  .num { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .mut { color: var(--mut); }
  .tag { display: inline-block; padding: 1px 6px; border-radius: 10px; border: 1px solid var(--bd); font-size: 11px; white-space: nowrap; }
  .t-permanent { border-color: #2da44e; color: #2da44e; }
  .t-renewable { border-color: #bf8700; color: #bf8700; }
  .t-trial { border-color: #8250df; color: #8250df; }
  .t-local { border-color: var(--mut); color: var(--mut); }
  a { color: #0969da; }
  @media (prefers-color-scheme: dark) { a { color: #58a6ff; } }
  .note { color: var(--mut); font-size: 12px; margin-top: 14px; }
</style>
</head>
<body>
<h1>Бесплатные AI API — все модели</h1>
<div class="sub">Источник: github.com/RitOnchain/awesome-free-ai-apis (data на 10.12.2026). Продаваемых/платных моделей нет: это «бесплатные» роуты провайдеров с их лимитами.
__TOTAL__ строк (__ROUTES__ у __NP__ провайдеров + __LOCAL__ локальных моделей).</div>
<div class="bar">
  <input type="search" id="q" placeholder="Поиск: модель, id, провайдер…">
  <select id="type"><option value="">Все типы</option>__TYPESH__</select>
  <select id="tier"><option value="">Все тарифы</option><option value="постоянный">постоянный</option><option value="обновляемая квота">обновляемая квота</option><option value="пробный">пробный</option><option value="локально">локально</option></select>
  <select id="card"><option value="">Карта: любая</option><option value="нет">без карты</option><option value="да">нужна карта</option></select>
  <span class="count" id="count"></span>
</div>
<table>
<thead><tr>
  <th data-k="model">Модель <span>▲▼</span></th>
  <th data-k="provider">Провайдер <span>▲▼</span></th>
  <th data-k="type">Тип <span>▲▼</span></th>
  <th data-k="context">Контекст <span>▲▼</span></th>
  <th data-k="tier">Тариф <span>▲▼</span></th>
  <th data-k="card">Карта <span>▲▼</span></th>
  <th data-k="phone">Тел. <span>▲▼</span></th>
  <th data-k="rate">Лимит</th>
  <th data-k="quota">Квота / что бесплатно</th>
  <th data-k="base_url">Base URL</th>
</tr></thead>
<tbody id="tb"></tbody>
</table>
<div class="note">«Роут» — пара провайдер + модель; одна модель часто доступна у нескольких хостов (это и есть бесплатный failover). Провайдеры с меткой «пробный» дают разовый стартовый баланс, «обновляемая квота» — периодически пополняется, «постоянный» — постоянный бесплатный тариф. Данные собраны автором репозитория 10.12.2026; лимиты меняются — сверяй на странице провайдера. Флаги: models-unconfirmed — состав моделей не подтверждён, amount-unpublished — сумма не опубликована.</div>
<script>
const ROWS = __DATA__;
const TYPES = __TYPES__;
const tb = document.getElementById('tb'), q = document.getElementById('q'),
      ft = document.getElementById('type'), fr = document.getElementById('tier'),
      fc = document.getElementById('card'), cnt = document.getElementById('count');
let sortK = 'provider', sortDir = 1;
function ctx(v){ if(!v) return '—'; if(v>=1000000) return (v/1048576).toFixed(1).replace('.0','')+'M'; return Math.round(v/1000)+'K'; }
function esc(s){ return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function draw(){
  const term = q.value.trim().toLowerCase();
  const type = ft.value, tier = fr.value, card = fc.value;
  let r = ROWS.filter(x => {
    if (type && x.type !== type) return false;
    if (tier && x.tier !== tier) return false;
    if (card && x.card !== card) return false;
    if (term) {
      const hay = (x.model+' '+x.id+' '+x.provider+' '+x.base_url).toLowerCase();
      if (!hay.includes(term)) return false;
    }
    return true;
  });
  r.sort((a,b) => {
    let va = a[sortK], vb = b[sortK];
    if (sortK === 'context') { va = +va || 0; vb = +vb || 0; return (va-vb)*sortDir; }
    va = String(va||'') + (sortK==='model' ? ' '+a.provider : '');
    vb = String(vb||'') + (sortK==='model' ? ' '+b.provider : '');
    return va.localeCompare(vb,'ru')*sortDir;
  });
  cnt.textContent = 'Показано: ' + r.length + ' из ' + ROWS.length;
  tb.innerHTML = r.map(x => `<tr>
    <td><b>${esc(x.model)}</b><div class="mut">${esc(x.id)}</div></td>
    <td>${esc(x.provider)}</td>
    <td>${esc(TYPES[x.type]||x.type)}</td>
    <td class="num">${esc(ctx(x.context))}</td>
    <td><span class="tag t-${x.tier==='постоянный'?'permanent':x.tier==='обновляемая квота'?'renewable':x.tier==='пробный'?'trial':'local'}">${esc(x.tier)}</span></td>
    <td>${esc(x.card||'—')}</td>
    <td>${esc(x.phone||'—')}</td>
    <td>${esc(x.rate||'—')}</td>
    <td>${esc(x.quota||'—')}</td>
    <td><code style="font-size:11px">${esc(x.base_url||'—')}</code></td>
  </tr>`).join('');
}
document.querySelectorAll('th[data-k]').forEach(th => th.addEventListener('click', () => {
  const k = th.dataset.k;
  if (sortK === k) sortDir *= -1; else { sortK = k; sortDir = 1; }
  draw();
}));
[q, ft, fr, fc].forEach(el => el.addEventListener('input', draw));
draw();
</script>
</body>
</html>
"""

routes = [r for r in rows if r['tier'] != 'локально']
provs = len({r['provider'] for r in routes})
types = sorted({r['type'] for r in rows})
typesh = ''.join(f'<option value="{t}">{TYPES.get(t, t)}</option>' for t in types)

page = (html_doc
        .replace('__TOTAL__', str(len(rows)))
        .replace('__ROUTES__', str(len(routes)))
        .replace('__NP__', str(provs))
        .replace('__LOCAL__', str(len(rows) - len(routes)))
        .replace('__TYPESH__', typesh)
        .replace('__TYPES__', json.dumps(TYPES, ensure_ascii=False))
        .replace('__DATA__', json.dumps(rows, ensure_ascii=False)))
out = OUT / 'free-ai-apis-models.html'
out.write_text(page, encoding='utf-8')
print(out, len(page), 'bytes;', len(rows), 'rows')
