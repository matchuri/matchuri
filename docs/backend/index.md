# 백엔드

기능 변경은 관련 유스케이스·호출자·테스트에서 시작합니다. 범위와 테스트 선택은 `app/backend/AGENTS.md`를 따릅니다.

| 판단할 내용 | 참고 문서 |
| --- | --- |
| 서비스 책임, DTO, 의존 방향 | [구현 가이드](./guide.md). 모듈 경계·이벤트 시점은 [아키텍처](./architecture.md) |
| API 계약과 소비 의미 | [도메인별 API](../api/index.md) |
| 엔티티 매핑과 보존·삭제 조건 | [데이터 모델](../data/index.md) |
| 추천 점수·순위 또는 시드 검증 | [점수 계약](./recommendation-scoring.md) · [메뉴 시드 커버리지](./menu-seed-coverage.md) |
| 인증·인가 또는 배포·복구 변경 | 해당 위험의 [보안 기준](./security.md) 또는 [신뢰성 기준](./reliability.md) |
| 종합 품질 평가·후속 우선순위 | [품질 평가 기준](./quality-score.md) |
