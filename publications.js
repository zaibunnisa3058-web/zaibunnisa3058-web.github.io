(() => {
  const list = document.querySelector('#journal-list');
  const rows = [...list.children];
  const query = document.querySelector('#find-paper');
  const year = document.querySelector('#pub-year');
  const more = document.querySelector('#more-pubs');
  const clear = document.querySelector('#clear-pub');
  const count = document.querySelector('#pub-count');
  const normal = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f’']/g,'').replace(/[^a-z0-9]+/g,' ').trim();
  const corpus = rows.map(row => normal(row.innerText));
  const prefix = 4;
  let expanded = false;
  function render(){
    const terms = normal(query.value).split(/ +/);
    const matches = rows.filter((row,i) => (!year.value || year.value === row.dataset.year)
      && terms.every(word => corpus[i].includes(word)));
    const show = expanded ? matches : matches.slice(0,prefix);
    rows.forEach(row => row.hidden = !show.includes(row));
    count.textContent = !matches.length ? 'No articles match. Try another term or clear the filters.'
      : 'Showing ' + show.length + ' of ' + matches.length + (matches.length===1?' article':' articles');
    clear.disabled = !year.value && !query.value;
    more.hidden = matches.length <= prefix;
    more.setAttribute('aria-expanded',String(expanded));
    more.textContent = expanded ? 'Show fewer articles' : 'Show all ' + matches.length + ' articles';
  }
  function update(){expanded = false; render();}
  query.addEventListener('input',update);
  year.addEventListener('change',update);
  clear.addEventListener('click',()=>{query.value='';year.value='';update();query.focus();});
  more.addEventListener('click',()=>{
    expanded = !expanded;
    render();
    if (expanded) {
      const next = rows.filter(r=>!r.hidden)[prefix];
      next.querySelector('a').focus({preventScroll:true});
      next.scrollIntoView({block:'nearest'});
    } else document.querySelector('#publications').scrollIntoView();
  });
  document.querySelector('.pub-tools').hidden = false;
  render();
})();
