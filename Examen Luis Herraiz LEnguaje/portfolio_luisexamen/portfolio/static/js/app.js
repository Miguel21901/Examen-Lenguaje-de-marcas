document.querySelector('.nav-burger')?.addEventListener('click', () => {
  document.querySelector('.nav-links')?.classList.toggle('abierto');
});

setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => {
    el.style.transition = 'opacity .4s ease';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 400);
  });
}, 3800);

const secSkills = document.querySelector('.js-skills');
if (secSkills) {
  new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) {
      document.querySelectorAll('.skill-fill').forEach(b => { b.style.width = b.dataset.nivel + '%'; });
    }
  }, { threshold: 0.15 }).observe(secSkills);
}

document.querySelectorAll('.js-reveal').forEach((el, i) => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(12px)';
  el.style.transition = `opacity .5s ease ${i * 0.08}s, transform .5s ease ${i * 0.08}s`;
  requestAnimationFrame(() => { el.style.opacity = '1'; el.style.transform = 'none'; });
});
