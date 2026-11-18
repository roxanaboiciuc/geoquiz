const menuButton = document.getElementById('menu-toggle');
const sideMenu = document.getElementById('side-menu');
menuButton?.addEventListener('click', () => {
    const open = sideMenu.classList.toggle('open');
    menuButton.setAttribute('aria-expanded', String(open));
    sideMenu.setAttribute('aria-hidden', String(!open));
});
document.addEventListener('click', (event) => {
    if (sideMenu?.classList.contains('open') && !sideMenu.contains(event.target) && !menuButton.contains(event.target)) {
        sideMenu.classList.remove('open');
        menuButton.setAttribute('aria-expanded', 'false');
        sideMenu.setAttribute('aria-hidden', 'true');
    }
});
