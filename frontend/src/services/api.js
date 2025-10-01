import axios from 'axios';
import cfg from './config';
const api = axios.create({ baseURL: cfg.apiBase, timeout:12000 });
api.interceptors.request.use((config)=>{ const token = localStorage.getItem('synapse_token'); if(token){ config.headers = config.headers || {}; config.headers.Authorization = `Bearer ${token}` } return config });
export default api;
