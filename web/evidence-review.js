(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const humanStatus = {
    experimental_comparison_pending_review: 'Experimental comparison · independent review pending',
    pending_human_or_external_independent_scoped_claim_review: 'Scoped claim · independent human/external review pending',
    negative_control_only: 'Negative control only · not a positive claim'
  };
  const fmt = (n) => n.toLocaleString('en-US');
  let records = [], selected = null;
  const SNAPSHOT_SHA256 = "713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05";
  const controls = ["review-search","review-clear","review-experiment","review-status","review-snapshot-download"];
  function downloadBytes(raw, name) {
    const href = URL.createObjectURL(new Blob([raw], {type:"application/json"})), a = document.createElement("a");
    a.href=href;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),1000);
  }
  async function exactSnapshot() {
    const response=await fetch("./evidence-review.json",{redirect:"error",cache:"no-store"});
    if (!response.ok || !response.body || !globalThis.crypto?.subtle) throw Error("snapshot or hash verification unavailable");
    const reader=response.body.getReader(), chunks=[];let total=0;
    try { for (;;) { const {done,value}=await reader.read();if(done)break;total+=value.length;if(total>65536){await reader.cancel();throw Error("snapshot too large");}chunks.push(value); } } finally { reader.releaseLock(); }
    const raw=new Uint8Array(total);let offset=0;for(const c of chunks){raw.set(c,offset);offset+=c.length;}
    const sha=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)),x=>x.toString(16).padStart(2,"0")).join("");
    if(sha!==SNAPSHOT_SHA256)throw Error("snapshot byte pin differs");
    return raw;
  }
  function el(tag, text, cls) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  function link(label, href) {
    try {
      const url = new URL(href, window.location.href);
      const local = url.origin === location.origin && ['http:', 'https:'].includes(url.protocol);
      if (!local && (url.protocol !== 'https:' || url.username || url.password)) return el('span', label);
      const a = el('a', label); a.href = url.href;
      if (!local) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
      return a;
    } catch { return el('span', label); }
  }
  function section(heading) {
    const s = el('section', undefined, 'detail-section review-section'); s.append(el('h3', heading)); return s;
  }
  function list(values) {
    const ul = el('ul'); for (const v of values) ul.append(el('li', v)); return ul;
  }
  function verdict(row) {
    const tag = el('span', `Recorded: ${row.recorded_status}`, 'type-tag review-tag'); tag.dataset.verdict = row.recorded_status; return tag;
  }
  function show(row, focus = false) {
    selected = row.id;
    document.querySelectorAll('#review-results button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.id === row.id)));
    const detail = $('review-detail'); detail.className = 'review-detail'; detail.replaceChildren();
    const head = el('div', undefined, 'detail-head'); head.append(verdict(row), el('h2', row.title), el('p', row.id, 'review-id'));
    head.append(el('span', humanStatus[row.review_status] || row.review_status, 'review-status'), el('p', 'Not authorized for canonical promotion.', 'review-note')); detail.append(head);
    const scope = section('Exact scope'); scope.append(el('p', row.scope), el('p', row.claim_relation));
    if (row.theorem) scope.append(el('p', `Theorem: ${row.theorem}`));
    if (row.topic_navigation_id) {
      const p = el('p', 'Related topic (navigation only, not a canonical binding): ');
      p.append(link(row.topic_navigation_id, './graph.html?entity=' + encodeURIComponent(row.topic_navigation_id))); scope.append(p);
    }
    if (row.counts) {
      const grid = el('div', undefined, 'review-counts');
      for (const [label, value] of [['Expected', row.counts.expected], ['Matched', row.counts.matched], ['Mismatched', row.counts.mismatched]]) {
        const box = el('div'); box.append(el('strong', fmt(value)), el('span', label)); grid.append(box);
      }
      scope.append(grid);
    }
    detail.append(scope);
    const review = section('What remains to be reviewed'); review.append(list(row.obligations)); detail.append(review);
    if (row.review_packet) {
      const packet = section('Prepare a scoped review');
      packet.append(el('p', 'Download the exact pinned review packet. Edit only the decision section, then validate offline with the Library CLI. A submitted decision is unsigned and does not authenticate a reviewer or authorize canonical promotion.'));
      const download = el('button', 'Download pending review packet (JSON)', 'review-download'); download.type = 'button';
      download.addEventListener('click', () => {
        downloadBytes(JSON.stringify(row.review_packet, null, 2) + '\n', row.id + '-review-packet.json');
      });
      packet.append(download); detail.append(packet);
    }
    const points = section('Evidence limits'); points.append(list(row.limitations)); detail.append(points);
    const sources = section('Sources and exact artifact identity');
    const links = el('ul', undefined, 'review-source-list'); for (const source of row.sources) { const li = el('li'); li.append(link(source.label, source.href)); links.append(li); } sources.append(links);
    sources.append(el('p', 'Report SHA-256'), el('code', row.report_sha256, 'review-hash'), el('p', row.digest_note), el('p', 'Record ID'), el('code', row.record_id, 'review-hash')); detail.append(sources);
    if (row.graph_links.length) {
      const graph = section('Recorded graph relationships');
      for (const edge of row.graph_links) {
        const p = el('p', `${edge.subject} → ${edge.predicate} → ${edge.object}`); graph.append(p);
        const ul = el('ul'); for (const source of edge.sources) { const li = el('li'); li.append(link(source, source)); ul.append(li); } graph.append(ul);
      }
      detail.append(graph);
    }
    const back=el("button","Back to selected review result","review-download");back.type="button";
    back.addEventListener("click",()=>{const result=[...$("review-results").querySelectorAll("button")].find(b=>b.dataset.id===row.id);(result||$("review-search")).focus();});detail.append(back);
    if (focus) detail.focus();
  }
  function render() {
    const q = $('review-search').value.trim().toLowerCase(); const experiment = $('review-experiment').value, status = $('review-status').value;
    const matches = records.filter(r => (experiment === 'all' || r.experiment === experiment) && (status === 'all' || r.recorded_status === status) && (!q || JSON.stringify(r).toLowerCase().includes(q)));
    $('review-count').textContent = `${matches.length} of ${records.length} records`;
    const result = $('review-results'); result.replaceChildren();
    for (const row of matches) {
      const btn = el('button', undefined, 'result-item'); btn.type = 'button'; btn.dataset.id = row.id; btn.setAttribute('aria-pressed', 'false');
      const meta = el('div', undefined, 'result-meta'); meta.append(el('span', row.experiment, 'type-tag review-tag'), verdict(row));
      btn.append(meta, el('strong', row.title, 'review-title'), el('span', humanStatus[row.review_status] || row.review_status, 'result-summary'));
      btn.addEventListener('click', () => show(row, true)); result.append(btn);
    }
    if (!matches.length) {
      result.append(el('p', 'No matching experimental records.', 'review-results-empty')); selected = null;
      const detail = $('review-detail'); detail.className = 'empty-state'; detail.replaceChildren(el('h2', 'No matching evidence'), el('p', 'Change the search or filters to inspect records.'));
    } else show(matches.find(row => row.id === selected) || matches[0]);
  }
  async function init() {
    try {
      const raw=await exactSnapshot();
      const data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
      if (data.format !== 'LIBRARY-EVIDENCE-REVIEW/0.1' || !Array.isArray(data.records) || data.canonical_promotion_authorized !== false || data.canonical_verification_records !== 0 || data.records.some(r => r.canonical_promotion_authorized !== false)) throw new Error('Unsupported evidence snapshot');
      records = data.records;
      for(const id of controls) $(id).disabled=false;
      $('review-snapshot-download').hidden=false;
      $('review-snapshot-download').addEventListener('click',()=>downloadBytes(raw,'evidence-review.json')); $('staged-count').textContent = fmt(records.length); $('canonical-count').textContent = fmt(data.canonical_verification_records);
      $('review-search').addEventListener('input', render); $('review-experiment').addEventListener('change', render); $('review-status').addEventListener('change', render);
      $('review-clear').addEventListener('click', () => { $('review-search').value = ''; $('review-experiment').value = 'all'; $('review-status').value = 'all'; render(); $('review-search').focus(); });
      const claim = new URLSearchParams(location.search).get('claim'); if (claim) $('review-search').value = claim;
      render();
    } catch (error) {
      records=[];selected=null;for(const id of controls) $(id).disabled=true;
      $('review-snapshot-download').hidden=true;$('staged-count').textContent='Unavailable';$('canonical-count').textContent='Unavailable';
      $('review-count').textContent='Evidence unavailable';$('review-results').replaceChildren();
      $('review-detail').className='empty-state';$('review-detail').replaceChildren(el('h2','Evidence unavailable'),el('p','No archived verdict or obligation is displayed without the exact snapshot.'));
      const e=$('review-error');e.hidden=false;e.textContent='Unable to verify the exact evidence snapshot. No count, verdict or review packet inferred.';
    }
  }
  document.querySelector(".skip-link").addEventListener("click", e=>{e.preventDefault();const search=$("review-search");if(!search.disabled)search.focus();else if(!$("review-error").hidden)$("review-error").focus();});
  init();
})();
