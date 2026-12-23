import axios from 'axios';

const api = axios.create({ baseURL: '/api', timeout: 10000 });

export const getAttendees = async () => (await api.get('/admin/attendees')).data;
export const getCheckInLogs = async () => (await api.get('/admin/logs')).data;
export const addAttendee = formData => api.post('/admin/add_attendee', formData, { timeout: 60000 });

export async function deleteAttendeeApi(id) {
    const { data } = await api.delete(`/admin/attendee/${id}`);
    if (data.status !== 'success') throw new Error(data.message);
    return data;
}
