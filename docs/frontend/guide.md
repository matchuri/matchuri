# 프론트엔드 구현 가이드

Next.js 16·TypeScript 앱입니다. 화면 변경은 `app/frontend/src/app/`의 라우트와 해당 feature에서 시작합니다. API 연결은 그 feature의 client·DTO·mapper와 [도메인 계약](../api/index.md)을 대조합니다. 레이어 의존 방향과 검증은 `app/frontend/AGENTS.md`를 따릅니다.

## 로컬 로그인과 CAPTCHA

`src/app/login/layout.tsx`가 로그인 라우트에 Google reCAPTCHA v3 provider를 구성합니다. `src/features/auth/application/hooks/useLogin.ts`는 `next-recaptcha-v3` 훅과 `src/features/auth/infrastructure/recaptcha/executeLoginCaptcha.ts`로 `login` 액션의 토큰을 받아 로그인 요청의 `captchaToken`으로 전달합니다. FE에는 공개 site key만 주입합니다.

로그인 성공 후 서버의 `data.onboarding.nextStep`으로 다음 화면을 정합니다. OAuth2 로그인은 로컬 로그인 CAPTCHA와 별도 흐름입니다. [인증 세션](../api/auth-session.md) · [온보딩](../product/specs/new-user-onboarding.md)
