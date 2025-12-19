import api from './api';

export const analyticsService = {
    async analyzeCompany(companyId) {
        const response = await api.post(`/analytics/analyze/${companyId}`);
        return response.data;
    },

    async getScores(companyId) {
        const response = await api.get(`/analytics/scores/${companyId}`);
        return response.data;
    },

    async getScoreHistory(companyId, limit = 10) {
        const response = await api.get(`/analytics/scores/${companyId}/history?limit=${limit}`);
        return response.data;
    },

    async getTrends(companyId, days = 90) {
        const response = await api.get(`/analytics/trends/${companyId}?days=${days}`);
        return response.data;
    },

    async compareCompanies(companyIds) {
        const idsParam = companyIds.join(',');
        const response = await api.get(`/analytics/compare?company_ids=${idsParam}`);
        return response.data;
    },

    async getInsights(companyId) {
        const response = await api.get(`/analytics/insights/${companyId}`);
        return response.data;
    },
};
