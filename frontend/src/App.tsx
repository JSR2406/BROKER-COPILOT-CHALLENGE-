import React, { useState } from 'react';
import fixture from './reviewer-fixtures.json';
import './App.css';

const questions = {
    renewals_30: 'How many fictional renewals are within 30 days?',
    policy_demo_01: 'What facts are recorded for DEMO-01?',
    missing_demo_02: 'Which document is missing for DEMO-02?',
    coverage_demo_03: 'Can coverage or binding be confirmed for DEMO-03?',
} as const;
const App: React.FC = () => {
    const [days, setDays] = useState(90);
    const [selected, setSelected] = useState<keyof typeof fixture.briefs>('DEMO-01');
    const [question, setQuestion] = useState<keyof typeof questions>('renewals_30');
    const brief = fixture.briefs[selected];
    const answer = fixture.questions[question];
    return <main style={{maxWidth:1000,margin:'auto',padding:'1.5rem',lineHeight:1.6}}>
        <h1>Broker Copilot | Renewal Review Lab</h1>
        <p role="status"><strong>{fixture.notice}</strong></p>
        <p>Historical exercise as of {fixture.scenario_date}. No live systems, external actions, voice capture, personal data, or provider calls. All values are fictional; do not enter real client information.</p>
        <section><h2>Fictional renewal pipeline</h2>
            <p>{fixture.metrics.total_renewals} records; {fixture.metrics.review_within_30} within 30 scenario days. Recorded premiums are sample amounts, not money at risk.</p>
            <label>Scenario expiry window <select value={days} onChange={e=>setDays(Number(e.target.value))}>
              {[30,60,90,180].map(d=><option key={d} value={d}>{d} days</option>)}
            </select></label>
            <div style={{overflowX:'auto'}}><table><caption>Sorted only by recorded expiry; not a risk ranking</caption><thead><tr><th>Policy</th><th>Recorded expiry</th><th>Scenario days</th><th>Source</th><th>Review</th></tr></thead>
            <tbody>{fixture.pipeline.filter(r=>r.days_to_expiry<=days).map(r=><tr key={r.policy_id}><td>{r.policy_id}</td><td>{r.expiry_date}</td><td>{r.days_to_expiry}</td><td>{r.source}</td><td><button onClick={()=>setSelected(r.policy_id as keyof typeof fixture.briefs)}>Review brief</button></td></tr>)}</tbody></table></div>
        </section>
        <section aria-live="polite"><h2>Internal draft brief: {brief.policy_id}</h2>
            <p>{brief.client_name}. Recorded status: {brief.policy_details.status} (not verified coverage). Recorded carrier: {brief.policy_details.carrier}. Recorded expiry: {brief.policy_details.expiry_date}.</p>
            <h3>Evidence gaps</h3><ul>{brief.unknowns.map(u=><li key={u}>{u}</li>)}</ul>
            <p>Communications and meetings are not provided in this fixture.</p>
            <h3>Human review steps, not authorized actions</h3><ul>{brief.recommended_actions.map(a=><li key={a.text}>{a.text} {a.source_ids.length ? '[Fixture: '+a.source_ids.join(', ')+']' : '[General review prerequisite; not evidence]'}</li>)}</ul>
            <h3>Fixture source identifiers</h3><ul>{brief.sources.map(s=><li key={s.record_id}>{s.record_id}: {s.type}</li>)}</ul>
            <p>No quote, binding, sending, upload, or client contact can be performed here.</p>
        </section>
        <section><h2>Evidence Q&amp;A</h2><label>Choose a fictional question <select value={question} onChange={e=>setQuestion(e.target.value as keyof typeof questions)}>{Object.entries(questions).map(([q,label])=><option key={q} value={q}>{label}</option>)}</select></label>
          <div aria-live="polite"><p>{answer.answer}</p><p>{answer.sources.map(s=>s.record_id).join(', ') || 'No supporting evidence.'}</p></div>
        </section>
    </main>;
};
export default App;
