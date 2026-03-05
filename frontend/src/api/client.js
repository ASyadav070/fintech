import axios from 'axios';

const client = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    withCredentials: true,
    headers: { 'Content-Type': 'application/json' },
});

client.interceptors.response.use(
    (response) => response,
    (error) => {
        const message = error.response?.data?.error ?? 'An unexpected error occurred.';
        const code = error.response?.data?.code ?? 'UNKNOWN_ERROR';
        return Promise.reject({ message, code, status: error.response?.status });
    }
);

export default client;
