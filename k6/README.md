# k6 Benchmark Suites

`k6` 스크립트는 테스트 목적별로 나눈다.

- `common/`
  - 공통 URL/env/scenario/request 유틸
- `cpu/`
  - 순수 계산 성능 비교
- `service/`
  - DB I/O + business logic end-to-end 비교

## CPU

FastAPI 단독:

```bash
k6 run k6/cpu/fastapi-single.js
k6 run k6/cpu/fastapi-modes.js
```

WebFlux 교차 비교:

```bash
k6 run k6/cpu/cross-compare.js
k6 run k6/cpu/cross-compare-sequential.js
```

## Service

FastAPI 단독:

```bash
k6 run k6/service/fastapi-modes.js
```

WebFlux 교차 비교:

```bash
k6 run k6/service/cross-compare.js
k6 run k6/service/cross-compare-sequential.js
```

## Sequential Cross Compare

`cross-compare-sequential.js`는 비교군을 겹치지 않게 순차 실행한다.

- 각 비교군은 기존 `cross-compare.js`와 같은 `K6_VUS`, `K6_DURATION`으로 측정
- 시나리오 내부 요청 간 sleep은 `K6_SLEEP_SECONDS`
- 비교군 사이 대기 시간은 `K6_SCENARIO_GAP` 기본 `5s`
- 시나리오 종료 후 대기 시간은 `K6_GRACEFUL_STOP` 기본 `30s`
- `cross-compare.js`와 `cross-compare-sequential.js`는 `setup()`에서 동일 `N`으로 4개 CPU endpoint를 한 번씩 호출하고 `count` 동일성을 먼저 검증
