import { useRef, useState } from 'react'

export default function FileUpload({ onFileSelected, selectedFile }) {
  const inputRef = useRef(null)
  const [dragOver, setDragOver] = useState(false)

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    if (e.dataTransfer.files.length > 0) {
      onFileSelected(e.dataTransfer.files[0])
    }
  }

  return (
    <div
      className={`dropzone ${dragOver ? 'dragover' : ''}`}
      onClick={() => inputRef.current.click()}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".txt,.py,.java,.c,.cpp,.png,.jpg,.jpeg"
        style={{ display: 'none' }}
        onChange={(e) => e.target.files[0] && onFileSelected(e.target.files[0])}
      />
      {selectedFile ? (
        <p>Selected: <strong>{selectedFile.name}</strong> (click to change)</p>
      ) : (
        <p>Drag & drop a file here, or click to browse.</p>
      )}
    </div>
  )
}