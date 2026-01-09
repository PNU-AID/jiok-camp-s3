/**
 * API 클라이언트 (세션 쿠키 기반)
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
}

export async function apiCall<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options?.headers,
  }
  
  const response = await fetch(url, {
    ...options,
    headers,
    credentials: 'include',  // 쿠키 전송 필수 (세션 인증)
  })
  
  if (!response.ok) {
    // 401 에러 시 로그인 페이지로 리다이렉트
    if (response.status === 401) {
      // 로그인 페이지가 아닌 경우에만 리다이렉트
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login'
      }
    }
    throw new Error(`API Error: ${response.status} ${response.statusText}`)
  }
  
  return response.json()
}

export async function apiUpload(
  endpoint: string,
  file: File
): Promise<any> {
  const url = `${API_BASE_URL}${endpoint}`
  
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await fetch(url, {
    method: 'POST',
    body: formData,
    credentials: 'include',  // 쿠키 전송 필수 (세션 인증)
  })
  
  if (!response.ok) {
    if (response.status === 401) {
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login'
      }
    }
    throw new Error(`Upload Error: ${response.status} ${response.statusText}`)
  }
  
  return response.json()
}

