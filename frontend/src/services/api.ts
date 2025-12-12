import axios, { AxiosInstance } from 'axios';
import {
    PipelineResponse,
    BriefResponse,
    QAResponse,
    AnalyticsSummary,
    QARequestPayload
} from './types';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
    baseURL: API_URL,
    timeout: 90000, // 90 seconds - increased for Gemini API brief generation
    headers: {
        'Content-Type': 'application/json',
    },
});

class ApiService {
    private client: AxiosInstance;

    constructor() {
        this.client = apiClient;

        // Request interceptor
        this.client.interceptors.request.use(
            (config) => {
                console.log(`🌐 API Request: ${config.method?.toUpperCase()} ${config.url}`);
                return config;
            },
            (error) => {
                return Promise.reject(error);
            }
        );

        // Response interceptor
        this.client.interceptors.response.use(
            (response) => {
                console.log(`✓ API Response: ${response.status} ${response.config.url}`);
                return response;
            },
            (error) => {
                console.error(`✗ API Error: ${error.message}`);
                return Promise.reject(error);
            }
        );
    }

    // Health check
    async healthCheck() {
        const response = await this.client.get('/health');
        return response.data;
    }

    // Pipeline endpoints
    async getPipeline(days: number = 90, status?: string): Promise<PipelineResponse> {
        const params: any = { days };
        if (status) params.status = status;

        const response = await this.client.get('/api/pipeline', { params });
        return response.data;
    }

    async explainPriority(policyId: string) {
        const response = await this.client.get(`/api/pipeline/priority/${policyId}`);
        return response.data;
    }

    // Brief endpoints
    async generateBrief(policyId: string): Promise<BriefResponse> {
        const response = await this.client.post(`/api/brief/${policyId}`);
        return response.data;
    }

    // QA endpoints
    async askQuestion(question: string): Promise<{ success: boolean; data: QAResponse }> {
        const payload: QARequestPayload = { question };
        const response = await this.client.post('/api/qa', payload);
        return response.data;
    }

    // Analytics endpoints
    async getAnalyticsSummary(): Promise<{ success: boolean; metrics: AnalyticsSummary }> {
        const response = await this.client.get('/api/analytics/summary');
        return response.data;
    }
}

export const api = new ApiService();
export default api;
