export interface PolicyRecord {
    policy_id: string;
    client_name: string;
    expiry_date: string;
    premium: number;
    status: string;
    carrier: string;
    policy_type: string;
    priority_score?: number;
    email_count?: number;
    source: string;
}

export interface Brief {
    policy_id: string;
    client_name: string;
    policy_details: {
        carrier: string;
        policy_type: string;
        premium: number;
        expiry_date: string;
        status: string;
    };
    recent_communications: Array<{
        date: string;
        subject: string;
        snippet: string;
        source: string;
    }>;
    upcoming_meetings: Array<{
        date: string;
        title: string;
        attendees: string[];
        source: string;
    }>;
    recommended_actions: string[];
    sources: Array<{
        system: string;
        record_id?: string;
        type: string;
    }>;
    generated_at: string;
}

export interface QAResponse {
    question: string;
    answer: string;
    confidence: number;
    sources: Array<{
        system: string;
        type: string;
        record_count?: number;
    }>;
    timestamp: string;
}

export interface AnalyticsSummary {
    total_renewals: number;
    high_priority_count: number;
    total_premium_at_risk: number;
    next_30_days: number;
    next_60_days: number;
    next_90_days: number;
}

export interface PipelineResponse {
    success: boolean;
    count: number;
    renewals: PolicyRecord[];
    timestamp: string;
}

export interface BriefResponse {
    success: boolean;
    brief: Brief;
    generation_time: string;
}

export interface QARequestPayload {
    question: string;
}

export interface ApiResponse<T> {
    success: boolean;
    data?: T;
    error?: string;
}
