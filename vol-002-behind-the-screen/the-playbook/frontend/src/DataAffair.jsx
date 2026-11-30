import React, { useState, useEffect } from 'react';
import './dataaffair.css';

function localDate() {
  const d = new Date();
  return [
    d.getFullYear(),
    String(d.getMonth() + 1).padStart(2, '0'),
    String(d.getDate()).padStart(2, '0')
  ].join('-');
}

function csvCell(value) {
  let text = String(value ?? '');

  // Protect spreadsheet users from formula injection.
  if (/^[\s]*[=+\-@]/.test(text) || /^[\t\r\n]/.test(text)) {
    text = "'" + text;
  }

  return '"' + text.replace(/"/g, '""') + '"';
}

function downloadCSV(name, rows, columns, asOf) {
  const content = [
    [...columns.map(c => c.label), 'Deadline reference date'],
    ...rows.map(row => [
      ...columns.map(c => row[c.key]),
      asOf
    ])
  ].map(row => row.map(csvCell).join(',')).join('\r\n');

  const blob = new Blob(
    ['\uFEFF' + content],
    {type: 'text/csv;charset=utf-8;'}
  );

  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');

  link.href = url;
  link.download = `data-affair-${name}-${asOf}.csv`;
  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function ReportTable({title, name, rows, columns, asOf}) {
  return (
    <section className="panel report-panel">
      <div className="report-heading">
        <h2>{title}</h2>
        <button
          className="secondary"
          onClick={() => downloadCSV(name, rows, columns, asOf)}>
          Export CSV
        </button>
      </div>

      {rows.length === 0 ? (
        <p>No matching records.</p>
      ) : (
        <div className="report-scroll" tabIndex="0"
          role="region" aria-label={title}>
          <table>
            <caption className="sr-only">{title}</caption>
            <thead>
              <tr>
                {columns.map(c =>
                  <th scope="col" key={c.key}>{c.label}</th>
                )}
              </tr>
            </thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={row.id ?? i}>
                  {columns.map(c =>
                    <td key={c.key}>
                      {row[c.key]}
                      {c.key === 'completion_rate' ||
                       c.key === 'readiness' ? '%' : ''}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <small>{rows.length} record(s)</small>
    </section>
  );
}

function Bar({label, value, max, color, suffix = ''}) {
  const width = max ? Math.min(value / max * 100, 100) : 0;

  return (
    <div className="analytics-bar">
      <div className="bar-label">
        <span>{label}</span>
        <strong>{value}{suffix}</strong>
      </div>
      <div className="bar-track">
        <div className="bar-fill"
          style={{width: width + '%', background: color}}/>
      </div>
    </div>
  );
}

const col = (key, label) => ({key, label});

export default function DataAffair() {
  const [report, setReport] = useState(null);
  const [asOf, setAsOf] = useState(localDate);
  const [department, setDepartment] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [updated, setUpdated] = useState('');

  async function load(day) {
    setLoading(true);
    setError('');

    try {
      const response = await fetch(
        '/api/analytics/report?as_of=' +
        encodeURIComponent(day)
      );

      if (!response.ok) {
        throw new Error('Unable to load report.');
      }

      const data = await response.json();

      setReport(data);
      setUpdated(new Date().toLocaleTimeString());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(localDate());
  }, []);

  const filtered = rows => rows.filter(row =>
    department === 'all' ||
    row.department === department
  );

  return (
    <main className="data-affair">
      <section className="data-hero">
        <small>BEHIND THE SCREEN / MODULE 003</small>
        <h1>the data<br/>affair.</h1>
        <p>Numbers don't lie. Dashboards shouldn't either.</p>
      </section>

      <p className="disclaimer">
        Live reporting from the application database.
        All underlying records are fictional.
      </p>

      <section className="panel">
        <h2>Set the scene.</h2>

        <form onSubmit={e => {
          e.preventDefault();
          load(asOf);
        }}>
          <div className="formgrid">
            <label>Deadline reference date
              <input type="date" required value={asOf}
                disabled={loading}
                onChange={e => setAsOf(e.target.value)}/>
            </label>

            <label>Department detail filter
              <select value={department}
                onChange={e => setDepartment(e.target.value)}>
                <option value="all">All departments</option>
                {report && [...new Set([
                  ...report.departments.map(d => d.department),
                  ...report.overdue_campaigns.map(d => d.department)
                ])].sort().map(d =>
                  <option key={d}>{d}</option>
                )}
              </select>
            </label>
          </div>

          <div className="actions">
            <button disabled={loading} type="submit">
              {loading ? 'Loading...' : 'Refresh report'}
            </button>

            <button disabled={loading} type="button"
              className="secondary"
              onClick={() => {
                const today = localDate();
                setAsOf(today);
                setDepartment('all');
                load(today);
              }}>
              Reset filters
            </button>
          </div>
        </form>

        <p className="report-note">
          The reference date changes overdue calculations,
          not historical record contents. Department filtering
          applies to detail tables only.
        </p>

        {report && <p role="status">
          Deadline reference: {report.as_of}
          {' / '}Last refreshed: {updated}
        </p>}
      </section>

      {error && <p className="error" role="alert">
        {error} Any displayed report may be out of date.
      </p>}

      {!report && !error && <p>Loading analytics...</p>}

      {report && (
        <>
          <section className="metrics">
            {[
              ['Total campaigns', report.campaigns.total, 'pink'],
              ['Total events', report.event_count, 'silver'],
              ['Employees', report.employee_count, 'cream'],
              ['Task completion', report.tasks.completion_rate + '%', 'green'],
              ['Open tasks', report.tasks.open, 'silver'],
              ['Overdue tasks', report.tasks.overdue, 'pink'],
              ['Overdue campaigns', report.campaigns.overdue, 'cream'],
              ['High-priority open', report.tasks.high_priority_open, 'green']
            ].map(([label,value,color]) => (
              <article key={label} className={'metric ' + color}>
                <small>{label}</small>
                <strong>{value}</strong>
              </article>
            ))}
          </section>

          <div className="analytics-grid">
            <section className="panel">
              <h2>Campaign pipeline.</h2>
              {[
                ['Planned', 'planned', '#f5b9d0'],
                ['In progress', 'in_progress', '#244ccb'],
                ['Completed', 'completed', '#a9bf55']
              ].map(([label,key,color]) =>
                <Bar key={key} label={label}
                  value={report.campaigns[key]}
                  max={report.campaigns.total}
                  color={color}/>
              )}
            </section>

            <section className="panel">
              <h2>Task pipeline.</h2>
              {[
                ['Pending', 'pending', '#f33d86'],
                ['In progress', 'in_progress', '#244ccb'],
                ['Completed', 'completed', '#a9bf55']
              ].map(([label,key,color]) =>
                <Bar key={key} label={label}
                  value={report.tasks[key]}
                  max={report.tasks.total}
                  color={color}/>
              )}
            </section>
          </div>

          <section className="panel">
            <h2>Department completion.</h2>
            {report.departments.map(d =>
              <Bar key={d.department}
                label={d.department}
                value={d.completion_rate}
                max={100}
                suffix="%"
                color="#a9bf55"/>
            )}
            <p className="report-note">
              Completion is a task-count metric, not an
              assessment of employee productivity or quality.
            </p>
          </section>

          <section className="panel">
            <h2>Event readiness.</h2>
            {report.events.map(e =>
              <Bar key={e.id}
                label={`${e.name} (${e.completed}/${e.assigned})`}
                value={e.readiness}
                max={100}
                suffix="%"
                color="#244ccb"/>
            )}
          </section>

          <section className="panel">
            <h2>Channel distribution.</h2>
            {report.channels.map(c =>
              <Bar key={c.channel}
                label={c.channel}
                value={c.total}
                max={report.campaigns.total}
                color="#f33d86"/>
            )}
          </section>

          <ReportTable
            title="Department report."
            name="departments"
            rows={filtered(report.departments)}
            asOf={report.as_of}
            columns={[
              col('department','Department'),
              col('employees','Employees'),
              col('assigned','Assigned'),
              col('completed','Completed'),
              col('open','Open'),
              col('overdue','Overdue'),
              col('completion_rate','Completion (%)')
            ]}/>

          <ReportTable
            title="Employee workload."
            name="workload"
            rows={filtered(report.workload)}
            asOf={report.as_of}
            columns={[
              col('name','Employee'),
              col('department','Department'),
              col('assigned','Assigned'),
              col('completed','Completed'),
              col('open','Open'),
              col('overdue','Overdue')
            ]}/>

          <ReportTable
            title="Event operations report."
            name="events"
            rows={report.events}
            asOf={report.as_of}
            columns={[
              col('name','Event'),
              col('event_date','Event date'),
              col('assigned','Tasks'),
              col('completed','Completed'),
              col('overdue','Overdue'),
              col('readiness','Readiness (%)')
            ]}/>

          <ReportTable
            title="Campaign channel report."
            name="channels"
            rows={report.channels}
            asOf={report.as_of}
            columns={[
              col('channel','Channel'),
              col('total','Campaigns'),
              col('completed','Completed')
            ]}/>

          <ReportTable
            title="Overdue task report."
            name="overdue-tasks"
            rows={filtered(report.overdue_tasks)}
            asOf={report.as_of}
            columns={[
              col('title','Task'),
              col('event','Event'),
              col('employee','Employee'),
              col('department','Department'),
              col('priority','Priority'),
              col('due_date','Due date'),
              col('days_overdue','Days overdue')
            ]}/>

          <ReportTable
            title="Overdue campaign report."
            name="overdue-campaigns"
            rows={filtered(report.overdue_campaigns)}
            asOf={report.as_of}
            columns={[
              col('name','Campaign'),
              col('department','Department'),
              col('channel','Channel'),
              col('status','Status'),
              col('due_date','Due date'),
              col('days_overdue','Days overdue')
            ]}/>
        </>
      )}

      <footer>
        INBOX AFFAIRS. / BUSINESS INTELLIGENCE + SQL
      </footer>
    </main>
  );
}
