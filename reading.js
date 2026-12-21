/* Read the calculation beside the exact frame that illustrates it. */
(() => {
  'use strict';
  function installGuide(film) {
    const video = film.querySelector('video');
    const nav = film.querySelector('.frame-nav');
    const note = film.querySelector('#frame-summary');
    const resume = film.querySelector('.play-on');
    const caption = note.textContent;
    const buttons = [...nav.querySelectorAll('.stop')];
    const details = [...film.querySelectorAll('dd')];
    const launch = film.querySelector('.launch');
    const plot = document.querySelector('.trace');
    let selected = null;
    let loading = false;
    const reveal = () => {
      if (launch) launch.hidden = true;
    };
    const clear = () => {
      selected = null;
      if (plot) plot.removeAttribute('data-point');
      note.textContent = caption;
      resume.hidden = true;
      film.classList.remove('at-frame');
      for (const b of buttons) b.setAttribute('aria-pressed','false');
    };
    const show = () => {
      if (!selected || video.seeking || video.readyState < 2) return;
      const which = Number(selected.dataset.frame);
      const fps = Number(selected.dataset.fps);
      if (Math.floor(video.currentTime * fps) !== which) return;
      reveal();
      // With native controls hidden, the plot legend remains readable in a still.
      video.controls = false;
      film.classList.add('at-frame');
      if (plot) plot.dataset.point = String(which);
      note.textContent = details[buttons.indexOf(selected)].textContent;
      resume.hidden = false;
    };
    function seek() {
      if (!selected || video.readyState < 1) return;
      reveal();
      video.controls = false;
      video.currentTime = Number(selected.dataset.time);
      if (!video.seeking) show();
    }
    function restore() {
      reveal();
      clear();
      video.controls = true;
    }
    function play() {
      if (!selected) return;
      restore();
      video.play().catch(() => { video.controls = true; });
      video.focus({preventScroll:true});
    }
    function failure() {
      loading = false;
      restore();
      note.textContent = 'The video could not load. The frame notes are below. You can also open the MP4 directly.';
      nav.hidden = true;
      film.classList.remove('guided');
    }
    video.addEventListener('play',restore);
    video.addEventListener('ended',clear);
    video.addEventListener('error',failure);
    video.addEventListener('loadedmetadata',() => {
      loading = false;
      if (selected) seek();
    });
    video.addEventListener('seeked',show);
    video.addEventListener('loadeddata',show);
    video.addEventListener('click',() => { if (film.classList.contains('at-frame')) play(); });
    resume.addEventListener('click',play);
    for (const b of buttons) {
      b.addEventListener('click',() => {
        video.pause();
        clear();
        selected = b;
        reveal();
        video.controls = false;
        note.textContent = 'Loading the selected frame…';
        b.setAttribute('aria-pressed','true');
        if (video.readyState >= 1) seek();
        else if (!loading) {
          loading = true;
          video.preload = 'auto';
          video.load();
        }
        const box = video.getBoundingClientRect();
        if (box.top < 84 && box.height < innerHeight - 140) {
          video.scrollIntoView({block:'start',behavior:'instant'});
        }
      });
    }
    if (video.error) return failure();
    nav.hidden = false;
    film.classList.add('guided');
  }
  const index = document.querySelector('.study aside > div');
  if (index) {
    const toggle = document.createElement('button');
    toggle.className = 'section-toggle';
    toggle.type = 'button';
    toggle.textContent = 'Sections';
    toggle.setAttribute('aria-expanded','false');
    const anchorGroup = document.createElement('div');
    anchorGroup.id = 'chapter-links';
    toggle.setAttribute('aria-controls',anchorGroup.id);
    const links = [...index.querySelectorAll('a')];
    links[0].before(toggle,anchorGroup);
    anchorGroup.append(...links);
    toggle.addEventListener('click',() => {
      toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded') !== 'true'));
    });
    anchorGroup.addEventListener('click',e => {
      if (e.target.closest('a')) toggle.setAttribute('aria-expanded','false');
    });
    index.addEventListener('keydown',e => {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        toggle.setAttribute('aria-expanded','false');
        toggle.focus();
      }
    });
  }
  const film = document.querySelector('#video');
  if (film?.querySelector('.frame-nav')) installGuide(film);

  // These illustrations use identities, independent of any client data.
  function installLesson(panel) {
    const level = panel.querySelector('input');
    const current = panel.querySelector('output');
    const rows = [...panel.querySelectorAll('.reading-row')];
    function update() {
      const x = Number(level.value);
      let numbers, limit, unit, precision, label;
      switch (panel.dataset.lesson) {
        case 'reactor': {
          const f = x/100;
          numbers = [0.5/f, 0.5/(1-f)];
          limit = 5;
          unit = ' τ';
          precision = 3;
          label = x + '%';
          break;
        }
        case 'decomposition':
          numbers = [100-x, 100*Math.sqrt(1-x/100)];
          limit = 100;
          unit = '%';
          precision = 2;
          label = x.toFixed(2) + '%';
          break;
        case 'nanofluid':
          numbers = [Math.pow(4,x), 1];
          limit = 4;
          unit = '';
          precision = 2;
          label = x.toFixed(2);
          break;
        default: return;
      }
      current.value = label;
      const readings = [];
      rows.forEach((row,i) => {
        const value = numbers[i].toFixed(precision) + unit;
        row.querySelector('strong').textContent = value;
        row.querySelector('i').style.width = (100*numbers[i]/limit) + '%';
        readings.push(row.firstElementChild.firstChild.textContent + ' ' + value);
      });
      level.setAttribute('aria-valuetext',[label,...readings].join(', '));
    }
    level.addEventListener('input',update);
    level.disabled = false;
    update();
  }
  for (const panel of document.querySelectorAll('.explorer')) installLesson(panel);
})();
