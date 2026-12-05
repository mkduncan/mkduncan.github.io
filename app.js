'use strict';
(() => {
  const root = document.documentElement;
  const toggle = document.getElementById('theme-toggle');

  // The inline script in <head> has already chosen the theme; keep the controls in sync with it.
  function applyTheme(theme) {
    root.dataset.theme = theme;
    if (toggle) toggle.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = theme === 'dark' ? '#101820' : '#f6f8f7';
  }
  applyTheme(root.dataset.theme === 'light' ? 'light' : 'dark');

  if (toggle) {
    toggle.hidden = false;
    toggle.addEventListener('click', () => {
      const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      try { localStorage.setItem('mkduncan-theme', next); } catch { /* theme still works */ }
    });
  }

  const filters = document.getElementById('filters');
  const projects = [...document.querySelectorAll('.project[data-category]')];
  if (filters && projects.length) {
    filters.hidden = false;
    const buttons = [...filters.querySelectorAll('button[data-filter]')];
    const count = document.getElementById('filter-count');
    for (const button of buttons) button.addEventListener('click', () => {
      const filter = button.dataset.filter;
      for (const b of buttons) {
        const active = b === button;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }
      let visible = 0;
      for (const project of projects) {
        const match = filter === 'all' || project.dataset.category.split(/\s+/).includes(filter);
        project.hidden = !match;
        if (match) visible++;
      }
      if (count) count.textContent = `${visible} project${visible === 1 ? '' : 's'}`;
    });
  }
})();
