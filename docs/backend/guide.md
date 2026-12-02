# 백엔드 구현 가이드

Spring Boot 4·Java 21·Gradle·Spring Data JPA·MySQL 단일 모듈에서 유스케이스 하나씩 구현하고 검증합니다. 변경할 코드에서 시작해 아래의 관련 경계만 확인합니다.

## 패키지 구조

패키지 루트는 `src/main/java/matchuri/backend`입니다.

| 위치 | 소유하는 책임 |
| --- | --- |
| `api/<domain>` | Controller의 HTTP 매핑·인증 경계·입력 검증, request/response DTO, Mapper, OpenAPI 인터페이스 |
| `domain/<domain>` | 유스케이스와 트랜잭션, 서비스 입출력 계약, 재사용 정책·조회, 엔티티·저장소, 도메인 오류 |
| `global` | 공통 응답, `exception`의 HTTP 예외 처리, 설정(`config`), 인증 필터(`security`), 공통 트랜잭션 지원 |
| `infra` | 인증 외부 연동(`auth`), 저장소 연동(`storage`), 초기 데이터(`seed`) 등 기술 구현 |

도메인 규칙은 소유 도메인에 둡니다. 필요한 패키지만 만들고, 빈 패키지를 추적해야 할 때만 `.gitkeep`를 사용한 뒤 클래스가 생기면 제거합니다. `package-info.java`는 설명이나 어노테이션이 필요한 패키지에 둡니다. 과거 `application` 구조는 수정하는 도메인부터 점진적으로 옮깁니다.

기존 `application` 패키지에 새 파일을 추가하는 일은 피하고, 마지막 구현을 옮기면 빈 디렉터리도 정리합니다.

## 서비스·지원 컴포넌트·저장소

- `service`는 API·다른 도메인이 호출하는 유스케이스, 권한과 상태 전이, 쓰기 트랜잭션을 소유합니다. 서비스 진입점은 기본적으로 인터페이스로 유지합니다. 공개 메서드·저장소·helper가 늘어나면 변경 이유가 같은 기능별로 분리합니다. 인터페이스와 구현을 나누면 `service`와 `service/impl`을 사용할 수 있습니다.
- `support`는 반복 조회·검증·계산·결과 조립을 맡습니다. 두 유스케이스 이상에서 같은 책임이 반복되거나 다른 경계에서 재사용할 근거와 독립 테스트 가치가 있을 때 분리를 검토합니다. 단일 API 검증은 구현 가까이에 둘 수 있습니다. 조회는 Reader·Finder·Loader, 검증은 Validator, 계산·해석은 Calculator·Resolver, 규칙은 Policy처럼 도메인 의미로 이름 짓습니다.
- `entity`는 JPA 매핑·상태를 소유합니다. 감사 컬럼에는 `BaseEntity`·`CreatedAtEntity`를 사용합니다. 제약·인덱스·enum 저장 방식은 엔티티 매핑과 [데이터 모델 검사](../data/index.md)에서 확인합니다.
- `repository`는 기본 `JpaRepository`로 시작합니다. 복잡한 동적 조건, 유스케이스 전용 조회, 쿼리 조립이 생기면 Custom Repository를 검토합니다. `exception`은 해당 도메인의 ErrorCode와 예외를 소유해 서비스와 호출자가 같은 실패 의미를 사용하게 합니다.
- `MemberService`·`MemberAgreementService`는 서비스 인터페이스의 예이고 `MemberReader`·`RequiredAgreementRevisionResolver`는 단일 구현 지원 컴포넌트의 예입니다. 구현 변동이나 테스트 이점이 작은 지원 클래스는 concrete class로 둡니다. Command별 Handler나 저장소 수만 감추는 Facade를 도입할 필요는 없습니다.

## 의존 방향과 트랜잭션

Controller → 서비스 → 지원 컴포넌트·저장소·엔티티 순으로 호출합니다. 서비스와 support는 소유 도메인의 오류를 공유하고, auth·security 같은 다른 경계는 필요한 서비스나 support를 사용할 수 있습니다. `support → service`, `entity → repository`, 도메인에서 HTTP·Swagger 타입 참조, API 응답에 엔티티 직접 노출은 피합니다.

쓰기의 `@Transactional`은 서비스에 둡니다. 단순 조회는 `readOnly = true`를 우선하고, 조회 중 만료 등 상태를 변경하는 흐름은 실제 쓰기와 롤백 의미를 먼저 확인합니다. support는 호출자의 경계를 따르며 독립 배치처럼 경계가 분명할 때만 자체 트랜잭션을 엽니다. 원자적으로 끝나야 하는 업무는 같은 트랜잭션에 참여하고 실시간 전송은 `AFTER_COMMIT`으로 처리합니다. [커밋·실패와 SSE](./architecture.md#업무-완료와-실시간-이벤트)

## DTO 규칙

| 타입 | 소유자와 의미 |
| --- | --- |
| Request | `api/<domain>/dto/request`, HTTP 입력과 Bean Validation |
| Response | `api/<domain>/dto/response`, 런타임 `data` payload |
| 문서용 DTO | `api/<domain>/dto/docs`, Swagger의 envelope schema·예시 |
| Command / Query / Result | 유스케이스 소유 도메인의 `command`, `query`, `result`. 각각 상태 변경 입력, 조회 조건, 호출자에게 제공할 결과 |
| Row | 저장소 내부 projection. 의미가 같으면 Result로 직접 projection 가능 |

서비스 계약에는 공개할 값·ID·부재 표현·오류 조건·완료 범위를 담습니다. `*Query`는 입력 모델, `*QueryService`는 공개 조회 서비스입니다. 입력이 없거나 단일 ID로 충분하면 Command나 Query를 생략하고 반환값이 없으면 빈 Result를 만들지 않습니다. 필드 모양이 같아도 의미와 변경 이유가 다르면 타입을 분리합니다. Mapper는 입출력 변환에만 쓰고 조회·정책·여러 도메인의 결과 조립은 서비스에서 담당합니다. 엔티티를 공유하는 기존 계약은 접점부터 줄입니다.

HTTP 입력 검증 어노테이션은 Request에 둡니다. 다른 도메인에는 서비스의 공개 계약만 전달하고, 내부 helper의 입출력과 JPA 영속 관계는 소유 도메인에 둡니다.

## API·설정·예외

- 상태 변경 API는 정상 흐름, 중복 호출, 권한 부족, 상태 충돌을 구분합니다. 공통 응답 `success/data/error`, 인증 필요 여부, 실제 제약·오류를 OpenAPI에 표시합니다. 연동을 먼저 열어야 하는 mock은 명시적 응답 factory와 Swagger 표시를 사용합니다. [OpenAPI 결정](../decisions/api-docs-strategy.md) · [Mock 전환 기준](../decisions/mock-api-contract-first.md)
- 외부 설정의 기본값은 공통·프로필별 YAML에 두고 `@ConfigurationProperties`는 구조를 표현합니다. 주입값으로 덮어쓰고 필수값 누락은 기동 시 검증합니다. Java와 YAML에 중복 기본값을 두거나 개발용 민감값을 운영 기본값으로 전파하지 않습니다.
- 예외는 도메인 prefix와 공통 envelope를 사용합니다. 잘못된 요청은 4xx, 서버 실패는 5xx로 구분하고 응답에서 내부 클래스명·SQL·스택트레이스를 제외합니다.

## 시드와 검증

기준 데이터는 비테스트 환경에서 누락분만 생성하고, 로컬 샘플·메뉴 이미지와 운영 데이터를 분리합니다. 자연 키, 재기동 시 비덮어쓰기, 프리셋 자산의 조건은 [시드 설계](../decisions/seed-data-strategy.md)에 있습니다. [추천 후보 커버리지](./menu-seed-coverage.md)는 메뉴·태그 변경 때 확인합니다.

테스트 선택과 명령은 `app/backend/AGENTS.md`를 따릅니다. 상태 전이·도메인 규칙은 인접 단위 테스트, HTTP·Security·DB 제약은 관련 통합·저장소 테스트로 검증합니다. 새 API는 정상과 대표 실패 흐름을 확인하고, 마지막 동작 변경 후 전체 `./gradlew test --quiet`를 성공시킵니다. Swagger/OpenAPI 산출물 자체의 전용 테스트는 작성하지 않습니다.
