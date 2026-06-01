# CPU-Bound Benchmark Scenarios

Kotlin WebFlux와 FastAPI를 비교할 때는 "무엇이 빨랐는가"보다 "왜 그 결과가 나왔는가"를 분리해서 봐야 한다. 아래 시나리오는 순수 계산 성능, 이벤트 루프 차단, 병렬화 방식, 과분할 비용을 각각 따로 검증하도록 구성했다.

## Metrics

모든 시나리오에서 아래 항목을 같이 본다.

- `avg`: 평균 응답시간
- `p95`: 꼬리 지연시간
- `http_reqs`: 총 처리량
- `http_req_failed`: 오류율
- 응답 본문의 `elapsedMs`: 서버 내부 계산 시간

## Scenario 1. Single Request Baseline

목적:

- 순수 계산 성능 기준선 확보
- 프레임워크보다 언어/런타임 영향이 큰지 확인

대상:

- FastAPI `GET /cpu/single`
- WebFlux `GET /cpu/single`

실행:

```bash
k6 run k6/cpu/fastapi-single.js
```

권장 입력:

- `N=3000000`
- `vus=1`
- `duration=20s`

해석 포인트:

- FastAPI와 Kotlin 모두 "병렬화 없는 단일 계산" 기준선으로 사용
- 여기서는 coroutine/async 차이보다 언어 실행 비용 차이가 더 잘 드러남

## Scenario 2. FastAPI Internal Mode Comparison

목적:

- CPU-bound에서 `async`가 계산을 빠르게 만들지 않는다는 점 확인
- `threadpool`과 `process`의 차이 확인

대상:

- FastAPI `single`
- FastAPI `async-blocking`
- FastAPI `threadpool`
- FastAPI `process`

실행:

```bash
k6 run k6/cpu/fastapi-modes.js
```

권장 입력:

- `BASE_URL=http://localhost:8000`
- `N=3000000`
- `CHUNKS=8`
- `K6_VUS=10`
- `K6_DURATION=30s`

기대 결과:

- `async-blocking`이 동시 요청에서 가장 빠르게 악화
- `threadpool`은 CPU-bound 개선이 제한적
- `process`가 가장 설득력 있는 개선 후보

## Scenario 3. Kotlin vs FastAPI Cross Comparison

목적:

- JVM coroutine 기반 처리와 Python process 기반 처리의 차이 비교
- "Coroutine은 CPU 작업을 빠르게 만든다"가 아니라 "제어와 분할에 유리하다"는 점을 검증

대상:

- WebFlux `single`
- WebFlux `limited`
- FastAPI `async-blocking`
- FastAPI `process`

실행:

```bash
k6 run k6/cpu/cross-compare.js
k6 run k6/cpu/cross-compare-sequential.js
```

권장 입력:

- `FASTAPI_BASE_URL=http://localhost:8000`
- `WEBFLUX_BASE_URL=http://localhost:8080`
- `N=3000000`
- `FASTAPI_CHUNKS=8`
- `WEBFLUX_CHUNKS=16`

기대 결과:

- WebFlux `limited`가 WebFlux `single`보다 항상 빠르다고 단정하면 안 됨
- chunk가 너무 많으면 coroutine/process 모두 오버헤드가 증가
- FastAPI는 `process`가 아니면 CPU-bound 대응이 제한적
- `cross-compare-sequential.js`로 재측정하면 교차 I/O 경쟁 없이 각 비교군 단독 수치를 볼 수 있음
- 두 `cross-compare` 스크립트는 `setup()` 단계에서 동일 `N`으로 각 endpoint를 1회 호출해 `count`가 모두 같은지 먼저 검증

## Scenario 4. Chunk Sweep

목적:

- 병렬화는 많을수록 좋은 것이 아니라는 점 확인
- 최적 chunk 수가 어디쯤인지 찾기

대상:

- FastAPI `process`
- WebFlux `limited`

실행 예시:

```bash
FASTAPI_CHUNKS=1 k6 run k6/cpu/cross-compare.js
FASTAPI_CHUNKS=2 k6 run k6/cpu/cross-compare.js
FASTAPI_CHUNKS=4 k6 run k6/cpu/cross-compare.js
FASTAPI_CHUNKS=8 k6 run k6/cpu/cross-compare.js
FASTAPI_CHUNKS=16 k6 run k6/cpu/cross-compare.js
```

권장 해석:

- `1, 2, 4, 8, 16, 32` 순으로 비교
- CPU 코어 수 근처에서 가장 좋은 결과가 나올 가능성이 큼
- 그 이상은 context switching과 aggregation 비용으로 악화될 수 있음

## Scenario 5. Uvicorn Worker Sweep

목적:

- 요청 레벨 병렬성과 요청 내부 병렬화를 분리해서 보기

비교:

- `uvicorn --workers 1`
- `uvicorn --workers 4`

실행 절차:

1. `workers=1`로 `k6/cpu/fastapi-modes.js` 실행
2. `workers=4`로 동일 스크립트 재실행
3. 같은 `N`, `CHUNKS`, `K6_VUS`, `K6_DURATION` 유지

해석 포인트:

- `workers` 증가는 요청 레벨 병렬성 증가
- `process` 엔드포인트는 요청 내부 병렬화도 포함
- 둘을 섞어서 "FastAPI가 빨라졌다"라고 단순 해석하면 안 됨

## Recommended Order

1. `k6/cpu/fastapi-single.js`로 기준선 확인
2. `k6/cpu/fastapi-modes.js`로 FastAPI 내부 비교
3. `k6/cpu/cross-compare.js`로 Kotlin vs FastAPI 비교
4. `CHUNKS`와 `uvicorn --workers`를 바꿔가며 민감도 확인
