const find = selector => document.querySelector(selector);
const form = find('form');
const button = find('button');
const alertBox = find('[role=alert]');
const audio = [
  ['Danceability'], ['Energy'], ['Acousticness'],
  ['Instrumentalness'], ['Speechiness'], ['Liveness'],
  ['Valence'], ['Tempo (BPM)', 0, 500], ['Loudness (dB)', -100, 20]
];
for (const [label, min = 0, max = 1] of audio) {
  const value = '0.50';
  const name = label.split(' ')[0].toLowerCase();
  const field = document.createElement('div');
  const caption = document.createElement('label');
  caption.htmlFor = name;
  caption.textContent = label;

  // Only the number field is submitted, preserving typed precision.
  const input = document.createElement('input');
  Object.assign(input, {name, type:'number', min, max, step:'any', required:true, value});
  input.setAttribute('aria-label', label + ' value');
  const slider = document.createElement('input');
  Object.assign(slider, {id:name, type:'range', min, max, step:max === 1 ? 0.01 : 0.5, value});

  function paint() {
    const percent = 100 * (slider.valueAsNumber - min) / (max - min);
    slider.style.setProperty('--fill', percent + '%');
  }
  slider.oninput = () => {
    input.value = max === 1 ? slider.valueAsNumber.toFixed(2) : slider.value;
    paint();
  };
  input.oninput = () => {
    if (input.validity.valid) {
      slider.value = input.value;
      paint();
    }
  };
  paint();
  field.append(caption, input, slider);
  find('.audio').append(field);
}

let revision = 0;
form.oninput = () => {
  revision++;
  find('output').value = '–';
  find('h3').textContent = find('#category').textContent = find('#length').textContent = alertBox.textContent = '';
};

async function predict() {
  const current = revision;
  const data = Object.fromEntries(new FormData(form));
  data.track_genre = data.track_genre.trim().toLowerCase();
  const [minutes, seconds] = data.duration.split(':').map(Number);
  data.duration_ms = (minutes * 60 + seconds) * 1000;
  data.explicit = Number(data.explicit || 0);
  if (!data.duration_ms) {
    alertBox.textContent = 'Duration must be longer than zero.';
    return;
  }
  button.disabled = true;
  alertBox.textContent = '';
  try {
    const response = await fetch('/estimate', {method:'POST',
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
    const result = await response.json();
    if (current !== revision) return;
    if (!response.ok) {
      alertBox.textContent = result.error;
      return;
    }
    find('output').value = result.score;
    find('h3').textContent = data.track_name;
    find('#category').textContent = genre.value;
    find('#length').textContent = data.duration;
    if (matchMedia('(max-width: 800px)').matches) find('section').scrollIntoView();
  } catch {
    alertBox.textContent = 'Could not reach the model. Please try again.';
  } finally {
    button.disabled = false;
  }
}
form.onsubmit = event => {
  event.preventDefault();
  predict();
};
fetch('/genres').then(r => r.json()).then(genres => {
  setupGenres(genres);
  button.disabled = false;
}).catch(() => alertBox.textContent = 'Could not load genres. Refresh to retry.');

const genre = find('#genre');
const list = find('#genres');
function setupGenres(genres) {
  const names = genres.map(g => g[0].toUpperCase() + g.slice(1));
  let index = -1;

  function close() {
    list.hidden = true;
    genre.setAttribute('aria-expanded', 'false');
    genre.removeAttribute('aria-activedescendant');
  }
  function highlight(next) {
    index = next;
    for (const row of list.children) row.setAttribute('aria-selected', row === list.children[index]);
    const active = list.children[index];
    if (active) {
      genre.setAttribute('aria-activedescendant', active.id);
      list.scrollTop = active.offsetTop - list.clientHeight / 2;
    } else genre.removeAttribute('aria-activedescendant');
  }
  function choose(row) {
    if (row) {
      genre.value = row.textContent;
      genre.setCustomValidity('');
      genre.dispatchEvent(new Event('input', {bubbles:true}));
    }
    close();
  }
  function show(query = '') {
    list.replaceChildren();
    const matches = names.filter(n => n.toLowerCase().includes(query));
    if (query) {
      const rank = name => name === query ? 0 : name.startsWith(query) ? 1 : 2;
      matches.sort((a,b) => rank(a.toLowerCase()) - rank(b.toLowerCase()));
    }
    matches.forEach((name, i) => {
      const option = document.createElement('div');
      option.id = 'genre-' + i;
      option.setAttribute('role', 'option');
      option.textContent = name;
      option.setAttribute('aria-label', name);
      option.onclick = () => choose(option);
      list.append(option);
    });
    if (!matches.length) list.textContent = 'No matching genres';
    genre.setAttribute('aria-expanded','true');
    list.hidden = false;
    highlight(query ? 0 : Math.max(0, matches.indexOf(genre.value)));
  }
  list.onmousedown = e => e.preventDefault();
  genre.onclick = () => {
    genre.select();
    if (list.hidden) show();
    else close();
  };
  genre.onblur = close;
  genre.oninput = () => {
    const query = genre.value.trim().toLowerCase();
    genre.setCustomValidity(genres.includes(query) ? '' : 'Choose a genre from the list.');
    show(query);
  };
  genre.onkeydown = e => {
    if (e.key === 'Escape') close();
    if (e.key === 'Enter' && !list.hidden) {
      e.preventDefault();
      choose(list.children[index]);
    }
    if (['ArrowUp','ArrowDown'].includes(e.key)) {
      e.preventDefault();
      if (list.hidden) show();
      else highlight(Math.max(0, Math.min(list.children.length-1,index+(e.key==='ArrowUp'?-1:1))));
    }
  };
}
