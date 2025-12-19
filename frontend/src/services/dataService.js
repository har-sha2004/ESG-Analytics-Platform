import api from './api';

export const dataService = {
    async uploadPDF(companyId, title, file) {
        const formData = new FormData();
        formData.append('company_id', companyId);
        formData.append('title', title);
        formData.append('file', file);

        const response = await api.post('/data/upload-pdf', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    async getDocuments(companyId) {
        const response = await api.get(`/data/documents/${companyId}`);
        return response.data;
    },

    async getDocumentDetail(documentId) {
        const response = await api.get(`/data/documents/detail/${documentId}`);
        return response.data;
    },
};
