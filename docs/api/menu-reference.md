# 메뉴 참조 데이터

취향 입력 화면은 공개 조회로 선택지를 구성하고 저장할 때 선택한 ID를 전달합니다. 여기서 속성은 취향 선택 단위이고 제한 재료는 사용자가 피하려는 재료입니다. 특정 재료를 **포함**하는 메뉴를 검색할 때는 [메뉴 카탈로그](./menu-catalog.md)를 사용합니다.

| 조회 | 선택·정렬 규칙 |
| --- | --- |
| `GET /api/v1/attribute-categories` | 활성 속성만 반환합니다. `categoryTypes`를 반복해서 요청하면 선택한 유형을 모아 반환하고 생략하면 전체 유형을 조회합니다. 유형, `sortOrder`, ID 순입니다. |
| `GET /api/v1/restriction-ingredients` | 활성 재료만 반환합니다. 이름 부분 검색 `query`와 알레르기 유발 여부 `allergen`을 함께 보내면 모두 충족해야 합니다. `sortOrder`, ID 순입니다. |

허용되는 유형은 BE의 `CategoryType`과 OpenAPI 정의에서 확인합니다. 지원하지 않는 유형이나 파싱할 수 없는 필터 값은 `COMMON_INVALID_QUERY_PARAMETER`로 거절합니다.

## 관리자 변경

ADMIN 목록은 활성·비활성 항목을 모두 포함하며 공개 목록과 같은 순서로 보여줍니다. 새 항목은 활성 상태로 생성합니다.

| 항목 | 고유 키 | 수정 가능한 값 |
| --- | --- | --- |
| 속성 | `categoryType + code` | 이름, 표시 순서, 활성 여부 |
| 재료 | `code` | 이름, 알레르기 유발 여부, 표시 순서, 활성 여부 |

수정 시 생략한 필드와 고유 키는 유지합니다. 삭제 요청은 항목을 비활성화하고 이미 비활성인 항목에도 같은 상태를 반환합니다. 비활성 항목은 공개 선택지에서 제외하며 `isActive=true` 수정으로 재활성화할 수 있습니다.

구체적인 요청·응답과 오류 코드는 `/docs/openapi`의 메뉴 관리 작업을 확인합니다. 조회와 변경의 근거는 BE의 `MenuReferenceServiceImpl`, `MenuAdminReferenceServiceImpl`과 해당 통합 테스트입니다.
