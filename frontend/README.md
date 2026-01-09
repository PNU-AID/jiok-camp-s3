# Frontend - AI Game Contest

## 개요
React + Vite + TypeScript로 구축된 프론트엔드입니다.

## 기술 스택
- React 18
- TypeScript
- Vite (빌드 도구)
- React Router (라우팅)

## 실행 방법

### 1. 의존성 설치

```bash
npm install
# react-router-dom이 없다면:
npm install react-router-dom
```

### 2. 개발 서버 실행

```bash
npm run dev
```

브라우저에서 http://localhost:5173 또는 http://127.0.0.1:5173 접속

### 3. 로그인

- 사용자명: `admin`
- 비밀번호: `admin`

### 3. 프로덕션 빌드

```bash
npm run build
```

빌드 결과는 `dist/` 폴더에 생성됩니다.

### 4. 프로덕션 미리보기

```bash
npm run preview
```

## 페이지 구조

- `/login` - 로그인
- `/dashboard` - 대시보드 (메인)
- `/me` - 마이페이지
- `/submissions` - 제출 기록
- `/leaderboard` - 리더보드
- `/replay/:gameId` - 리플레이 뷰어
- `/docs/:slug` - 문서

## API 연동

`src/api/client.ts`에서 API baseURL을 설정합니다.
기본값은 `http://localhost:8000`이며, Vite 프록시를 통해 CORS 문제를 해결합니다.

## 환경 변수

`.env` 파일 생성 (선택):

```
VITE_API_BASE_URL=http://localhost:8000
```

## 개발 가이드

### 새 페이지 추가
1. `src/pages/` 폴더에 페이지 컴포넌트 생성
2. `src/app/router.tsx`에 라우트 추가

### 새 API 추가
1. `src/api/` 폴더에 API 함수 작성
2. `client.ts`의 `apiCall` 함수 사용

## TODO
- [ ] 실제 인증 구현 (JWT 토큰 저장/관리)
- [ ] 리플레이 뷰어 완성 (캔버스 렌더링)
- [ ] 스타일 개선 (Tailwind CSS 적용 고려)
- [ ] 에러 처리 강화
- [ ] 로딩 상태 관리
- [ ] 반응형 디자인

