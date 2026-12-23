(() => {
  const q = document.querySelector('#news-search');
  const cards = [...document.querySelectorAll('.news-grid .card')];
  let filter = 'all';
  const params = new URLSearchParams(location.search);
  const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const buttons = [...document.querySelectorAll('[data-filter]')];
  function update() {
    const term = normalize(q?.value || '');
    let visible=0;
    for (const card of cards) {
      const platform=normalize(card.dataset.platform || '');
      const isConsole=/playstation|sega|nintendo|xbox|game boy|neo geo|switch|console/.test(platform);
      const match = (filter === 'all' || card.dataset.category === filter || (filter === 'console' && isConsole) || platform.includes(normalize(filter))) && normalize(card.innerText+' '+card.dataset.platform).includes(term);
      card.hidden=!match; if(match) visible++;
    }
    const empty=document.querySelector('#empty-results');
    if(empty) empty.hidden=visible!==0;
    const count=document.querySelector('#result-count');
    if(count) count.textContent=String(visible);
  }
  function select(value) {
    filter=value;
    buttons.forEach(b=>{b.classList.toggle('active',b.dataset.filter===value);b.setAttribute('aria-pressed',String(b.dataset.filter===value));});
    update();
  }
  buttons.forEach(b=>b.addEventListener('click',()=>select(b.dataset.filter)));
  if(q){q.value=params.get('q')||'';q.addEventListener('input',update);}
  if(params.get('filter')) select(params.get('filter')); else update();
  const dialog=document.querySelector('#search-dialog');
  document.querySelectorAll('[data-search-open]').forEach(b=>b.addEventListener('click',()=>{dialog.showModal();dialog.querySelector('input').focus();}));
  dialog?.querySelector('[data-close]')?.addEventListener('click',()=>dialog.close());
  dialog?.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
})();
