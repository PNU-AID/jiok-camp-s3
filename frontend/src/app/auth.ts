/**
 * 인증 관리 (스텁)
 * TODO: 실제 JWT 토큰 관리 구현
 */

export function isAuthenticated(): boolean {
  // TODO: 실제 토큰 검증
  const token = localStorage.getItem('auth_token')
  return !!token
}

export function getAuthToken(): string | null {
  return localStorage.getItem('auth_token')
}

export function setAuthToken(token: string): void {
  localStorage.setItem('auth_token', token)
}

export function clearAuthToken(): void {
  localStorage.removeItem('auth_token')
}

export function getCurrentUser() {
  // TODO: 실제 사용자 정보 가져오기
  return {
    id: 1,
    username: 'user1',
    email: 'user1@example.com',
  }
}

