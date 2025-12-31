import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const getHeaders = () => {
  const token = localStorage.getItem('manifest_token');
  return {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json'
  };
};

// Auth
export const googleAuth = (credential) => axios.post(`${API}/auth/google`, { credential });
export const getMe = () => axios.get(`${API}/auth/me`, { headers: getHeaders() });

// Users
export const getUsers = (params) => axios.get(`${API}/users`, { headers: getHeaders(), params });
export const createUser = (data) => axios.post(`${API}/users`, data, { headers: getHeaders() });
export const updateUser = (id, data) => axios.put(`${API}/users/${id}`, data, { headers: getHeaders() });

// Federations
export const getFederations = () => axios.get(`${API}/federations`, { headers: getHeaders() });
export const createFederation = (data) => axios.post(`${API}/federations`, data, { headers: getHeaders() });
export const updateFederation = (id, data) => axios.put(`${API}/federations/${id}`, data, { headers: getHeaders() });

// RBOs
export const getRBOs = (params) => axios.get(`${API}/rbos`, { headers: getHeaders(), params });
export const createRBO = (data) => axios.post(`${API}/rbos`, data, { headers: getHeaders() });
export const updateRBO = (id, data) => axios.put(`${API}/rbos/${id}`, data, { headers: getHeaders() });

// RBUs
export const getRBUs = (params) => axios.get(`${API}/rbus`, { headers: getHeaders(), params });
export const createRBU = (data) => axios.post(`${API}/rbus`, data, { headers: getHeaders() });

// Project Sites
export const getProjectSites = (params) => axios.get(`${API}/project-sites`, { headers: getHeaders(), params });
export const createProjectSite = (data) => axios.post(`${API}/project-sites`, data, { headers: getHeaders() });

// Advance Requests
export const getAdvanceRequests = (params) => axios.get(`${API}/advance-requests`, { headers: getHeaders(), params });
export const createAdvanceRequest = (data) => axios.post(`${API}/advance-requests`, data, { headers: getHeaders() });
export const updateAdvanceRequest = (id, data) => axios.put(`${API}/advance-requests/${id}`, data, { headers: getHeaders() });
export const submitAdvanceRequest = (id) => axios.post(`${API}/advance-requests/${id}/submit`, {}, { headers: getHeaders() });
export const approveAdvanceRequest = (id, data) => axios.post(`${API}/advance-requests/${id}/approve`, data, { headers: getHeaders() });
export const payAdvanceRequest = (id, data) => axios.post(`${API}/advance-requests/${id}/pay`, data, { headers: getHeaders() });

// Final Claims
export const getFinalClaims = (params) => axios.get(`${API}/final-claims`, { headers: getHeaders(), params });
export const createFinalClaim = (data) => axios.post(`${API}/final-claims`, data, { headers: getHeaders() });
export const submitFinalClaim = (id) => axios.post(`${API}/final-claims/${id}/submit`, {}, { headers: getHeaders() });
export const verifyFinalClaim = (id, data) => axios.post(`${API}/final-claims/${id}/verify`, data, { headers: getHeaders() });
export const approveFinalClaim = (id, data) => axios.post(`${API}/final-claims/${id}/approve`, data, { headers: getHeaders() });
export const payFinalClaim = (id, data) => axios.post(`${API}/final-claims/${id}/pay`, data, { headers: getHeaders() });

// Photos
export const uploadPhoto = (formData) => axios.post(`${API}/photos/upload`, formData, { 
  headers: { ...getHeaders(), 'Content-Type': 'multipart/form-data' } 
});
export const getClaimPhotos = (claimId) => axios.get(`${API}/photos/${claimId}`, { headers: getHeaders() });

// AI
export const extractDocument = (formData) => axios.post(`${API}/ai/extract-document`, formData, {
  headers: { ...getHeaders(), 'Content-Type': 'multipart/form-data' }
});
export const analyzeTeam = (data) => axios.post(`${API}/ai/analyze-team`, data, { headers: getHeaders() });

// Dashboard
export const getDashboardStats = () => axios.get(`${API}/dashboard/stats`, { headers: getHeaders() });
export const getChartData = (params) => axios.get(`${API}/dashboard/chart-data`, { headers: getHeaders(), params });
