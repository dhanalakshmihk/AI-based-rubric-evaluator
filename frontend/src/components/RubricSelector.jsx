export default function RubricSelector({ rubrics, selectedRubricId, onChange }) {
  return (
    <div style={{ marginTop: 16 }}>
      <label style={{ display: 'block', marginBottom: 8, color: '#9aa0ab' }}>
        Rubric
      </label>
      <select value={selectedRubricId || ''} onChange={(e) => onChange(e.target.value)}>
        <option value="" disabled>Select a rubric...</option>
        {rubrics.map((r) => (
          <option key={r.id} value={r.id}>{r.title}</option>
        ))}
      </select>
    </div>
  )
}