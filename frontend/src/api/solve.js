import client from './client';

export const postSolve = async (payload) => {
    const { data } = await client.post('/solve/', payload);
    return data;
};
