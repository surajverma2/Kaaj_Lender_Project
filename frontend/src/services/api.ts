import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Applications API
export const applicationsApi = {
    list: (params?: { skip?: number; limit?: number; status_filter?: string; search?: string }) =>
        api.get('/applications', { params }),

    get: (id: number) =>
        api.get(`/applications/${id}`),

    create: (data: any) =>
        api.post('/applications', data),

    update: (id: number, data: any) =>
        api.put(`/applications/${id}`, data),

    delete: (id: number) =>
        api.delete(`/applications/${id}`),
}

// Lenders API
export const lendersApi = {
    list: (params?: { skip?: number; limit?: number; active_only?: boolean }) =>
        api.get('/lenders', { params }),

    get: (id: number) =>
        api.get(`/lenders/${id}`),

    create: (data: any) =>
        api.post('/lenders', data),

    update: (id: number, data: any) =>
        api.put(`/lenders/${id}`, data),

    delete: (id: number) =>
        api.delete(`/lenders/${id}`),

    // Programs
    listPrograms: (lenderId: number) =>
        api.get(`/lenders/${lenderId}/programs`),

    getProgram: (programId: number) =>
        api.get(`/lenders/programs/${programId}`),

    createProgram: (lenderId: number, data: any) =>
        api.post(`/lenders/${lenderId}/programs`, data),

    updateProgram: (programId: number, data: any) =>
        api.put(`/lenders/programs/${programId}`, data),

    deleteProgram: (programId: number) =>
        api.delete(`/lenders/programs/${programId}`),

    // Rules
    listRules: (programId: number) =>
        api.get(`/lenders/programs/${programId}/rules`),

    createRule: (programId: number, data: any) =>
        api.post(`/lenders/programs/${programId}/rules`, data),

    updateRule: (ruleId: number, data: any) =>
        api.put(`/lenders/rules/${ruleId}`, data),

    deleteRule: (ruleId: number) =>
        api.delete(`/lenders/rules/${ruleId}`),
}

// Underwriting API
export const underwritingApi = {
    start: (loanRequestId: number) =>
        api.post('/underwriting/start', { loan_request_id: loanRequestId }),

    getRunStatus: (runId: number) =>
        api.get(`/underwriting/runs/${runId}`),

    getResults: (runId: number) =>
        api.get(`/underwriting/runs/${runId}/results`),

    getLatestRun: (applicationId: number) =>
        api.get(`/underwriting/applications/${applicationId}/latest`),
}
