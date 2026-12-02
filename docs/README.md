# Matchuri 개발 문서

현재 구현과 함께 유지하는 제품·개발 기준입니다. 질문에 해당하는 곳에서 시작합니다.

| 찾는 내용 | 진입점 |
| --- | --- |
| 메뉴 결정 우선순위, 그룹 투표, 신규 사용자 흐름 | [제품 기준](./product/index.md) |
| 화면·API 소비, Next.js 구현 | [프론트엔드](./frontend/index.md) |
| 백엔드 책임 분리, 구현·테스트 기준 | [백엔드](./backend/index.md) |
| 특정 API의 권한·상태·소비 방식 | [도메인별 API](./api/index.md) |
| 엔티티 매핑, 보존·만료·삭제 판단 | [데이터 모델](./data/index.md) |
| 설계의 이유와 재검토 조건 | [설계 결정](./decisions/index.md) |

API 형식은 OpenAPI, DB 구조는 JPA 매핑에서 확인합니다. 동작이 바뀌면 권한·상태 전이·보존처럼 구조에서 알기 어려운 의미를 소유 문서에 갱신합니다.

반복 절차는 repo-local Skill, 기계적 검증은 스크립트·테스트가 담당합니다. 사람용 소개는 GitHub Wiki, 상세 내부 기능명세는 독립 산출물 저장소, 운영 기록과 실행 계획은 개발 워크스페이스 밖의 비공개 공간에서 관리합니다. [문서 배치 결정](./decisions/documentation-source-of-truth.md)
