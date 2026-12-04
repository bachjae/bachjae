// Page chrome: runs without three.js, so text and the ink scene never wait on the 3D.
import { inkScene } from './ink.js';
const root = document.documentElement;
/* ───────── page chrome ───────── */
const nav = document.querySelector('.nav');
const onScroll = () => nav.classList.toggle('scrolled', scrollY > 40);
addEventListener('scroll', onScroll, { passive: true }); onScroll();

const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
document.querySelectorAll('.reveal').forEach((el) => io.observe(el));
requestAnimationFrame(() => setTimeout(() => root.classList.add('ready'), 120));

const inkHost = document.querySelector('.ink-scene');
inkHost.innerHTML = inkScene(7);

