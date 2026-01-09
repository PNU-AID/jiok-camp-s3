/**
 * 인증 관리 (세션 쿠키 기반)
 * 쿠키는 브라우저가 자동으로 관리하므로 별도 토큰 저장 불필요
 */

import { getMe } from '../api/auth'

// 세션 쿠키 방식에서는 토큰을 직접 관리하지 않음
// 브라우저가 HttpOnly 쿠키를 자동으로 처리

export async function isAuthenticated(): Promise<boolean> {
  try {
    await getMe()
    return true
  } catch {
    return false
  }
}

export async function getCurrentUser() {
  try {
    return await getMe()
  } catch {
    return null
  }
}

// 세션 쿠키 방식에서는 불필요한 함수들 (호환성 유지용)
export function getAuthToken(): string | null {
  return null  // 쿠키는 JS로 접근 불가 (HttpOnly)
}

export function setAuthToken(_token: string): void {
  // No-op: 쿠키는 서버가 설정
}

export function clearAuthToken(): void {
  // No-op: 로그아웃 API 호출로 처리
}

