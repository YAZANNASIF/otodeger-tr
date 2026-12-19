const node = id => document.getElementById(id);
const catalog = JSON.parse(node('arac-verileri').textContent);
const mark = node('marka'), series = node('seri'), vehicle = node('arac_id'), year = node('yil'), button = node('tahmin-btn');
if (mark) {
  const collator = new Intl.Collator('tr');
  const unique = list => [...new Set(list)].sort(collator.compare);
  function fill(el, options, placeholder) {
    el.replaceChildren(new Option(placeholder, ''), ...options.map(([value,label]) => new Option(label,String(value))));
    el.disabled = options.length === 0;
  }
  const pairs = items => items.map(x => [x,x]);
  fill(mark,pairs(unique(catalog.map(x => x.marka))),'Marka seçin');
  mark.addEventListener('change', () => {
    fill(series,pairs(unique(catalog.filter(x => x.marka === mark.value).map(x => x.seri))),'Seri seçin');
    series.dispatchEvent(new Event('change'));
  });
  series.addEventListener('change', () => {
    fill(vehicle,catalog.filter(x => x.marka === mark.value && x.seri === series.value)
      .map(x => [x.arac_id,[x.model,x.yakit,x.vites,x.kasa].join(' · ')]),'Model seçin');
    vehicle.dispatchEvent(new Event('change'));
  });
  let requestNumber = 0;
  vehicle.addEventListener('change', async () => {
    const token = ++requestNumber;
    fill(year,[],'Önce model seçin');
    button.disabled = true;
    node('form-note').textContent = '';
    if (!vehicle.value) return;
    try {
      const response = await fetch('/arac-yillari/'+encodeURIComponent(vehicle.value));
      if (!response.ok) throw Error();
      const {yillar} = await response.json();
      if (token !== requestNumber) return;
      fill(year,pairs(yillar),'Yıl seçin');
      node('form-note').textContent = yillar.length ? '' : 'Bu model için yıl bulunamadı.';
    } catch {
      if (token === requestNumber) node('form-note').textContent='Model yılları alınamadı. Modeli yeniden seçin.';
    }
  });
  year.addEventListener('change', () => { button.disabled = !year.value; });
  node('arac-form').addEventListener('submit', () => {
    button.disabled = true;
    button.textContent='Hesaplanıyor…';
  });
}
