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

const quizTimer = document.getElementById('quiz-timer');
if (quizTimer) {
    const startedAt = Number(quizTimer.dataset.startedAt);
    const updateQuizTimer = () => {
        const elapsed = Math.max(0, Math.floor(Date.now() / 1000 - startedAt));
        const minutes = String(Math.floor(elapsed / 60)).padStart(2, '0');
        const seconds = String(elapsed % 60).padStart(2, '0');
        quizTimer.textContent = `${minutes}:${seconds}`;
    };
    updateQuizTimer();
    window.setInterval(updateQuizTimer, 1000);
}
