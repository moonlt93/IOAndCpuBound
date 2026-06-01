# FastAPI CPU-Bound Benchmark

FastAPI와 Uvicorn에서 CPU-bound 작업이 어떤 실행 모델에서 병목이 되는지 재현하는 실험용 프로젝트다. 소수 개수 세기만 수행하며 DB, Redis, 외부 API 같은 I/O는 포함하지 않는다.

## Endpoints

- `GET /health`
- `GET /cpu/single?n=3000000`
- `GET /cpu/async-blocking?n=3000000`
- `GET /cpu/threadpool?n=3000000`
- `GET /cpu/process?n=3000000&chunks=8`
- `GET /service/sync?startMonth=1&endMonth=4`
- `GET /service/async?startMonth=1&endMonth=4`
- `GET /service/stream?startMonth=1&endMonth=4`

모든 CPU 응답은 아래 필드를 포함한다.

- `mode`
- `n`
- `chunks`
- `workers`
- `count`
- `elapsedMs`
- `pid`

`/service/*` 응답은 `mode`, `result`, `elapsedMs`를 반환한다. `/service/stream`은 `START`, backend 완료 이벤트, `DONE`을 SSE로 전송한다.

## Run

```bash
cd fastapi-side
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --workers 1 --port 8000
```

worker 수 비교:

```bash
uvicorn app.main:app --workers 4 --port 8000
```

## k6

CPU benchmark:

```bash
k6 run k6/cpu/fastapi-single.js
k6 run k6/cpu/fastapi-modes.js
```

CPU cross compare:

```bash
k6 run k6/cpu/cross-compare.js
```

Service benchmark:

```bash
k6 run k6/service/fastapi-modes.js
```

End-to-end cross compare:

```bash
k6 run k6/service/cross-compare.js
```

파라미터 예시:

```bash
N=3000000 CHUNKS=8 K6_VUS=10 K6_DURATION=30s k6 run k6/cpu/fastapi-modes.js
FASTAPI_BASE_URL=http://localhost:8000 WEBFLUX_BASE_URL=http://localhost:8080 N=3000000 k6 run k6/cpu/cross-compare.js
FASTAPI_BASE_URL=http://localhost:8000 WEBFLUX_BASE_URL=http://localhost:8080 START_MONTH=1 END_MONTH=4 K6_VUS=10 k6 run k6/service/cross-compare.js
```

기본 포트:

- FastAPI: `http://localhost:8000`
- WebFlux: `http://localhost:8080`

상세한 검증 시나리오는 [docs/benchmark-scenarios.md](/Users/jinsu/IdeaProjects/i_oAndCpuBound/fastapi-side/docs/benchmark-scenarios.md:1)에 정리했다.
스크립트 구조는 [k6/README.md](/Users/jinsu/IdeaProjects/i_oAndCpuBound/k6/README.md:1)에 정리했다.

## What To Look For

- `/service/async`는 MySQL, Redis, PostgreSQL I/O를 병렬로 수행하는 비교군이다.
- `process`는 내부 process 병렬화로 처리량이나 p95 지연시간이 개선되는지 보는 비교군이다.
- `uvicorn --workers 4`는 요청 레벨 병렬성 증가 효과를 보여주는 별도 축이다.
- `/service/sync`, `/service/async`, `/service/stream`은 `webflux-side /benchmark/*`와 맞춰 end-to-end service benchmark를 구성하기 위한 경로다.
