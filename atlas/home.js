'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const pressed = (items, selected) => items.forEach(item => item.setAttribute('aria-pressed', item === selected));

// A fixed, decorative field in the margin of the rendered stills.
function drawStars() {
  const canvas = $('#stars');
  const { clientWidth: w, clientHeight: h } = canvas;
  const scale = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(w * scale);
  canvas.height = Math.round(h * scale);
  const pen = canvas.getContext('2d');
  if (!pen) return;
  pen.scale(scale, scale);
  let seed = 23671;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < w*h/370; ++i) {
    const x = random()*w, y = random()*h, brightness = random()**5;
    pen.fillStyle = 'rgba(199,219,255,' + (.08 + .48*brightness) + ')';
    pen.beginPath();
    pen.arc(x, y, .28 + .53*brightness, 0, 2*Math.PI);
    pen.fill();
  }
}

const slides = all('.featured'), ticks = all('.ticks button');
let current = 0;
function showSlide(index) {
  current = (index + slides.length) % slides.length;
  slides.forEach((slide, i) => {
    slide.classList.toggle('active', i === current);
    slide.inert = i !== current;
    slide.setAttribute('aria-hidden', i !== current);
  });
  pressed(ticks, ticks[current]);
  $('#current').textContent = String(current + 1).padStart(2, '0');
  $('#announcement').textContent = $('h2', slides[current]).textContent;
}
ticks.forEach((button, index) => button.onclick = () => showSlide(index));
$('#prev').onclick = () => showSlide(current - 1);
$('#next').onclick = () => showSlide(current + 1);
const showcase = $('.showcase');
showcase.addEventListener('keydown', e => {
  if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
  const action = e.target.closest('.start') ? '.start' : '.guide';
  const moveFocus = e.target.closest('.intro');
  showSlide(current + (e.key === 'ArrowLeft' ? -1 : 1));
  if (moveFocus) $(action, slides[current]).focus();
  if (ticks.includes(e.target)) ticks[current].focus();
});
let touch;
showcase.addEventListener('touchstart', e => {
  touch = e.touches.length === 1 && !e.target.closest('button,a') ? e.touches[0] : null;
}, {passive:true});
showcase.addEventListener('touchend', e => {
  if (!touch) return;
  const dx = e.changedTouches[0].clientX - touch.clientX;
  const dy = e.changedTouches[0].clientY - touch.clientY;
  touch = null;
  if (Math.abs(dx) > Math.max(50, Math.abs(dy)*1.6)) showSlide(current + (dx > 0 ? -1 : 1));
});

// Each article keeps working links and an expandable guide without JavaScript.
const dialog = $('dialog');
const articles = all('.collection article');
if (typeof dialog.showModal === 'function') {
  for (const card of articles) {
    const button = $('.featured .guide').cloneNode(true);
    button.classList.remove('secondary');
    button.dataset.work = card.id.slice(5);
    button.setAttribute('aria-label', $('h3', card).textContent + '的观察指南');
    button.title = '观察指南与分段入口';
    button.lastChild.remove();
    $('details', card).hidden = true;
    card.append(button);
  }
  for (const button of all('.guide')) button.onclick = () => {
    const card = $('#work-' + button.dataset.work);
    $('#guide-title').textContent = $('h3', card).textContent;
    $('.body', dialog).replaceChildren($('.notes', card).cloneNode(true));
    $('.start', dialog).href = $('.entry', card).href;
    dialog.showModal();
    dialog.scrollTop = 0;
  };
  $('.close', dialog).onclick = () => dialog.close();
  dialog.onclick = e => {
    const box = dialog.getBoundingClientRect();
    if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) dialog.close();
  };
} else {
  all('.guide').forEach(b => b.hidden = true);
}

const search = $('#query'), groups = all('.filters button'), views = all('.switch button');
const normalize = text => text.normalize('NFKC').toLowerCase().replace(/[\s·、，。-]/g,'');
const index = articles.map(card => normalize([card.textContent, card.dataset.topic,
  card.dataset.tags, $('.entry', card).getAttribute('href').split('/')[0]].join(' ')));
let group = '', list = false;
function applyFilters(save = true) {
  const query = normalize(search.value);
  const number = query.match(/^(?:第|#)?(\d{1,2})作?$/);
  const selected = groups.find(b => b.dataset.group === group);
  pressed(groups, selected);
  pressed(views, views[Number(list)]);
  $('.collection').classList.toggle('list', list);
  let count = 0;
  articles.forEach((card, i) => {
    const matches = number ? card.id === 'work-' + Number(number[1]) : index[i].includes(query);
    card.hidden = (group && card.dataset.topic !== group) || !matches;
    if (!card.hidden) count++;
  });
  $('#result').hidden = !group && !query;
  $('#result span').textContent = (group || '全部主题') + ' · ' + count + ' 个演示';
  $('#empty').hidden = count > 0;
  if (save) {
    // State survives returning from a demo, including when opened from disk.
    const state = {group, list, search:search.value};
    const url = new URL(location.href);
    for (const [key,value] of [['topic',group],['q',search.value],['view',list?'list':(matchMedia('(max-width:560px)').matches?'grid':'')]]) {
      if (value) url.searchParams.set(key,value);
      else url.searchParams.delete(key);
    }
    try { history.replaceState(state,'',url); }
    catch { history.replaceState(state,''); }
  }
}
function restore() {
  const url = new URL(location.href);
  const state = history.state || {};
  search.value = (state.search ?? url.searchParams.get('q') ?? '').slice(0,60);
  const view = url.searchParams.get('view');
  list = state.list ?? (view ? view === 'list' : matchMedia('(max-width:560px)').matches);
  const key = state.group ?? url.searchParams.get('topic');
  group = groups.some(b => b.dataset.group === key) ? key : '';
  applyFilters(false);
}
function revealFilter() {
  const row = $('.filters'), button = $('.filters [aria-pressed=true]');
  if (row.scrollWidth > row.clientWidth) {
    row.scrollLeft += button.getBoundingClientRect().left + button.offsetWidth/2 - window.innerWidth/2;
  }
}
groups.forEach(button => button.onclick = () => {
  group = button.dataset.group;
  applyFilters();
  revealFilter();
});
views.forEach((button, i) => button.onclick = () => { list = Boolean(i); applyFilters(); });
search.oninput = () => applyFilters();
search.onkeydown = e => {
  if (e.key === 'Escape') {
    search.value = '';
    applyFilters();
  }
};
all('.clear').forEach(b => b.onclick = () => {
  search.value = group = '';
  applyFilters();
  revealFilter();
  search.focus({preventScroll:true});
});
function route() {
  const hash = location.hash;
  const target = hash === '#paths' || hash === '#terms' ? hash : '#home';
  for (const page of all('main > *')) page.hidden = '#' + page.id !== target;
  for (const a of all('nav a')) {
    if (a.hash === (target === '#home' ? '#catalog' : target)) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  if (target === '#home') {
    drawStars();
    revealFilter();
  }
}
window.addEventListener('hashchange', () => {
  route();
  if (location.hash === '#catalog') $('#catalog').scrollIntoView();
  else window.scrollTo(0,0);
});
window.addEventListener('popstate', restore);
window.addEventListener('resize', () => { if (!$('#home').hidden) drawStars(); });
document.addEventListener('keydown', e => {
  if (e.key === '/' && !e.ctrlKey && !e.altKey && !e.metaKey && !dialog.open &&
      !$('#home').hidden && e.target !== search) {
    e.preventDefault();
    search.focus();
    $('#catalog').scrollIntoView();
  }
});
document.body.classList.add('js');
restore();
route();
