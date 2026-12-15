const menu = document.querySelector('.menu');
const links = document.querySelector('#links');

const currentPath = location.pathname.replace(/\/$/, '/index.shtml');
for (const link of document.querySelectorAll('.mast nav a')) {
  if (link.pathname === currentPath) link.setAttribute('aria-current', 'page');
}

function expand(open) {
  menu.setAttribute('aria-expanded', String(open));
}

menu.hidden = false;
menu.addEventListener('click', () => expand(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) expand(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    expand(false);
    menu.focus();
  }
});
links.addEventListener('focusout', event => {
  if (!links.contains(event.relatedTarget) && event.relatedTarget !== menu) expand(false);
});
