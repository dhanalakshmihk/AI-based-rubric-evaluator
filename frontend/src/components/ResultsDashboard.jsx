export default function ResultsDashboard({ result }) {
  const percentage = Math.round((result.overall_score / result.overall_max) * 100)

  return (
    <div className="card">
      <div className="score-header">
        <span className="big">{percentage}%</span>
        <span>({result.overall_score} / {result.overall_max})</span>
      </div>

      <p style={{ color: '#b0b5c0' }}>{result.summary_feedback}</p>

      <h3>Breakdown</h3>
      {result.criterion_scores.map((cs) => (
        <div className="criterion" key={cs.criterion_id}>
          <div className="criterion-top">
            <span>{cs.criterion_name}</span>
            <span>{cs.score} / {cs.max_score}</span>
          </div>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(cs.score / cs.max_score) * 100}%` }}></div>
          </div>
          <div className="criterion-justification">{cs.justification}</div>
        </div>
      ))}

      <h3>Strengths</h3>
      <ul>
        {result.strengths.map((s, i) => <li key={i}>{s}</li>)}
      </ul>

      <h3>Improvements</h3>
      <ul>
        {result.improvements.map((s, i) => <li key={i}>{s}</li>)}
      </ul>
    </div>
  )
}