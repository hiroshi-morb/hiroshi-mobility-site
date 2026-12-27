// スマホのメニュー開閉
const menuBtn = document.querySelector('.menu-btn');
const menu = document.querySelector('.menu');
menuBtn.addEventListener('click', () => {
  const open = menu.classList.toggle('open');
  menuBtn.setAttribute('aria-expanded', open);
  menuBtn.textContent = open ? '閉じる' : 'メニュー';
});

// 期限つきの記載（クーポンなど）は、data-until の日時を過ぎたら消す
document.querySelectorAll('[data-until]').forEach(el => {
  if (Date.now() >= Date.parse(el.dataset.until)) el.remove();
});

// ビーチの日程：終わった回を消し、残りの先頭を「次回」として一番上に出す
const dates = document.querySelector('.dates');
if (dates) {
  dates.querySelectorAll('li').forEach(li => {
    if (Date.now() >= Date.parse(li.dataset.end)) li.remove();
  });
  const next = dates.querySelector('li');
  const label = next ? `次回 ${next.dataset.label}` : '次回の日程は Instagram でお知らせします';
  document.querySelectorAll('.next-date').forEach(el => { el.textContent = label; });
  if (!next) dates.innerHTML = '<li>次回の日程は Instagram でお知らせします</li>';
}

// 料金の切り替え（対面・月額／回数券／オンライン）
const tabs = [...document.querySelectorAll('.tabs button')];
const selectTab = tab => tabs.forEach(t => {
  const on = t === tab;
  t.setAttribute('aria-selected', on);
  t.tabIndex = on ? 0 : -1;
  document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
});
tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('keydown', e => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const to = tabs.at((i + step) % tabs.length);
    selectTab(to);
    to.focus();
  });
});
if (tabs.length) {
  document.querySelector('.tabs').hidden = false;
  selectTab(tabs[0]);
}

// 画像の横送り
const slider = document.querySelector('.slider');
if (slider) {
  const move = dir => slider.scrollBy({ left: dir * (slider.firstElementChild.offsetWidth + 20), behavior: 'smooth' });
  document.querySelector('.slide-prev').addEventListener('click', () => move(-1));
  document.querySelector('.slide-next').addEventListener('click', () => move(1));
}

// メソッドのピラミッド：画面に入ったら、下の段から順に出す
const pyramid = document.querySelector('.rise');
if (pyramid) {
  const watcher = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    pyramid.classList.add('in');
    watcher.disconnect();
  }, { threshold: 0.3 });
  watcher.observe(pyramid);
}
