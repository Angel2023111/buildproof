import { useMemo, useState } from 'react';
import {
  ShieldCheck, LayoutDashboard, ListChecks, FileSearch, Play, AlertTriangle,
  CheckCircle2, XCircle, Download, Printer, RefreshCw
} from 'lucide-react';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

const sample = `Employees can view only their own expense records.
Managers can view all expense records.
Employees must not approve expenses.
Managers can approve pending employee expenses.
Managers must not approve their own expenses.
Expenses greater than 50,000 require manager approval.`;

function saveJson(data) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = 'buildproof-audit.json';
  anchor.click();
  URL.revokeObjectURL(url);
}

const statusClass = status => status === 'PASS' ? 'pass' : status === 'FAIL' ? 'fail' : 'unsupported';

export default function App() {
  const [input, setInput] = useState(sample);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [tab, setTab] = useState('audit');
  const [filter, setFilter] = useState('ALL');

  const run = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await fetch(`${API_BASE_URL}/api/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ requirements_text: input }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || `API error ${response.status}`);
      setReport(data);
      setTab('audit');
      setFilter('ALL');
    } catch (err) {
      setError(`${err.message} — check the backend terminal and backend/.env configuration.`);
    } finally {
      setLoading(false);
    }
  };

  const results = useMemo(
    () => report?.results?.filter(item => filter === 'ALL' || item.status === filter) || [],
    [report, filter]
  );
  const risk = Object.fromEntries((report?.requirements || []).map(item => [item.requirement_id, item.risk]));
  const verdict = report?.verdict;
  const failedResults = report?.results?.filter(item => item.status === 'FAIL') || [];
  const coverage = report?.requirement_coverage || {};

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand"><b>B</b><div><strong>BuildProof</strong><small>RELEASE AUDITOR</small></div></div>
        <label>WORKSPACE</label>
        {[
          ['audit', LayoutDashboard, 'Release audit'],
          ['requirements', ListChecks, 'Requirements'],
          ['evidence', FileSearch, 'Test evidence'],
        ].map(([id, Icon, name]) => (
          <button key={id} className={tab === id ? 'nav active' : 'nav'} onClick={() => setTab(id)}>
            <Icon size={16} />{name}
          </button>
        ))}
        <div className="sidefoot"><span>● Demo environment</span><small>BUILDPROOF · MVP 1.1</small></div>
      </aside>

      <main>
        <header>
          <div><small>WORKSPACE / {tab.toUpperCase()}</small><h2>{tab === 'audit' ? 'Release assessment' : tab === 'requirements' ? 'Requirement traceability' : 'Execution evidence'}</h2></div>
          <span className="env">CONTROLLED DEMO</span>
        </header>

        {tab === 'audit' && <>
          <section className="intro">
            <small>REQUIREMENT-GROUNDED VERIFICATION</small>
            <h1>Know what's safe to ship.</h1>
            <p>Translate product requirements into executable checks and evidence-backed release decisions.</p>
          </section>
          <section className="panel input">
            <div className="sectionhead"><h3><i>01</i> Application requirements</h3><small>NATURAL LANGUAGE INPUT</small></div>
            <textarea value={input} onChange={event => setInput(event.target.value)} rows="6" />
            <div className="inputfoot">
              <span>Specify roles, permissions, limits, and expected behavior.</span>
              <button className="primary" disabled={loading || input.trim().length < 20} onClick={run}>
                {loading ? <><RefreshCw className="spin" /> Analyzing & testing…</> : <><Play size={15} /> Run release audit</>}
              </button>
            </div>
            {error && <div className="error"><AlertTriangle size={16} />{error}</div>}
          </section>

          {!report ? <section className="empty">
            <ShieldCheck size={35} /><h3>Ready when your requirements are.</h3>
            <p>BuildProof extracts requirements, generates scenarios, executes supported checks against the local demo application, and attaches evidence to every result.</p>
          </section> : <>
            <section className={`verdict ${verdict === 'BLOCKED' ? 'danger' : verdict === 'READY' ? 'good' : 'warn'}`}>
              <div><small>RELEASE ASSESSMENT</small><h2>{verdict}</h2>
                <p>{verdict === 'BLOCKED'
                  ? 'One or more requirements failed verification. Review findings before release.'
                  : verdict === 'READY'
                    ? 'All generated scenarios were executed successfully. Review assumptions before relying on this result.'
                    : 'No scenario failed, but some scenarios could not be verified. Do not treat unsupported checks as passing.'}</p>
              </div>
              {verdict === 'BLOCKED' ? <XCircle size={42} /> : verdict === 'READY' ? <CheckCircle2 size={42} /> : <AlertTriangle size={42} />}
            </section>

            <div className="metrics">
              {[
                ['TOTAL SCENARIOS', report.total, ''], ['PASSED', report.passed, 'green'],
                ['FAILED', report.failed, 'red'], ['UNSUPPORTED', report.unsupported, 'amber'],
              ].map(([label, value, color]) => <div className="metric" key={label}><small>{label}</small><b className={color}>{value}</b></div>)}
            </div>
            <div className="metrics">
              {[
                ['REQUIREMENTS', coverage.total_requirements],
                ['FULLY VERIFIED', coverage.fully_verified ?? 0],
                ['PARTIALLY VERIFIED', coverage.partially_verified ?? 0],
                ['UNVERIFIED', coverage.unverified ?? 0],
              ].map(([label, value]) => <div className="metric" key={label}><small>{label}</small><b>{value}</b></div>)}
            </div>

            <section className="panel section">
              <div className="sectionhead"><h3><i>02</i> Findings & execution evidence</h3><small>{report.failed} FAILURES</small></div>
              {failedResults.length === 0 ? <p className="muted">No failing scenarios in this audit.</p> : failedResults.map(item => (
                <article className="finding" key={`${item.requirement_id}-${item.test_name}`}>
                  <div className="findingtop"><small>VERIFICATION FAILURE · {(risk[item.requirement_id] || 'unrated').toUpperCase()} RISK</small><span className="pill fail">FAIL</span></div>
                  <h4>{item.test_name}</h4>
                  <p>Requirement {item.requirement_id} was not satisfied by the tested application behavior.</p>
                  <div className="evgrid">
                    <div><small>HTTP STATUS</small><b>{item.evidence?.http_status ?? '—'}</b></div>
                    <div><small>EXPECTED</small><b>{item.evidence?.expected_statuses?.join(' / ') ?? '—'}</b></div>
                    <div><small>TEST TEMPLATE</small><b>{item.template_id}</b></div>
                  </div>
                  <Evidence data={item.evidence?.response_excerpt} />
                </article>
              ))}
              <div className="filters">{['ALL', 'PASS', 'FAIL', 'UNSUPPORTED'].map(value => (
                <button key={value} className={filter === value ? 'chosen' : ''} onClick={() => setFilter(value)}>{value}</button>
              ))}</div>
              <ResultRows rows={results} />
            </section>

            <section className="panel section">
              <div className="sectionhead"><h3><i>03</i> Requirement traceability</h3><small>{report.requirements.length} REQUIREMENTS</small></div>
              <ReqList report={report} />
            </section>

            {(report.clarification_questions?.length > 0 || report.assumptions?.length > 0) && <section className="panel section">
              <div className="sectionhead"><h3><i>04</i> Clarifications & assumptions</h3><small>AI-GENERATED</small></div>
              {report.clarification_questions?.length > 0 && <><h4>Clarification questions</h4><ul>{report.clarification_questions.map((item, index) => <li key={index}>{item}</li>)}</ul></>}
              {report.assumptions?.length > 0 && <><h4>Assumptions</h4><ul>{report.assumptions.map((item, index) => <li key={index}>{item}</li>)}</ul></>}
            </section>}
            <div className="exports">
              <button onClick={() => saveJson(report)}><Download size={15} /> Export JSON</button>
              <button onClick={() => window.print()}><Printer size={15} /> Print / Save PDF</button>
            </div>
          </>}
        </>}

        {tab === 'requirements' && <section className="panel section">
          <div className="sectionhead"><h3>Requirement traceability</h3><small>{report ? `${report.requirements.length} REQUIREMENTS` : 'NO AUDIT YET'}</small></div>
          {report ? <ReqList report={report} /> : <p className="muted">Run an audit to see extracted requirements.</p>}
        </section>}
        {tab === 'evidence' && <section className="panel section">
          <div className="sectionhead"><h3>Test execution evidence</h3><small>{report ? `${report.total} SCENARIOS` : 'NO AUDIT YET'}</small></div>
          {report ? <ResultRows rows={report.results} /> : <p className="muted">Run an audit to inspect evidence.</p>}
        </section>}
        <footer>BUILTPROOF · REQUIREMENT-GROUNDED RELEASE AUDITING <span>LOCAL DEMO · NOT PRODUCTION ASSURANCE</span></footer>
      </main>
    </div>
  );
}

function Evidence({ data }) {
  return <div className="evidence"><small>RESPONSE EVIDENCE</small><pre>{JSON.stringify(data || {}, null, 2)}</pre></div>;
}

function ResultRows({ rows }) {
  if (!rows.length) return <p className="muted">No scenarios match this filter.</p>;
  return <div className="rows">{rows.map(item => (
    <div className="row" key={`${item.requirement_id}-${item.test_name}`}>
      <div><code>{item.requirement_id}</code>{item.test_name}</div>
      <span className={`pill ${statusClass(item.status)}`}>{item.status}</span>
    </div>
  ))}</div>;
}

function ReqList({ report }) {
  return report.requirements.map(requirement => {
    const linked = report.results.filter(item => item.requirement_id === requirement.requirement_id);
    const failures = linked.filter(item => item.status === 'FAIL').length;
    const unsupported = linked.filter(item => item.status === 'UNSUPPORTED').length;
    const executed = linked.length - unsupported;
    const state = !executed ? 'UNVERIFIED' : unsupported ? 'PARTIALLY VERIFIED' : 'FULLY VERIFIED';
    const stateClass = !executed ? 'amber' : unsupported ? 'amber' : failures ? 'red' : 'green';
    return <article className="requirement" key={requirement.requirement_id}>
      <div className="reqtop"><code>{requirement.requirement_id}</code><span className={`risk ${requirement.risk}`}>{requirement.risk.toUpperCase()} RISK</span></div>
      <p>{requirement.statement}</p>
      <div className="reqmeta">{linked.length} linked scenarios <span className={stateClass}>{state}{failures ? ` · ${failures} failed` : ''}</span></div>
      <div className="linked">{linked.map(item => (
        <div className="row" key={`${item.requirement_id}-${item.test_name}`}>
          <span>{item.test_name}</span><span className={`pill ${statusClass(item.status)}`}>{item.status}</span>
        </div>
      ))}</div>
    </article>;
  });
}
