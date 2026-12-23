const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public code: string,
    public details?: Record<string, unknown>
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function fetchApi<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new ApiError(
      data.error?.message || 'An error occurred',
      response.status,
      data.error?.code || 'UNKNOWN_ERROR',
      data.error?.details
    );
  }

  return data.data ?? data;
}

export const api = {
  get: <T>(endpoint: string) => fetchApi<T>(endpoint, { method: 'GET' }),
  post: <T>(endpoint: string, body: unknown) =>
    fetchApi<T>(endpoint, { method: 'POST', body: JSON.stringify(body) }),
  patch: <T>(endpoint: string, body: unknown) =>
    fetchApi<T>(endpoint, { method: 'PATCH', body: JSON.stringify(body) }),
  delete: <T>(endpoint: string) => fetchApi<T>(endpoint, { method: 'DELETE' }),
};

export const progressApi = {
  dashboard: () => api.get('/progress/dashboard'),
  stats: () => api.get('/progress/stats'),
  mastery: () => api.get('/progress/mastery'),
  subjectMastery: (subjectCode: string) =>
    api.get(`/progress/mastery/${subjectCode}`),
  activity: (days?: number) =>
    api.get(`/progress/activity?days=${days ?? 30}`),
  mistakes: (resolved?: boolean) =>
    api.get(`/progress/mistakes${resolved !== undefined ? `?resolved=${resolved}` : ''}`),
  resolveMistake: (mistakeId: string) =>
    api.post(`/progress/mistakes/${mistakeId}/resolve`, {}),
};

export const practiceApi = {
  session: (body: unknown) => api.post('/practice/session', body),
  attempt: (body: unknown) => api.post('/practice/attempt', body),
  getAttempt: (attemptId: string) => api.get(`/practice/attempts/${attemptId}`),
};

export const examinationApi = {
  create: (body: unknown) => api.post('/examinations', body),
  list: (status?: string) =>
    api.get(`/examinations${status ? `?status=${status}` : ''}`),
  get: (examId: string) => api.get(`/examinations/${examId}`),
  start: (examId: string) => api.post(`/examinations/${examId}/start`, {}),
  submit: (examId: string, answers: unknown[]) =>
    api.post(`/examinations/${examId}/submit`, { answers }),
};

export { ApiError };