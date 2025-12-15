// frontend/lib/axios.ts
import axios from 'axios';

const axiosClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  withCredentials: true, // اختياري في حال تستخدم CSRF أو Cookies
  headers: {
    'Content-Type': 'application/json',
  },
});

export default axiosClient;

