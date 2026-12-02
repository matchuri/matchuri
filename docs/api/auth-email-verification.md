# 이메일 인증과 계정 복구

이메일 인증은 자체 회원가입, 로그인 ID 찾기, 비밀번호 재설정에 사용합니다. 각 목적의 인증은 독립적입니다. 이메일이 없는 레거시 자체 계정과 소셜 계정은 이 복구 흐름의 대상에서 제외됩니다.

| 단계 | 요청 | 소비자가 알아야 할 동작 |
| --- | --- | --- |
| 발송 | `POST /api/v1/auth/email` | `email`과 `purpose`로 요청합니다. `RESET_PASSWORD`는 `loginId`도 필요합니다. 수락 응답은 `accepted`, `resendAvailableAfterSeconds`를 반환합니다. |
| 코드 확인 | `POST /api/v1/auth/email/confirm` | 동일 대상과 목적의 최신 대기 코드를 확인합니다. 성공 시 한 번만 내려주는 `emailVerificationToken`과 유효 시간을 다음 단계에 사용합니다. |
| ID 찾기 | `POST /api/v1/auth/recovery/login-id` | `FIND_LOGIN_ID`용 미사용 토큰을 소비하고 인증한 이메일의 활성 자체 회원 로그인 ID 한 개를 반환합니다. |
| 비밀번호 재설정 | `POST /api/v1/auth/recovery/password` | `RESET_PASSWORD`용 토큰과 계정이 일치하면 비밀번호를 변경하고 토큰을 사용 처리합니다. 모든 기존 Refresh Token을 폐기하고 응답 쿠키를 만료시키며 자동 로그인하지 않습니다. |

## 발송 수락과 실제 발송

`SIGNUP`에서 기존 자체 계정 이메일이면 가입자가 입력을 수정할 수 있도록 `MEMBER_DUPLICATE_EMAIL`을 반환합니다. 복구 목적에서는 이메일 또는 로그인 ID와 이메일이 일치하는 활성 자체 계정이 없어도 요청 수락 형식은 동일합니다. 재발송 대기 중에는 새 메일을 보내지 않고 남은 시간을 반환합니다. 실제로 새 코드를 발급하면 같은 대상·목적의 이전 대기 코드를 만료시킵니다. 메일 발송 장애는 `AUTH_EMAIL_SEND_FAILED`로 처리합니다.

## 확인과 사용

서버는 만료, 오답, 허용 횟수 소진, 재사용을 거부합니다. 코드 확인 실패는 `AUTH_EMAIL_VERIFICATION_FAILED`이며 발송·확인 응답에는 코드 원문이나 내부 레코드 ID를 담지 않습니다. 확인 후의 verification token은 DB에서 해시·만료·사용 상태로 검증하는 일회성 랜덤 값입니다. `SIGNUP`용은 [자체 회원가입](./member-local-signup.md)에서 소비합니다. 다른 목적의 토큰으로 대체할 수 없습니다.

요청 필드와 응답 형식은 `EmailController`, `AccountRecoveryController`와 OpenAPI에서 확인합니다. 유효 시간·시도 제한·복구 후 세션 폐기의 이유는 [이메일 인증과 계정 복구 결정](../decisions/email-verification-and-account-recovery.md)에 있습니다.
