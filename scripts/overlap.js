// The printed example and the assumptions remain readable without JavaScript.
(() => {
  const host = document.getElementById('reporting-overlap');
  if (!host) return;
  const { earlier, later, period } = host.dataset;
  const first = Number(earlier);
  const last = Number(later);
  const total = Number(period);
  if (![first, last, total].every(Number.isInteger) ||
      first < 0 || last < 0 || total < Math.max(first, last)) return;

  const minimum = Math.max(0, first + last - total);
  const maximum = Math.min(first, last);
  const panel = document.createElement('section');
  panel.className = 'overlap';
  panel.setAttribute('aria-labelledby', 'overlap-title');
  panel.innerHTML = `
    <p class="scenario">Hypothetical example</p>
    <div class="scenario-heading">
      <label id="overlap-title" for="both-years">Countries in both years</label>
      <strong id="both-count" aria-hidden="true"></strong>
    </div>
    <input type="range" step="1" id="both-years" aria-describedby="range-help">
    <div class="range-limits" aria-hidden="true"><span>${minimum}</span><span>${maximum}</span></div>
    <p id="range-help">Change the overlap with the slider or arrow keys. Each square represents one country in this example.</p>
    <div class="scenario-breakdown">
      <div class="country-grid" aria-hidden="true"></div>
      <ul aria-label="Groups of reporting countries"></ul>
    </div>
    <p class="scenario-result" role="status" aria-atomic="true"></p>`;
  const slider = panel.querySelector('input');
  slider.min = minimum;
  slider.max = maximum;
  slider.value = Math.round((minimum + maximum) / 2);

  const names = ['Both endpoints', '2016 endpoint only', '2023 endpoint only', '2017–2022 only'];
  const counts = names.map((name, index) => {
    const row = document.createElement('li');
    const key = document.createElement('span');
    key.className = 'group-' + index;
    const count = document.createElement('strong');
    row.append(key, name, count);
    panel.querySelector('ul').append(row);
    return count;
  });
  const grid = panel.querySelector('.country-grid');
  const squares = Array.from({length: total}, () => grid.appendChild(document.createElement('span')));

  function showGroups() {
    const both = slider.valueAsNumber;
    const before = first - both;
    const after = last - both;
    const middle = total - both - before - after;
    panel.querySelector('#both-count').textContent = both;
    let start = 0;
    [both, before, after, middle].forEach((size, index) => {
      counts[index].textContent = size;
      for (let i = start; i < start + size; i++) squares[i].className = 'group-' + index;
      start += size;
    });
    panel.querySelector('.scenario-result').textContent =
      `The net change is ${after} − ${before} = ${after - before}. The group reporting only in 2017–2022 has ${middle} ${middle === 1 ? "country" : "countries"}.`;
  }
  slider.addEventListener('input', showGroups);
  showGroups();
  host.append(panel);
})();
