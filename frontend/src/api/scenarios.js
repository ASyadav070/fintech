import client from './client';

export const getScenarios = async () => {
    const { data } = await client.get('/scenarios/');
    return data;
};

export const getScenario = async (id) => {
    const { data } = await client.get(`/scenarios/${id}/`);
    return data;
};

export const deleteScenario = async (id) => {
    const { data } = await client.delete(`/scenarios/${id}/`);
    return data;
};
