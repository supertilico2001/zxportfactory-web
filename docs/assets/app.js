(() => {
  // Never substitute a generic platform image if the source preview disappears.
  for (const img of document.querySelectorAll('img[data-story-image]')) {
    const failed = () => {
      img.hidden = true;
      const fallback = img.nextElementSibling;
      if (fallback?.classList.contains('image-unavailable')) fallback.hidden = false;
    };
    img.addEventListener('error', failed, {once:true});
    if (img.complete && !img.naturalWidth) failed();
  }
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
      const match = (filter === 'all' || (filter === 'ai' && card.dataset.ai === 'true') || card.dataset.category === filter || (card.dataset.topics || '').split(' ').includes(filter) || (filter === 'games' && ['homebrew','ports','arcade'].includes(card.dataset.category)) || (filter === 'console' && isConsole) || platform.includes(normalize(filter))) && normalize(card.innerText+' '+card.dataset.platform).includes(term);
      card.hidden=!match; if(match) visible++;
    }
    for (const group of document.querySelectorAll('.date-group')) group.hidden = ![...group.querySelectorAll('.card')].some(card => !card.hidden);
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
  const forumSearch=document.querySelector('#forum-search');
  if(forumSearch){
    const categories=[...document.querySelectorAll('[data-forum-category]')];
    const sections=[...document.querySelectorAll('[data-forum-section]')];
    const filterForum=()=>{
      const term=normalize(forumSearch.value.trim());
      let visible=0;
      for(const row of categories){const match=normalize(row.dataset.search||'').includes(term);row.hidden=!match;if(match)visible++;}
      for(const section of sections)section.hidden=!Array.from(section.querySelectorAll('[data-forum-category]')).some(row=>!row.hidden);
      document.querySelector('#forum-count').textContent=String(visible);
      document.querySelector('#forum-empty').hidden=visible!==0;
    };
    forumSearch.addEventListener('input',filterForum);
    filterForum();
  }
  const nav=document.querySelector('.nav');
  const menu=nav?.querySelector('.menu-open');
  const groups=[...nav?.querySelectorAll('.nav-group') || []];
  function closeGroups(except) {
    groups.forEach(group=>{if(group!==except)group.open=false;});
  }
  function closeMenu() {
    closeGroups();
    nav?.classList.remove('menu-expanded');
    menu?.setAttribute('aria-expanded','false');
  }
  if(menu && nav){
    nav.classList.add('js-ready');
    menu.addEventListener('click',()=>{
      const open=nav.classList.toggle('menu-expanded');
      menu.setAttribute('aria-expanded',String(open));
      if(!open)closeGroups();
    });
    groups.forEach(group=>{
      group.addEventListener('toggle',()=>{if(group.open)closeGroups(group);});
    });
    nav.querySelectorAll('.nav-links a').forEach(link=>link.addEventListener('click',closeMenu));
    document.addEventListener('keydown',e=>{
      if(e.key!=='Escape')return;
      const group=groups.find(g=>g.open);
      if(group){group.open=false;group.querySelector('summary').focus();}
      else if(nav.classList.contains('menu-expanded')){closeMenu();menu.focus();}
    });
    document.addEventListener('click',e=>{
      if(!nav.contains(e.target))closeMenu();
      else if(!groups.some(g=>g.contains(e.target)))closeGroups();
    });
    window.matchMedia('(min-width:801px)').addEventListener('change',closeMenu);
  }
  const dialog=document.querySelector('#search-dialog');
  document.querySelectorAll('[data-search-open]').forEach(b=>b.addEventListener('click',()=>{closeMenu();dialog.showModal();dialog.querySelector('input').focus();}));
  dialog?.querySelector('[data-close]')?.addEventListener('click',()=>dialog.close());
  dialog?.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
})();
