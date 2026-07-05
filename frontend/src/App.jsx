import { useState, useEffect } from 'react'
import FileUpload from './components/FileUpload.jsx'
import RubricSelector from './components/RubricSelector.jsx'
import ResultsDashboard from './components/ResultsDashboard.jsx'
import './App.css'

const API_BASE = 'http://localhost:8000'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [rubrics, setRubrics] = useState([])
  const [selectedRubricId, setSelectedRubricId] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/rubrics`)
      .then((res) => res.json())
      .then((data) => {
        setRubrics(data.rubrics)
        if (data.rubrics.length > 0) setSelectedRubricId(data.rubrics[0].id)
      })
  }, [])

  const handleEvaluate = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('file', selectedFile)
    formData.append('rubric_id', selectedRubricId)

    try {
      const res = await fetch(`${API_BASE}/evaluate`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const errBody = await res.json()
        throw new Error(errBody.detail || 'Evaluation failed')
      }
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <h1>Intelligent Rubrics-Based Evaluator</h1>
      <p>Upload a flowchart image or pseudocode file to get an automated evaluation.</p>

      {error && <p style={{ color: '#ff8f9c' }}>{error}</p>}

      <FileUpload onFileSelected={setSelectedFile} selectedFile={selectedFile} />
      <RubricSelector
        rubrics={rubrics}
        selectedRubricId={selectedRubricId}
        onChange={setSelectedRubricId}
      />

      <button
        className="primary"
        disabled={!selectedFile || !selectedRubricId || loading}
        onClick={handleEvaluate}
      >
        {loading ? 'Evaluating...' : 'Evaluate Submission'}
      </button>

      {result && <ResultsDashboard result={result} />}
    </div>
  )
}

export default App