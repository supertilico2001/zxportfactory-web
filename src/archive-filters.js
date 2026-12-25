(() => {
  const toolbar = document.querySelector('.archive-filters');
  if (!toolbar) return;

  toolbar.addEventListener('click', event => {
    const filter = event.target.closest('button[data-filter]');
    if (!filter) return;
    const open = toolbar.querySelector('details[open]');
    if (!open) return;
    open.open = false;
    if (open.contains(filter)) open.querySelector('summary').focus();
  });

  toolbar.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const open = event.target.closest('details[open]');
    if (!open) return;
    open.open = false;
    open.querySelector('summary').focus();
  });

  document.addEventListener('click', event => {
    if (!toolbar.contains(event.target)) {
      const open = toolbar.querySelector('details[open]');
      if (open) open.open = false;
    }
  });
})();
