import client from './client';

export const login = async (creds) => {
    const { data } = await client.post('/auth/login/', creds);
    return data;
};

export const logout = async () => {
    const { data } = await client.post('/auth/logout/');
    return data;
};

export const getCurrentUser = async () => {
    const { data } = await client.get('/auth/me/');
    return data;
};
