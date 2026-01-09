import { apiCall } from './client'

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  success: boolean
  token: string
  user: {
    id: number
    username: string
    email: string
  }
}

export async function login(data: LoginRequest): Promise<LoginResponse> {
  return apiCall<LoginResponse>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function logout(): Promise<void> {
  await apiCall('/api/auth/logout', {
    method: 'POST',
  })
}

export async function getMe() {
  return apiCall('/api/auth/me')
}

