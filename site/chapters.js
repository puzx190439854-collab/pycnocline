const film = document.querySelector('video');
const chapters = Array.from(document.querySelectorAll('button[data-sec]'));
const clock = document.querySelector('#clock');
const scene = document.querySelector('#scene');
const progress = document.querySelector('.rail i');
const pad = n => String(n).padStart(2, '0');
const stamp = t => pad(Math.floor(t / 60)) + ':' + pad(Math.floor(t % 60));
let current = -1;

function sync() {
  const t = film.currentTime;
  const duration = film.duration || 60;
  clock.textContent = stamp(t) + ' / ' + stamp(duration);
  progress.style.transform = 'scaleX(' + Math.min(1, t / duration) + ')';
  const index = chapters.filter(button => Number(button.dataset.sec) <= t).length - 1;
  if (current === index) return;
  current = index;
  chapters.forEach(button => button.removeAttribute('aria-current'));
  const active = chapters[index];
  active.setAttribute('aria-current', 'true');
  scene.textContent = pad(index + 1) + '　' + active.lastChild.textContent.trim();
}

chapters.forEach(button => button.addEventListener('click', () => {
  const jump = () => {
    film.currentTime = Number(button.dataset.sec);
    sync();
  };
  if (film.readyState >= 1) jump();
  else film.addEventListener('loadedmetadata', jump, {once:true});
  film.play().catch(() => film.focus());
}));
['loadedmetadata','timeupdate','seeked','ended'].forEach(event => film.addEventListener(event, sync));
document.querySelector('nav').hidden = false;
sync();
