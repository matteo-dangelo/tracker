// Dati di esempio per le schermate delle proposte di stile: inventati, messi nella memoria locale prima che l'app parta.
(() => {
  const THEME = '%THEME%', MODE = '%MODE%';
  const pad = n => String(n).padStart(2, '0');
  const key = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); return key(d); };
  const now = Date.now(), LS = 'diario:v1:';
  const ws = (() => { const d = new Date(); d.setDate(d.getDate() - (d.getDay() + 6) % 7); return key(d); })();
  const put = (id, v) => localStorage.setItem(LS + id, JSON.stringify(Object.assign({ u: now }, v)));
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  put('settings', { name: 'Giulia', done: true, mod: { w: true, p: true, m: true, a: false, h: true, s: true }, theme: THEME, mode: MODE, kcal: 2400, prot: 150, goal: 4, step: 2.5, rest: 120, order: ['w', 'g', 'c'], recap: ws });
  localStorage.setItem('tracker:dev', JSON.stringify({ noInstall: true }));
  const S = [
    ['s1', 'Push A', [['e1', 'Chest press', 2, 6, 10, 180, 60, 'Petto · RIR: 1 alla prima, 0 alla seconda\nProssima volta: 62,5 kg, scapole addotte'], ['e2', 'Lento manubri', 3, 8, 12, 120, 20, 'Gomiti sotto i polsi'], ['e3', 'Alzate laterali', 3, 10, 15, 90, 8, ''], ['e4', 'Pushdown al cavo', 3, 10, 15, 120, 25, ''], ['e5', 'Leg extension', 3, 8, 12, 180, 55, '']]],
    ['s2', 'Pull A', [['e6', 'Lat machine', 2, 6, 10, 180, 60, ''], ['e7', 'Rematore T-bar', 2, 6, 8, 180, 40, ''], ['e8', 'Pulley', 2, 8, 10, 180, 55, ''], ['e9', 'Curl al cavo', 3, 10, 15, 120, 25, '']]],
    ['s3', 'Legs', [['e10', 'Leg curl', 3, 6, 10, 180, 45, ''], ['e11', 'Hip thrust', 3, 6, 10, 120, 90, ''], ['e12', 'Leg press', 2, 8, 10, 240, 160, ''], ['e13', 'Crunch al cavo', 3, 8, 12, 120, 40, '']]],
    ['s4', 'Push B', [['e14', 'Spinte manubri 30°', 2, 6, 9, 180, 28, ''], ['e15', 'Fly machine', 2, 8, 12, 180, 45, ''], ['e16', 'Tricipiti sopra la testa', 3, 8, 12, 120, 18, '']]]
  ];
  put('plan', { sessions: S.map(s => ({ id: s[0], name: s[1], ex: s[2].map(e => Object.assign({ id: e[0], name: e[1], n: e[2], rmin: e[3], rmax: e[4], rest: e[5], note: e[7] })) })) });
  const meals = [['m1', 'Colazione', 520, 32], ['m2', 'Pranzo', 780, 48], ['m3', 'Merenda', 260, 22], ['m4', 'Cena', 720, 46]];
  put('diet', { meals: meals.map(m => ({ id: m[0], name: m[1], k: m[2], p: m[3], c: null, f: null })) });
  put('habits', { list: [{ id: 'h1', name: 'Stretching' }, { id: 'h2', name: 'Due litri d\'acqua' }, { id: 'h3', name: 'Creatina' }] });
  put('live', { w: null });
  const M = {}; const mo = k => M[k.slice(0, 7)] || (M[k.slice(0, 7)] = { weights: {}, eaten: {}, workouts: [], acts: [], hab: {}, day: {} });
  const days = []; for (let w = 0; w < 11; w++) for (const o of (w ? [0, 2, 3, 5] : [1, 3, 5])) days.push(w * 7 + o + (w ? 1 : 0));
  days.sort((a, b) => b - a).forEach((n, i) => { const d = ago(n), s = S[i % S.length], wk = Math.floor((77 - n) / 7);
    mo(d).workouts.push({ id: 'w' + i, d, t: now - n * 864e5, sid: s[0], name: s[1], ex: s[2].map(e => { const kg = e[6] + Math.floor(wk / 3) * 2.5; return { id: e[0], name: e[1], sets: Array.from({ length: e[2] }, (_, j) => [kg, Math.max(e[3], e[4] - 2 - j + (wk % 3))]) }; }) }); });
  for (let n = 44; n >= 0; n--) { const d = ago(n); if (n % 6 === 4) continue; mo(d).weights[d.slice(8)] = Math.round((72.6 + n * 0.035 + (rnd() - .5) * .7) * 10) / 10; }
  for (let n = 30; n >= 1; n--) { const d = ago(n), m = mo(d); m.eaten[d.slice(8)] = meals.filter((_, j) => rnd() > (j === 2 ? .45 : .12)).map(x => ({ id: x[0], n: x[1], k: x[2], p: x[3], c: 0, f: 0 })); m.hab[d.slice(8)] = ['h1', 'h2', 'h3'].filter(() => rnd() > .3); m.day[d.slice(8)] = { en: 3 + Math.round(rnd() * 2), sl: 6.5 + Math.round(rnd() * 3) / 2 }; }
  const t = ago(0), tm = mo(t); tm.eaten[t.slice(8)] = meals.slice(0, 2).map(x => ({ id: x[0], n: x[1], k: x[2], p: x[3], c: 0, f: 0 })); tm.hab[t.slice(8)] = ['h1', 'h3']; tm.day[t.slice(8)] = { sl: 7.5 };
  for (const k of Object.keys(M)) put('m-' + k, M[k]);
})();
