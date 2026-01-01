import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const getConfig = () => {
  return {
    headers: {
      'Content-Type': 'application/json'
    },
    withCredentials: true  // Use cookies for authentication
  };
};

// Auth
export const googleAuth = (credential) => axios.post(`${API}/auth/google`, { credential }, getConfig());
export const getMe = () => axios.get(`${API}/auth/me`, getConfig());

// Users
export const getUsers = (params) => axios.get(`${API}/users`, { ...getConfig(), params });
export const createUser = (data) => axios.post(`${API}/users`, data, getConfig());
export const updateUser = (id, data) => axios.put(`${API}/users/${id}`, data, getConfig());

// Federations
export const getFederations = () => axios.get(`${API}/federations`, getConfig());
export const createFederation = (data) => axios.post(`${API}/federations`, data, getConfig());
export const updateFederation = (id, data) => axios.put(`${API}/federations/${id}`, data, getConfig());

// RBOs
export const getRBOs = (params) => axios.get(`${API}/rbos`, { ...getConfig(), params });
export const createRBO = (data) => axios.post(`${API}/rbos`, data, getConfig());
export const updateRBO = (id, data) => axios.put(`${API}/rbos/${id}`, data, getConfig());

// RBUs
export const getRBUs = (params) => axios.get(`${API}/rbus`, { ...getConfig(), params });
export const createRBU = (data) => axios.post(`${API}/rbus`, data, getConfig());

// Project Sites
export const getProjectSites = (params) => axios.get(`${API}/project-sites`, { ...getConfig(), params });
export const createProjectSite = (data) => axios.post(`${API}/project-sites`, data, getConfig());

// Advance Requests
export const getAdvanceRequests = (params) => axios.get(`${API}/advance-requests`, { ...getConfig(), params });
export const createAdvanceRequest = (data) => axios.post(`${API}/advance-requests`, data, getConfig());
export const updateAdvanceRequest = (id, data) => axios.put(`${API}/advance-requests/${id}`, data, getConfig());
export const submitAdvanceRequest = (id) => axios.post(`${API}/advance-requests/${id}/submit`, {}, getConfig());
export const approveAdvanceRequest = (id, data) => axios.post(`${API}/advance-requests/${id}/approve`, data, getConfig());
export const payAdvanceRequest = (id, data) => axios.post(`${API}/advance-requests/${id}/pay`, data, getConfig());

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
