(() => {
  // Never substitute a generic platform image if the source preview disappears.
  function watchImages(root=document) {
    for (const img of root.querySelectorAll('img[data-story-image]')) {
      const failed = () => {
        img.hidden = true;
        const fallback = img.nextElementSibling;
        if (fallback?.classList.contains('image-unavailable')) fallback.hidden = false;
      };
      img.addEventListener('error', failed, {once:true});
      if (img.complete && !img.naturalWidth) failed();
    }
  }
  watchImages();
  const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const archive=document.querySelector('#archive-results');
  if(archive){
    const q=document.querySelector('#news-search');
    const buttons=[...document.querySelectorAll('[data-filter]')];
    const params=new URLSearchParams(location.search);
    const count=document.querySelector('#result-count'), range=document.querySelector('#archive-range');
    const original={html:archive.innerHTML,count:count.textContent,range:range.textContent};
    const english=document.documentElement.lang==='en', size=Number(archive.dataset.pageSize);
    const base=new URL(archive.dataset.archiveRoot,location.href);
    let filter=params.get('filter')||'all', current=1, revision=0, indexPromise;
    q.value=params.get('q')||'';
    const label=(es,en)=>english?en:es;
    function selected(){
      for(const b of buttons){const active=b.dataset.filter===filter;b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));}
    }
    function loadIndex(){
      if(!indexPromise)indexPromise=fetch(archive.dataset.archiveIndex).then(res=>{
        if(!res.ok)throw Error('archive unavailable');return res.json();
      }).then(rows=>{if(!Array.isArray(rows))throw Error('invalid archive');return rows;}).catch(err=>{indexPromise=null;throw err;});
      return indexPromise;
    }
    function matches(row,term){
      const platform=normalize(row.platform||'');
      const isConsole=/playstation|sega|nintendo|xbox|game boy|neo geo|switch|console/.test(platform);
      return (filter==='all'||(filter==='ai'&&row.ai)||row.category===filter||(row.topics||[]).includes(filter)||(filter==='games'&&['homebrew','ports','arcade'].includes(row.category))||(filter==='console'&&isConsole)||platform.includes(normalize(filter)))&&normalize(row.text).includes(term);
    }
    function resultNav(total){
      const nav=document.createElement('nav');nav.className='archive-pagination';
      nav.setAttribute('aria-label',label('Páginas de resultados','Result pages'));
      function control(n,title){const b=document.createElement('button');b.type='button';b.textContent=title;b.addEventListener('click',()=>{current=n;update(true);});return b;}
      if(current>1)nav.append(control(current-1,label('← Más recientes','← Newer')));
      const numbers=[...new Set([1,total,...Array.from({length:Math.min(total,current+2)-Math.max(1,current-2)+1},(_,i)=>Math.max(1,current-2)+i)])].sort((a,b)=>a-b);
      let last=0;
      for(const n of numbers){
        if(last&&n>last+1){const dots=document.createElement('span');dots.textContent='…';nav.append(dots);}
        if(n===current){const active=document.createElement('span');active.setAttribute('aria-current','page');active.textContent=n;nav.append(active);}
        else nav.append(control(n,String(n)));
        last=n;
      }
      if(current<total)nav.append(control(current+1,label('Más antiguas →','Older →')));
      return nav;
    }
    async function update(scroll=false){
      const rev=++revision, term=normalize(q.value.trim());
      selected();
      if(filter==='all'&&!term){
        archive.innerHTML=original.html;count.textContent=original.count;range.textContent=original.range;archive.removeAttribute('aria-busy');watchImages(archive);return;
      }
      archive.setAttribute('aria-busy','true');
      try{
        const rows=(await loadIndex()).filter(row=>matches(row,term));
        if(rev!==revision)return;
        const total=Math.max(1,Math.ceil(rows.length/size));current=Math.min(current,total);
        const start=(current-1)*size, chunk=rows.slice(start,start+size);
        const grid=document.createElement('div');grid.className='news-grid news-feed';
        let group, last;
        for(const row of chunk){
          if(row.date!==last){
            group=document.createElement('section');group.className='date-group';
            const h=document.createElement('h2');h.className='feed-date';const time=document.createElement('time');time.dateTime=row.date;time.textContent=row.day;h.append(time);group.append(h);grid.append(group);last=row.date;
          }
          const template=document.createElement('template');template.innerHTML=row.html;
          for(const node of template.content.querySelectorAll('[href],[src]')){
            for(const attr of ['href','src'])if(node.hasAttribute(attr))node.setAttribute(attr,new URL(node.getAttribute(attr),base).href);
          }
          group.append(template.content);
        }
        archive.replaceChildren(grid);
        if(!rows.length){const empty=document.createElement('p');empty.className='empty';empty.textContent=label('No se han encontrado noticias para esta búsqueda.','No stories match this search.');archive.append(empty);}
        if(total>1)archive.append(resultNav(total));
        count.textContent=String(rows.length);
        range.textContent=(rows.length?start+1:0)+'–'+Math.min(start+size,rows.length)+' '+label('de','of')+' '+rows.length;
        watchImages(archive);
        if(scroll){archive.scrollIntoView({block:'start'});grid.tabIndex=-1;grid.focus({preventScroll:true});}
      }catch(err){
        if(rev!==revision)return;
        archive.innerHTML=original.html;
        archive.querySelector('#archive-error').hidden=false;count.textContent=original.count;range.textContent=original.range;watchImages(archive);
      }finally{if(rev===revision)archive.removeAttribute('aria-busy');}
    }
    for(const b of buttons)b.addEventListener('click',()=>{filter=b.dataset.filter;current=1;update();});
    q.addEventListener('input',()=>{current=1;update();});
    if(filter!=='all'||q.value)update();
  }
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
