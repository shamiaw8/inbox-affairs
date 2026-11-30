import React, { useEffect, useState } from 'react';
import './warroom.css';

const emptyEvent = {
  name: '', event_date: '', venue: ''
};

const emptyTask = {
  event_id: '', employee_id: '', title: '',
  priority: 'medium', status: 'pending', due_date: ''
};

async function api(path, method = 'GET', data) {
  const response = await fetch('/api/operations' + path, {
    method,
    headers: {'Content-Type': 'application/json'},
    ...(data ? {body: JSON.stringify(data)} : {})
  });

  const result = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof result.detail === 'string'
        ? result.detail
        : 'Request failed. Check your input.'
    );
  }

  return result;
}

export default function WarRoom() {
  const [events, setEvents] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [selected, setSelected] = useState('all');
  const [status, setStatus] = useState('all');
  const [eventForm, setEventForm] = useState(emptyEvent);
  const [taskForm, setTaskForm] = useState(emptyTask);
  const [employeeForm, setEmployeeForm] = useState({
    name: '', department: ''
  });
  const [editingEvent, setEditingEvent] = useState(null);
  const [editingTask, setEditingTask] = useState(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);

  async function load() {
    const [e, emp, t] = await Promise.all([
      api('/events'),
      api('/employees'),
      api('/tasks')
    ]);

    setEvents(e);
    setEmployees(emp);
    setTasks(t);
  }

  useEffect(() => {
    load().catch(e => setError(e.message));
  }, []);

  async function perform(action, message) {
    setBusy(true);
    setError('');
    setNotice('');

    try {
      await action();
      await load();
      setNotice(message);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  function field(setter) {
    return e => {
      const {name, value} = e.target;
      setter(old => ({...old, [name]: value}));
    };
  }

  function saveEvent(e) {
    e.preventDefault();

    perform(async () => {
      await api(
        editingEvent ? `/events/${editingEvent}` : '/events',
        editingEvent ? 'PUT' : 'POST',
        eventForm
      );
      setEventForm(emptyEvent);
      setEditingEvent(null);
    }, 'Event saved.');
  }

  function saveEmployee(e) {
    e.preventDefault();

    perform(async () => {
      await api('/employees', 'POST', employeeForm);
      setEmployeeForm({name: '', department: ''});
    }, 'Employee added.');
  }

  function saveTask(e) {
    e.preventDefault();

    perform(async () => {
      await api(
        editingTask ? `/tasks/${editingTask}` : '/tasks',
        editingTask ? 'PUT' : 'POST',
        {
          ...taskForm,
          event_id: Number(taskForm.event_id),
          employee_id: Number(taskForm.employee_id)
        }
      );

      setTaskForm(emptyTask);
      setEditingTask(null);
    }, 'Task saved.');
  }

  function editTask(task) {
    const {
      event_id, employee_id, title,
      priority, status, due_date
    } = task;

    setTaskForm({
      event_id, employee_id, title,
      priority, status, due_date
    });

    setEditingTask(task.id);
    document.getElementById('task-editor')
      .scrollIntoView({behavior:'smooth'});
  }

  const scoped = tasks.filter(t =>
    selected === 'all' || String(t.event_id) === selected
  );

  const completed = scoped.filter(
    t => t.status === 'completed'
  ).length;

  const readiness = scoped.length
    ? Math.round(completed / scoped.length * 100)
    : 0;

  const visible = scoped.filter(t =>
    status === 'all' || t.status === status
  );

  return (
    <main className="warroom">
      <section className="war-hero">
        <small>BEHIND THE SCREEN / MODULE 002</small>
        <h1>the war<br/>room.</h1>
        <p>Organized chaos is still organized.</p>
      </section>

      <p className="disclaimer">
        Independent portfolio project.
        All events and employee records are fictional.
      </p>

      {error && <p role="alert" className="error">{error}</p>}
      <p role="status">{notice}</p>

      <section className="metrics">
        {[
          ['Total events', events.length, 'pink'],
          ['Assigned tasks', scoped.length, 'silver'],
          ['Completed tasks', completed, 'cream'],
          ['Readiness', readiness + '%', 'green']
        ].map(([label, value, color]) => (
          <article className={'metric ' + color} key={label}>
            <small>{label}</small>
            <strong>{value}</strong>
          </article>
        ))}
      </section>

      <section className="panel">
        <h2>The event calendar.</h2>

        <div className="event-grid">
          {events.map(event => (
            <article className="event-card" key={event.id}>
              <small>EVENT / {event.id}</small>
              <h3>{event.name}</h3>
              <p>{event.event_date} / {event.venue}</p>
              <p>
                {event.completed} of {event.task_count}
                {' '}tasks completed
              </p>

              <progress max="100" value={event.readiness}
                aria-label={`${event.name} readiness`}/>
              <p>{event.readiness}% ready</p>

              <div className="actions">
                <button onClick={() =>
                  setSelected(String(event.id))
                }>View tasks</button>

                <button disabled={busy}
                  className="secondary"
                  onClick={() => {
                    setEditingEvent(event.id);
                    setEventForm({
                      name: event.name,
                      event_date: event.event_date,
                      venue: event.venue
                    });
                    document.getElementById('event-editor')
                      .scrollIntoView({behavior:'smooth'});
                  }}>Edit</button>

                <button disabled={busy}
                  className="secondary"
                  onClick={() => {
                    if (!window.confirm(
                      'Delete this event and all its tasks?'
                    )) return;

                    perform(async () => {
                      await api(`/events/${event.id}`, 'DELETE');
                      setSelected('all');
                      setEditingTask(null);
                      setTaskForm(emptyTask);
                      setEditingEvent(null);
                      setEventForm(emptyEvent);
                    }, 'Event and associated tasks deleted.');
                  }}>Delete</button>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="panel" id="event-editor">
        <h2>{editingEvent ? 'Edit event.' : 'Make a date.'}</h2>

        <form onSubmit={saveEvent}>
          <fieldset disabled={busy}>
            <div className="formgrid">
              <label>Event name
                <input name="name" required maxLength="120"
                  value={eventForm.name}
                  onChange={field(setEventForm)}/>
              </label>

              <label>Event date
                <input name="event_date" type="date" required
                  value={eventForm.event_date}
                  onChange={field(setEventForm)}/>
              </label>

              <label>Venue
                <input name="venue" required maxLength="120"
                  value={eventForm.venue}
                  onChange={field(setEventForm)}/>
              </label>
            </div>

            <div className="actions">
              <button type="submit">
                {editingEvent ? 'Save event' : '+ Create event'}
              </button>

              {editingEvent && <button type="button"
                className="secondary"
                onClick={() => {
                  setEditingEvent(null);
                  setEventForm(emptyEvent);
                }}>Cancel</button>}
            </div>
          </fieldset>
        </form>
      </section>

      <section className="panel" id="task-editor">
        <h2>{editingTask ? 'Edit assignment.' : 'Delegate it.'}</h2>

        <form onSubmit={saveTask}>
          <fieldset disabled={busy}>
            <div className="formgrid">
              <label>Task title
                <input name="title" required maxLength="150"
                  value={taskForm.title}
                  onChange={field(setTaskForm)}/>
              </label>

              <label>Event
                <select name="event_id" required
                  value={taskForm.event_id}
                  onChange={field(setTaskForm)}>
                  <option value="">Choose event</option>
                  {events.map(e =>
                    <option key={e.id} value={e.id}>
                      {e.name}
                    </option>
                  )}
                </select>
              </label>

              <label>Assigned employee
                <select name="employee_id" required
                  value={taskForm.employee_id}
                  onChange={field(setTaskForm)}>
                  <option value="">Choose employee</option>
                  {employees.map(e =>
                    <option key={e.id} value={e.id}>
                      {e.name} / {e.department}
                    </option>
                  )}
                </select>
              </label>

              <label>Priority
                <select name="priority"
                  value={taskForm.priority}
                  onChange={field(setTaskForm)}>
                  {['low','medium','high'].map(p =>
                    <option key={p}>{p}</option>
                  )}
                </select>
              </label>

              <label>Status
                <select name="status"
                  value={taskForm.status}
                  onChange={field(setTaskForm)}>
                  {['pending','in progress','completed'].map(s =>
                    <option key={s}>{s}</option>
                  )}
                </select>
              </label>

              <label>Due date
                <input type="date" name="due_date" required
                  value={taskForm.due_date}
                  onChange={field(setTaskForm)}/>
              </label>
            </div>

            <div className="actions">
              <button type="submit">
                {editingTask ? 'Save assignment' : '+ Assign task'}
              </button>

              {editingTask && <button type="button"
                className="secondary"
                onClick={() => {
                  setEditingTask(null);
                  setTaskForm(emptyTask);
                }}>Cancel</button>}
            </div>
          </fieldset>
        </form>
      </section>

      <section className="panel">
        <h2>The task board.</h2>

        <div className="formgrid">
          <label>Filter by event
            <select value={selected}
              onChange={e => setSelected(e.target.value)}>
              <option value="all">All events</option>
              {events.map(e =>
                <option key={e.id} value={e.id}>{e.name}</option>
              )}
            </select>
          </label>

          <label>Filter by status
            <select value={status}
              onChange={e => setStatus(e.target.value)}>
              <option value="all">All statuses</option>
              {['pending','in progress','completed'].map(s =>
                <option key={s}>{s}</option>
              )}
            </select>
          </label>
        </div>

        <p>{visible.length} task(s) shown</p>

        {visible.length === 0 && <p>No matching tasks.</p>}

        {visible.map(task => (
          <article className="task-card" key={task.id}>
            <div>
              <small>{task.event_name}</small>
              <h3>{task.title}</h3>
              <p>{task.employee_name} / {task.department}</p>
              <p>Due: {task.due_date}</p>

              <span className={'priority ' + task.priority}>
                {task.priority} priority
              </span>
            </div>

            <div className="task-controls">
              <label>Task status
                <select disabled={busy} value={task.status}
                  onChange={e => {
                    const value = e.target.value;
                    perform(() => api(
                      `/tasks/${task.id}`, 'PATCH',
                      {status: value}
                    ), 'Task status updated.');
                  }}>
                  {['pending','in progress','completed'].map(s =>
                    <option key={s}>{s}</option>
                  )}
                </select>
              </label>

              <div className="actions">
                <button disabled={busy}
                  onClick={() => editTask(task)}>Edit</button>

                <button disabled={busy} className="secondary"
                  onClick={() => {
                    if (!window.confirm('Delete this task?')) return;

                    perform(async () => {
                      await api(`/tasks/${task.id}`, 'DELETE');
                      if (editingTask === task.id) {
                        setEditingTask(null);
                        setTaskForm(emptyTask);
                      }
                    }, 'Task deleted.');
                  }}>Delete</button>
              </div>
            </div>
          </article>
        ))}
      </section>

      <section className="panel">
        <h2>Meet the team.</h2>

        <div className="event-grid">
          {employees.map(e => (
            <article className="employee-card" key={e.id}>
              <small>{e.department}</small>
              <h3>{e.name}</h3>
              <p>{e.assigned_tasks} assigned tasks</p>
              <strong>{e.open_tasks} open tasks</strong>
            </article>
          ))}
        </div>

        <h3>Add a team member.</h3>

        <form onSubmit={saveEmployee}>
          <fieldset disabled={busy}>
            <div className="formgrid">
              <label>Employee name
                <input name="name" required maxLength="100"
                  value={employeeForm.name}
                  onChange={field(setEmployeeForm)}/>
              </label>

              <label>Department
                <input name="department" required maxLength="100"
                  value={employeeForm.department}
                  onChange={field(setEmployeeForm)}/>
              </label>
            </div>

            <div className="actions">
              <button type="submit">+ Add employee</button>
            </div>
          </fieldset>
        </form>
      </section>
    </main>
  );
}
