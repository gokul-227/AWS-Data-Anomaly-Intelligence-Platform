import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || '/api'
const api = axios.create({ baseURL: API_BASE, timeout: 60000 })

api.interceptors.request.use(async (config) => {
  try {
    const { fetchAuthSession } = await import('aws-amplify/auth');
    const session = await fetchAuthSession();
    const token = session.tokens?.idToken?.toString();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  } catch (err) {
    // No session or not authenticated
  }
  return config;
});

// Datasets
export const uploadDataset = async (file) => {
  const fd = new FormData(); fd.append('file', file)
  return (await api.post('/datasets/upload', fd, { headers: { 'Content-Type': 'multipart/form-data' } })).data
}
export const listDatasets = async () => (await api.get('/datasets/')).data
export const getDataset = async (id) => (await api.get(`/datasets/${id}`)).data
export const getProfile = async (id) => (await api.get(`/datasets/${id}/profile`)).data
export const deleteDataset = async (id) => (await api.delete(`/datasets/${id}`)).data

// Analysis
export const detectAnomalies = async (datasetId, method = 'isolation_forest', sensitivity = 0.05) =>
  (await api.post('/analysis/detect', { dataset_id: datasetId, method, sensitivity })).data
export const getAnalysisHistory = async (datasetId = null) =>
  (await api.get(`/analysis/history${datasetId ? `?dataset_id=${datasetId}` : ''}`)).data
export const getAnalysis = async (id) => (await api.get(`/analysis/${id}`)).data

// Monitoring
export const createMonitor = async (config) => (await api.post('/monitoring/create', config)).data
export const listMonitors = async () => (await api.get('/monitoring/')).data
export const toggleMonitor = async (id) => (await api.put(`/monitoring/${id}/toggle`)).data
export const deleteMonitor = async (id) => (await api.delete(`/monitoring/${id}`)).data

// Health
export const healthCheck = async () => (await api.get('/health')).data
export default api
