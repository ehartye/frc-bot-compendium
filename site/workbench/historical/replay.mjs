import {fitGaps, nextCheck, familyCheck} from '../fit-check.mjs';
const $ = id => document.getElementById(id);
const labels = {lexical: 'Keyword', hybrid: 'Hybrid', physics: 'Hybrid + numeric fit',
  pieceBaseline: 'Hybrid + piece fit', pieceV32: 'Compatibility + variety (prior)', piece: 'Compatibility + variety'};
const pretty = key => key.replaceAll(/[-_]/g, ' ');
const pct = x => Math.round(100*x) + '%';
const gapCount = (conflicts,unknowns) =>
  conflicts + (conflicts === 1 ? ' conflict' : ' conflicts') + ' · ' + unknowns + ' unknown';
const links = urls => urls.map((url, i) => {
  const a = document.createElement('a');
  a.href = url;
  a.textContent = ' Source ' + (i + 1);
  a.target = '_blank';
  a.rel = 'noopener';
  return a;
});
function add(root, tag, ...children) {
  const el = document.createElement(tag);
  el.append(...children);
  root.append(el);
  return el;
}

function start({cases, mechanismTypes, summary, cohorts, motorCheck}) {
  for (const trial of motorCheck.trials.filter(t => t.split === 'test')) {
    const row = add($('motor'), 'tr');
    for (const value of [trial.start_us / 1e6, trial.modeled, trial.corrected, trial.observed])
      add(row, 'td', value.toFixed(2));
  }
  const test = motorCheck.summary.test;
  $('motor-note').append('Mean absolute error changed from ' + test.mae.toFixed(2) + ' to ' +
    test.corrected_mae.toFixed(2) + ' rad/s. Within ±' + motorCheck.tolerance + ' rad/s, the raw model passed ' +
    test.passes + '/' + test.n + ' and the correction passed ' + test.corrected_passes + '/' + test.n +
    '. ' + motorCheck.limitation, ...links(motorCheck.sources));
  const challenge = $('challenge'), method = $('method'), choice = $('choice');
  const season = $('season'), job = $('job');
  for (const year of [...new Set(cases.map(c => c.season))].sort()) season.add(new Option(year, year));

  function filterChallenges() {
    const previous = challenge.value;
    challenge.replaceChildren();
    cases.forEach((c, i) => {
      if (season.value && String(c.season) !== season.value || job.value && c.job !== job.value) return;
      const title = [c.id, c.season, pretty(c.job), c.piece].filter(x => x !== 'none').join(' · ');
      challenge.add(new Option(title, i));
    });
    $('count').textContent = '(' + challenge.length + ' of ' + cases.length + ')';
    if ([...challenge.options].some(o => o.value === previous)) challenge.value = previous;
    else challenge.onchange();
  }
  season.onchange = () => {
    const previous = job.value;
    const selection = cases.filter(c => !season.value || String(c.season) === season.value);
    const jobs = [...new Set(selection.map(c => c.job))].sort();
    job.replaceChildren(new Option('All jobs', ''));
    for (const value of jobs) job.add(new Option(pretty(value), value));
    if (jobs.includes(previous)) job.value = previous;
    filterChallenges();
  };
  job.onchange = filterChallenges;
  for (const [key, name] of Object.entries(labels)) method.add(new Option(name, key));
  method.value = 'piece';
  const cohort = $('cohort');
  const sets = {all: summary, ...cohorts};
  for (const [key, title] of Object.entries({all: 'All challenges', original: 'Original', added: 'Added'})) {
    if (sets[key]) cohort.add(new Option(title + ' (' + sets[key].piece.count + ')', key));
  }
  cohort.onchange = () => {
    const stats = sets[cohort.value];
    const subset = cases.filter(c => cohort.value === 'all' ||
      (Number(c.id.slice(1)) <= 10) === (cohort.value === 'original'));
    $('summary').replaceChildren();
    for (const [key, name] of Object.entries(labels)) {
      const s = stats[key], tr = add($('summary'), 'tr');
      tr.id = 'stat-' + key;
      tr.classList.toggle('active', key === method.value);
      const partial = subset.filter(c => fitGaps(c.task,c.rankings[key][0].comparisons).unknown.length).length;
      for (const value of [name, s.first+'/'+s.count, s.topFive+'/'+s.count, s.diversity.toFixed(1),
        s.conflicts+'/'+s.count, partial+'/'+s.count, pct(s.confidence), s.brier.toFixed(3),
        s.high ? s.confidentMisses+'/'+s.high : '—', s.high ? s.confidentConflicts+'/'+s.high : '—']) add(tr, 'td', value);
    }
    const raw = subset.reduce((sum,{scores:{piece}}) =>
      sum + (piece.agreement - Number(piece.rank === 1))**2, 0) / subset.length;
    $('calibration').textContent = 'For the same Compatibility + variety picks, the Brier score was ' +
      raw.toFixed(3) + ' using raw family agreement and ' + stats.piece.brier.toFixed(3) +
      ' using earlier results. Lower scores mean smaller squared errors. The small groups make these estimates uncertain. They say nothing about whether a mechanism will work.';
  };
  cohort.onchange();
  choice.add(new Option('Choose a family…', ''));
  for (const type of mechanismTypes) choice.add(new Option(pretty(type), type));
  choice.onchange = () => { $('reveal').disabled = !choice.value; };

  function render() {
    const c = cases[challenge.value], mode = method.value;
    $('stamp').textContent = c.season + ' / ' + c.job;
    $('question').textContent = c.constraint;
    $('manual').href = c.manual;
    $('targets').replaceChildren();
    for (const [key, value] of Object.entries(c.task)) {
      add($('targets'), 'dt', pretty(key));
      add($('targets'), 'dd', String(value) + (key in c.tolerances ? ' ± ' + c.tolerances[key] : ''));
    }
    $('scope').textContent = c.eligible + ' tagged mechanisms before ' + c.before + '. Open a row to inspect its evidence.';
    $('rows').replaceChildren();
    c.rankings[mode].forEach((lead, index) => {
      const row = add($('rows'), 'details');
      const heading = add(row, 'summary', (index+1) + '. ' + lead.name + ' · ' + lead.id.split('/')[0]);
      add(heading, 'span', lead.types.map(pretty).join(' / '));
      const gaps = fitGaps(c.task,lead.comparisons);
      if (gaps.outside.length || gaps.unknown.length)
        add(heading,'span',gapCount(gaps.outside.length,gaps.unknown.length)).className = 'gaps';
      if (mode === 'piece' || mode === 'pieceV32') {
        const r = lead.recommendation;
        add(row, 'p', 'Rank score ' + r.score.toFixed(2) +
          (r.novelty ? ' · +0.5 for a new family' : r.families.length ? '' : ' · −0.5 for no job family'));
      }
      for (const key of Object.keys(c.task)) {
        const v = lead.comparisons[key];
        add(row, 'p', pretty(key) + ' · ' + (v ? [v.actual].flat().join(' or ') +
          ((v.within ?? v.score) ? ' · matches' : ' · conflicts') : 'unknown'), ...links(v?.sources || []));
      }
      add(row, 'p', 'Mechanism evidence', ...links(lead.sources));
    });
    const score = c.scores[mode];
    const prior = score.calibration;
    const basis = prior ? pct(score.agreement) + ' share a job family with the first design. ' +
      (prior.samples ? 'Experimental family match estimate ' + pct(score.confidence) + ' (' + prior.hits +
        '/' + prior.samples + ' hits in earlier seasons with similar agreement). Verify physical fit separately. ' :
        'No prior cases in this agreement band. No estimate available. ') :
      pct(score.confidence) + ' share a tag with the first design. ';
    const gaps = fitGaps(c.task,c.rankings[mode][0].comparisons);
    const warning = $('warning'), check = familyCheck(c.job,c.familyCoverage,c.guidanceOnly);
    $('check-link').textContent = 'Review first lead · ' + gapCount(gaps.outside.length,gaps.unknown.length) + ' ↓';
    warning.replaceChildren();
    add(warning,'strong',gaps.outside.length + gaps.unknown.length === Object.keys(c.task).length
      ? 'First lead · no matching field' : 'Check the first lead');
    add(warning,'p',nextCheck(gaps,pretty));
    if (c.comparable === 0) add(warning,'strong','Research only. No earlier lead matches even one field without a conflict.');
    add(warning,'p',check.advice);
    for (const [type,example] of Object.entries(c.rigging)) {
      add(warning,'p',pretty(type) + ' · ' + example.id.split('/')[0] + ' · ' + example.name +
        ' · ' + gapCount(example.outside.length,example.missing.length), ...links(example.sources));
    }
    const coverage = add(warning,'details');
    add(coverage,'summary','Earlier family counts and confidence');
    add(coverage,'p',check.counts);
    for (const [type,example] of Object.entries(c.familyExamples)) {
      if (type in c.rigging) continue;
      add(coverage,'p',pretty(type) + ' · ' + example.id.split('/')[0] + ' · ' + example.name +
        ' · ' + gapCount(example.outside.length,example.missing.length), ...links(example.sources));
    }
    add(coverage,'p',basis + 'Several tags can describe one mechanism. Tag agreement cannot verify physical fit.');
    if (c.references.length) {
      const reports = add(warning,'details');
      add(reports,'summary','Team reports outside the fit score (' + c.references.length + ')');
      add(reports,'p','Check the axis, endpoints and load. These figures cannot fill a missing observation.');
      for (const r of c.references)
        add(reports,'p',pretty(r.id) + ' · ' + r.text, ...links(r.sources));
    }
    for (const key of Object.keys(labels)) $('stat-'+key).classList.toggle('active', key === mode);
    if (choice.disabled) reveal();
  }

  function reveal() {
    const c = cases[challenge.value], result = c.outcome, rank = c.scores[method.value].rank;
    const answer = $('answer');
    choice.disabled = true;
    $('reveal').hidden = true;
    answer.replaceChildren();
    add(answer, 'h3', result.types.includes(choice.value) ? 'Family match' : 'Different approach');
    add(answer, 'p', result.id + ' used ' + result.types.map(pretty).join(', ') + '. ' +
      (rank ? 'Search found it at rank ' + rank + '.' : 'No match in the first five.'));
    add(answer, 'p', result.evidence, ...links(result.sources));
    add(answer, 'p', 'Team record ' + result.record, ...links([result.recordSource]));
    if (c.observedSeconds != null) {
      add(answer, 'p', 'Median shot gap in video playback · prior prediction ' +
        c.prediction.seconds.toFixed(3) + ' s, observed ' + c.observedSeconds.toFixed(3) +
        ' s, absolute error ' + c.absoluteError.toFixed(3) + ' s. Video edits and feed timing can change this interval.');
      for (const obs of c.observations) add(answer, 'p', obs.fact.text, ...links(obs.fact.sources));
    } else add(answer, 'p', 'Performance unknown. No comparable observation scored.');
    add(answer, 'p', 'What trial would separate your choice from the alternatives?');
  }
  challenge.onchange = () => {
    choice.value = '';
    choice.disabled = false;
    $('reveal').hidden = false;
    $('reveal').disabled = true;
    $('answer').replaceChildren();
    render();
  };
  method.onchange = render;
  $('reveal').onclick = reveal;
  season.onchange();
  $('load').hidden = true;
  $('game').hidden = false;
}

try {
  const response = await fetch('./report.json');
  if (!response.ok) throw Error(response.status);
  start(await response.json());
} catch {
  $('load').textContent = 'Cannot load the benchmark. Check the site build and reload over HTTP.';
}
