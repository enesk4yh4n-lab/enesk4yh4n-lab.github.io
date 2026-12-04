document.documentElement.classList.add('js');
const menu = document.querySelector('[data-menu]');
const nav = document.querySelector('#main-nav');
menu?.addEventListener('click', () => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
});
nav?.addEventListener('click', event => {
  if (event.target.closest('a')) {
    menu?.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') {
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
    menu.focus();
  }
});

const lightbox = document.querySelector('#lightbox');
let trigger;
document.querySelectorAll('[data-lightbox]').forEach(link => {
  link.addEventListener('click', event => {
    if (!lightbox?.showModal || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    trigger = link;
    const image = lightbox.querySelector('img');
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    lightbox.querySelector('figcaption').textContent = image.alt;
    lightbox.showModal();
  });
});
lightbox?.querySelector('button').addEventListener('click', () => lightbox.close());
lightbox?.addEventListener('click', event => { if (event.target === lightbox) lightbox.close(); });
lightbox?.addEventListener('close', () => trigger?.focus());

const normalize = value => value.toLocaleLowerCase('tr-TR').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replaceAll('ı', 'i');
const search = document.querySelector('#addon-search');
const panels = [...document.querySelectorAll('[data-catalog]')];
const tabs = [...document.querySelectorAll('[role="tab"]')];
const status = document.querySelector('#catalog-status');
function filterCatalog() {
  const query = normalize(search?.value.trim() || '');
  let visible = 0;
  panels.forEach(panel => {
    panel.querySelectorAll('[data-addon]').forEach(card => {
      card.hidden = !normalize(card.textContent).includes(query);
      if (!panel.hidden && !card.hidden) visible++;
    });
  });
  if (status) status.textContent = visible ? `${visible} eklenti gösteriliyor.` : 'Aramanıza uygun eklenti bulunamadı. Başka bir ad veya kod deneyin.';
}
function activateTab(tab, focus = false) {
  tabs.forEach(item => {
    const active = item === tab;
    item.setAttribute('aria-selected', String(active));
    item.tabIndex = active ? 0 : -1;
    const panel = document.getElementById(item.getAttribute('aria-controls'));
    if (panel) panel.hidden = !active;
  });
  if (focus) tab.focus();
  filterCatalog();
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => {
    activateTab(tab);
    history.replaceState(null, '', '#' + tab.id.replace('tab-', ''));
  });
  tab.addEventListener('keydown', event => {
    let next;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = tabs.length - 1;
    if (next !== undefined) { event.preventDefault(); activateTab(tabs[next], true); }
  });
});
if (tabs.length) {
  document.querySelector('[role="tablist"]').hidden = false;
  activateTab(tabs[location.hash === '#tizen' ? 1 : 0]);
  window.addEventListener('hashchange', () => {
    if (location.hash === '#android' || location.hash === '#tizen') activateTab(tabs[location.hash === '#tizen' ? 1 : 0]);
  });
}
search?.addEventListener('input', filterCatalog);

document.querySelectorAll('[data-copy]').forEach(button => {
  button.addEventListener('click', async () => {
    const field = document.getElementById(button.dataset.copy);
    const result = button.parentElement.querySelector('[role="status"]');
    try {
      await navigator.clipboard.writeText(field.value);
      result.textContent = 'Depo adresi kopyalandı.';
    } catch {
      field.focus(); field.select();
      result.textContent = 'Otomatik kopyalama kullanılamıyor. Seçili adresi kopyalayabilirsiniz.';
    }
  });
});
