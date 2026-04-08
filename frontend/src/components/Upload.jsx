import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload as UploadIcon, File, AlertCircle, CheckCircle, Loader } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { uploadCase, processCase } from './services/api'

const Upload = ({ onCaseCreated, currentCase }) => {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [processing, setProcessing] = useState(false)
  const [error, setError] = useState(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const navigate = useNavigate()

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0]
      if (selectedFile.size > 50 * 1024 * 1024) {
        setError('File size exceeds 50MB limit')
        return
      }
      setFile(selectedFile)
      setError(null)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt']
    },
    maxFiles: 1
  })

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError(null)

    try {
      const response = await uploadCase(file)
      onCaseCreated(response.data)
      setUploading(false)

      // Auto-start processing
      setProcessing(true)
      await processCase(response.data.case_id)
      setProcessing(false)

      // Navigate to report
      navigate(`/report/${response.data.case_id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed')
      setUploading(false)
      setProcessing(false)
    }
  }

  return (
    <div className="upload-container">
      <div className="upload-card">
        <h2>Upload FIR Case File</h2>
        <p className="upload-instructions">
          Upload PDF or text file containing the FIR case details.
          System accepts Hindi, Hinglish, or English documents.
        </p>

        <div 
          {...getRootProps()} 
          className={`dropzone ${isDragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}
        >
          <input {...getInputProps()} />

          {file ? (
            <div className="file-preview">
              <File size={48} className="file-icon" />
              <div className="file-info">
                <p className="file-name">{file.name}</p>
                <p className="file-size">{(file.size / 1024).toFixed(1)} KB</p>
              </div>
              <CheckCircle className="success-icon" size={24} />
            </div>
          ) : (
            <div className="dropzone-content">
              <UploadIcon size={48} className="upload-icon" />
              <p className="dropzone-text">
                {isDragActive 
                  ? 'Drop the file here...' 
                  : 'Drag & drop FIR file here, or click to select'}
              </p>
              <p className="dropzone-hint">Supports: PDF, TXT (Max 50MB)</p>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">
            <AlertCircle size={20} />
            <span>{error}</span>
          </div>
        )}

        {file && !uploading && !processing && (
          <button 
            className="btn-primary"
            onClick={handleUpload}
          >
            Start Audit
          </button>
        )}

        {(uploading || processing) && (
          <div className="processing-status">
            <Loader className="spinner" size={24} />
            <span>
              {uploading ? 'Uploading document...' : 'Processing audit pipeline...'}
            </span>
            <div className="pipeline-stages">
              <div className={`stage ${uploading ? 'active' : 'completed'}`}>
                1. Document Upload
              </div>
              <div className={`stage ${processing ? 'active' : uploading ? 'pending' : 'completed'}`}>
                2. Text Extraction
              </div>
              <div className={`stage ${processing ? 'active' : 'pending'}`}>
                3. Semantic Matching
              </div>
              <div className="stage pending">4. Rule-Based Scoring</div>
              <div className="stage pending">5. Report Generation</div>
            </div>
          </div>
        )}
      </div>

      <div className="info-panel">
        <h3>Audit Pipeline</h3>
        <div className="pipeline-info">
          <div className="info-step">
            <span className="step-num">1</span>
            <div>
              <h4>Constrained Extraction</h4>
              <p>LLM extracts verbatim text only. No paraphrasing allowed.</p>
            </div>
          </div>
          <div className="info-step">
            <span className="step-num">2</span>
            <div>
              <h4>Semantic Matching</h4>
              <p>Multilingual embeddings match text to SOP steps.</p>
            </div>
          </div>
          <div className="info-step">
            <span className="step-num">3</span>
            <div>
              <h4>Rule-Based Scoring</h4>
              <p>Deterministic thresholds. No AI decisions.</p>
            </div>
          </div>
          <div className="info-step">
            <span className="step-num">4</span>
            <div>
              <h4>Immutable Audit Log</h4>
              <p>Every decision traceable with source evidence.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Upload