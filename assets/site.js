// Быстрый выход: заменяем страницу, чтобы кнопка «назад» не вернула сюда
document.querySelectorAll('[data-exit]').forEach(function (a) {
  a.addEventListener('click', function (e) { e.preventDefault(); location.replace(a.href); });
});
// Счётчик в списке вещей
document.querySelectorAll('.bag').forEach(function (box) {
  var out = box.querySelector('[data-count]'), all = box.querySelectorAll('input');
  box.addEventListener('change', function () {
    out.textContent = 'Собрано ' + box.querySelectorAll('input:checked').length + ' из ' + all.length;
  });
});
// Поиск по вопросам и статьям
var field = document.querySelector('[data-search]');
if (field) {
  var items = document.querySelectorAll('[data-find]'), none = document.querySelector('[data-none]');
  var norm = function (s) { return s.toLowerCase().replace(/ё/g, 'е').replace(/\u00a0/g, ' '); };
  field.addEventListener('input', function () {
    var words = norm(field.value).split(/\s+/).filter(Boolean).map(function (w) { return w.length > 3 ? w.slice(0, -1) : w; });
    var shown = 0;
    items.forEach(function (el) {
      var text = norm(el.getAttribute('data-find'));
      var ok = words.every(function (w) { return text.indexOf(w) > -1; });
      el.hidden = !ok; if (ok) shown++;
    });
    none.hidden = shown > 0;
  });
}
// На телефоне текущий этап виден сразу
var tab = document.querySelector('.tabs [aria-current]');
if (tab) tab.parentNode.scrollLeft = tab.offsetLeft - 60;
