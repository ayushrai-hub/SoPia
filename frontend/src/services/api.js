import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const uploadCase = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  return api.post('/cases/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export const processCase = async (caseId) => {
  return api.post(`/cases/${caseId}/process`)
}

export const getReport = async (caseId) => {
  return api.get(`/cases/${caseId}/report`)
}

export const getAuditLog = async (caseId) => {
  return api.get(`/cases/${caseId}/audit-log`)
}

export const getSOPSteps = async () => {
  return api.get('/sop-steps')
}

export default api