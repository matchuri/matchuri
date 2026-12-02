# SSE 프론트 연동

준비·투표·확정은 HTTP API로 요청합니다. 서버는 관련 회원에게 SSE로 변경을 알리고 화면은 필요한 값을 반영하거나 REST로 최신 상태를 조회합니다. 현재 요구가 단방향 알림이므로 SSE를 선택했습니다. 양방향 메시징·접속 상태 추적·다중 인스턴스가 필요해지면 전송 방식을 재검토합니다. [서버 이벤트·전송 계약](./realtime.md)

## 화면이 여는 연결

| 연결 | 진입점 | 수명과 오류 처리 |
| --- | --- | --- |
| 개인 | `MyRealtimeEventsInitializer.tsx` → `useMyRealtimeEvents.ts` → `myRealtimeClient.ts` | 로그인·온보딩 완료 후 공통 영역에서 연결합니다. 오류는 기록하고 네트워크 재연결은 polyfill에 맡깁니다. |
| 그룹 | 그룹 상세·준비·투표 화면 → `useGroupRealtimeEvents.ts` → `groupRealtimeClient.ts` | 활성 그룹 멤버의 화면에서 연결합니다. 오류를 Sentry·로그에 기록하고 연결을 닫습니다. 재진입·새로고침 또는 effect 재실행 시 새로 연결합니다. |
| 수동 테스트 | 로그인 후 `/realtime-lab` → `useRealtimeEventStream.ts` → `realtimeSseClient.ts` | 화면에서 직접 연결·종료하고 이벤트와 오류 메시지를 확인합니다. 오류 후에는 수동으로 다시 연결합니다. |

서비스 client는 FE의 `src/infrastructure/sse/`에 있습니다. 개인 hook과 초기화 컴포넌트는 `src/features/realtime/`, 그룹 hook은 `src/features/group/` 아래에 있습니다. 두 client는 `EventSourcePolyfill`로 Bearer 헤더를 전달하고 60초 heartbeat 제한을 둡니다. 서버 기본 heartbeat는 30초, 연결 제한은 30분입니다. hook은 해제 시 연결을 닫으며 token·groupId·callback 등 해당 effect의 의존성이 달라지면 새로 연결합니다.

## 이벤트별 화면 처리

| 이벤트 | 현재 화면 반응 |
| --- | --- |
| `REALTIME_CONNECTED`, `GROUP_INVITE_CREATED` | 개인 연결과 초대 수신 시 초대 목록·존재 여부를 다시 조회합니다. 그룹 연결 완료는 로그만 기록합니다. |
| `GROUP_MEMBER_JOINED`, `GROUP_MEMBER_LEFT` | 그룹 상세·목록이나 추천 상태를 다시 조회해 참여자와 투표 분모를 반영합니다. |
| `GROUP_DELETED` | 삭제 직전 활성 멤버에게 전달됩니다. 그룹 상세는 `/group`으로 이동하며 준비·투표 화면에는 이 callback이 없습니다. |
| `GROUP_RECOMMENDATION_STARTED` | 그룹 상세를 다시 조회하고 다른 멤버가 시작한 세션의 준비 화면으로 이동합니다. |
| `GROUP_RECOMMENDATION_READINESS_UPDATED`, `GROUP_RECOMMENDATION_OPENED` | 준비 진행률을 반영하고 후보가 열리면 투표 화면으로 전환합니다. |
| `GROUP_RECOMMENDATION_VOTE_UPDATED` | 후보별 득표 수는 공개하지 않습니다. 투표 화면은 진행률을 반영한 뒤 세션 상세·그룹 상세를 다시 조회합니다. |
| `GROUP_RECOMMENDATION_VOTE_COMPLETED` | 그룹장 개인 hook이 수신·기록합니다. 공통 초기화 컴포넌트에는 화면 갱신 callback이 없습니다. 전원 투표 후에도 그룹장이 HTTP API로 최종 확정합니다. |
| `GROUP_RECOMMENDATION_FINALIZED` | 투표 화면을 최종 결과 상태로 전환하고 그룹 상세를 다시 조회합니다. |

## 단절 후 상태 복구

서버는 단일 인스턴스의 메모리에 연결을 유지합니다. 이벤트 저장, 오프라인 재전송, `Last-Event-ID` 재생은 제공하지 않습니다. 개인 스트림의 초대 상태는 재연결 후 REST 조회로 복구할 수 있습니다. 그룹에서 놓친 변경은 다음 화면 진입이나 이벤트 처리로 REST 조회가 실행될 때 반영됩니다.

서비스 hook에는 SSE 전용 401 token 갱신·재시도 처리가 없습니다. 다른 인증 처리에서 token을 바꾸면 hook이 새 연결을 엽니다. 등록한 이벤트만 처리하며 서비스 handler의 JSON 파싱 오류에 대한 공통 복구는 없습니다. 일부 화면은 `eventId` 집합으로 중복 처리를 방지합니다.

## 수동 테스트 범위

`/realtime-lab`은 `fetch`와 `ReadableStream`으로 응답 성공·body 유무를 확인하고, 청크 사이의 frame을 이어서 `id`, `event`, 여러 줄 `data`를 해석합니다. heartbeat 주석은 건너뛰며 잘못된 JSON은 오류 callback으로 전달합니다. `AbortController`로 종료합니다. 이 client는 Content-Type 검증, 자동 재연결, token 갱신, 이벤트 재전송을 수행하지 않습니다.

## 향후 검토

그룹 스트림의 제한된 재시도·재연결 직후 REST 조회와 인증 오류의 재시도 중단 조건은 후속 개선안입니다.
