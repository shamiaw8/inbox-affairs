import DataAffair from './DataAffair.jsx';
import WarRoom from './WarRoom.jsx';
import React, { useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

const emptyForm = {
  name: '',
  department: '',
  channel: 'Email',
  status: 'planned',
  due_date: ''
};

async function request(path, options = {}) {
  const response = await fetch('/api' + path, {
    ...options,
    headers: { 'Content-Type': 'application/json' }
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      typeof error.detail === 'string'
        ? error.detail
        : `Request failed (${response.status}). Check your input.`
    );
  }

  return response.json();
}

function App() {
  const [campaigns, setCampaigns] = useState([]);
  const [stats, setStats] = useState({});
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState(null);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  async function load() {
    const [records, totals] = await Promise.all([
      request('/campaigns'),
      request('/stats')
    ]);
    setCampaigns(records);
    setStats(totals);
  }

  useEffect(() => {
    load()
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  function change(e) {
    setForm(previous => ({
      ...previous,
      [e.target.name]: e.target.value
    }));
  }

  function reset() {
    setForm(emptyForm);
    setEditing(null);
  }

  async function save(e) {
    e.preventDefault();
    setBusy(true);
    setError('');
    setNotice('');

    try {
      await request(
        editing ? `/campaigns/${editing}` : '/campaigns',
        {
          method: editing ? 'PUT' : 'POST',
          body: JSON.stringify(form)
        }
      );

      setNotice(editing ? 'Campaign updated.' : 'Campaign created.');
      reset();
      await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  function edit(campaign) {
    const { name, department, channel, status, due_date } = campaign;
    setForm({ name, department, channel, status, due_date });
    setEditing(campaign.id);
    document.getElementById('editor').scrollIntoView({
      behavior: 'smooth'
    });
  }

  async function remove(campaign) {
    if (!window.confirm(`Delete "${campaign.name}"?`)) return;

    setBusy(true);
    setError('');
    setNotice('');

    try {
      await request(`/campaigns/${campaign.id}`, {
        method: 'DELETE'
      });

      if (editing === campaign.id) reset();
      setNotice('Campaign deleted.');
      await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  const visible = campaigns.filter(c =>
    (filter === 'all' || c.status === filter) &&
    `${c.name} ${c.department} ${c.channel}`
      .toLowerCase().includes(search.toLowerCase())
  );

  return (
    <>
      <header>
        <strong>inbox affairs. ✦ / vol. 002</strong>
        <span>sports operations workspace</span>
      </header>

      <main>
        <section className="hero">
          <small>BEHIND THE SCREEN / MODULE 001</small>
          <h1>the<br/>playbook<span>.</span></h1>
          <p>Good campaigns don't happen by accident.</p>
        </section>

        <p className="disclaimer">
          Independent portfolio project. All records are fictional.
        </p>

        <section className="metrics" aria-label="Campaign totals">
          {[
            ['Total campaigns', stats.total, 'pink'],
            ['Planned', stats.planned, 'cream'],
            ['In progress', stats.in_progress, 'green'],
            ['Completed', stats.completed, 'silver']
          ].map(([label, value, color]) => (
            <article className={`metric ${color}`} key={label}>
              <small>{label}</small>
              <strong>{value ?? '—'}</strong>
            </article>
          ))}
        </section>

        {error && <p className="error" role="alert">{error}</p>}
        <p role="status">{notice}</p>

        <section className="panel" id="editor">
          <h2>{editing ? 'Edit campaign.' : 'Make it happen.'}</h2>
          <form onSubmit={save}>
            <fieldset disabled={busy}>
              <div className="formgrid">
                <label>
                  Campaign name
                  <input name="name" required maxLength="120"
                    value={form.name} onChange={change}/>
                </label>

                <label>
                  Department
                  <input name="department" required maxLength="80"
                    value={form.department} onChange={change}/>
                </label>

                <label>
                  Channel
                  <select name="channel" value={form.channel}
                    onChange={change}>
                    {['Email','SMS','Push','Social','Web'].map(c =>
                      <option key={c}>{c}</option>
                    )}
                  </select>
                </label>

                <label>
                  Status
                  <select name="status" value={form.status}
                    onChange={change}>
                    {['planned','in progress','completed'].map(s =>
                      <option key={s}>{s}</option>
                    )}
                  </select>
                </label>

                <label>
                  Due date
                  <input type="date" name="due_date" required
                    value={form.due_date} onChange={change}/>
                </label>
              </div>

              <div className="actions">
                <button type="submit">
                  {editing ? 'Save changes' : '+ Create campaign'}
                </button>
                {editing &&
                  <button type="button" className="secondary"
                    onClick={reset}>Cancel</button>}
              </div>
            </fieldset>
          </form>
        </section>

        <section className="panel">
          <h2>The campaign workspace.</h2>

          <div className="formgrid">
            <label>
              Search campaigns
              <input type="search" value={search}
                onChange={e => setSearch(e.target.value)}
                placeholder="Search name, department or channel"/>
            </label>

            <label>
              Filter by status
              <select value={filter}
                onChange={e => setFilter(e.target.value)}>
                <option value="all">All statuses</option>
                {['planned','in progress','completed'].map(s =>
                  <option key={s}>{s}</option>
                )}
              </select>
            </label>
          </div>

          <p>{loading ? 'Loading campaigns...' :
            `${visible.length} campaign(s) shown`}</p>

          {!loading && visible.length === 0 &&
            <p>No matching campaigns.</p>}

          {visible.map(c => (
            <article className="campaign" key={c.id}>
              <div>
                <small>CAMPAIGN / {String(c.id).padStart(3,'0')}</small>
                <h3>{c.name}</h3>
                <p>{c.department} / {c.channel}</p>
                <p>Due: {c.due_date}</p>
              </div>

              <div>
                <span className={'status ' + c.status.replace(' ','-')}>
                  {c.status}
                </span>
                <div className="actions">
                  <button disabled={busy} onClick={() => edit(c)}
                    aria-label={`Edit ${c.name}`}>Edit</button>
                  <button disabled={busy} className="secondary"
                    onClick={() => remove(c)}
                    aria-label={`Delete ${c.name}`}>Delete</button>
                </div>
              </div>
            </article>
          ))}
        </section>
      </main>

      <footer>
        INBOX AFFAIRS. / REACT + PYTHON + SQL
      </footer>
    </>
  );
}



function Workspace() {
  function currentPage() {
    const hash = window.location.hash.slice(1);
    return ['playbook','war-room','data-affair'].includes(hash)
      ? hash : 'playbook';
  }

  const [page, setPage] = useState(currentPage);

  useEffect(() => {
    function navigate() {
      setPage(currentPage());
      window.scrollTo(0, 0);
    }

    window.addEventListener('hashchange', navigate);
    return () => window.removeEventListener(
      'hashchange', navigate
    );
  }, []);

  return (
    <>
      {import.meta.env.VITE_PUBLIC_DEMO === '1' && (
        <div style={{
          padding: '14px 6%',
          background: '#a9bf55',
          color: '#171717'
        }}>
          Public read-only demo. Editing features are
          available when running the source code locally.
        </div>
      )}
      <nav className="module-nav" aria-label="Workspace modules">
        {[
          ['playbook','001 / the playbook.'],
          ['war-room','002 / the war room.'],
          ['data-affair','003 / the data affair.']
        ].map(([key,label]) => (
          <a key={key} href={'#' + key}
            aria-current={page === key ? 'page' : undefined}>
            {label}
          </a>
        ))}
      </nav>

      {page === 'data-affair' ? <DataAffair/> :
       page === 'war-room' ? <WarRoom/> : <App/>}
    </>
  );
}

createRoot(document.getElementById('root')).render(<Workspace/>);

