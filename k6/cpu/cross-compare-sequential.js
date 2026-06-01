import { check, sleep } from 'k6';
import { Trend } from 'k6/metrics';
import {
    buildSequentialConstantVuScenarios,
    buildUrl,
    getNumberEnv,
    getStringEnv,
    requestAndCheck,
    summaryTrendStats,
} from '../common/benchmark-common.js';

const FASTAPI_BASE_URL = getStringEnv('FASTAPI_BASE_URL', 'http://localhost:8000');
const WEBFLUX_BASE_URL = getStringEnv('WEBFLUX_BASE_URL', 'http://localhost:8080');
const N = getNumberEnv('N', 3000000);
const FASTAPI_CHUNKS = getNumberEnv('FASTAPI_CHUNKS', 8);
const WEBFLUX_CHUNKS = getNumberEnv('WEBFLUX_CHUNKS', 16);
const VUS = getNumberEnv('K6_VUS', 10);
const SLEEP_SECONDS = getNumberEnv('K6_SLEEP_SECONDS', 1);
const DURATION = getStringEnv('K6_DURATION', '30s');
const SCENARIO_GAP = getStringEnv('K6_SCENARIO_GAP', '5s');
const GRACEFUL_STOP = getStringEnv('K6_GRACEFUL_STOP', '30s');

const webfluxSingleDuration = new Trend('webflux_single_duration');
const webfluxLimitedDuration = new Trend('webflux_limited_duration');
const fastapiAsyncBlockingDuration = new Trend('fastapi_async_blocking_duration');
const fastapiProcessDuration = new Trend('fastapi_process_duration');

const CROSS_CONFIG = {
    webfluxSingle: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/cpu/single',
        trend: webfluxSingleDuration,
        query: () => ({ n: N }),
        tags: {
            suite: 'cpu-cross-sequential',
            app: 'webflux',
            mode: 'single',
        },
    },
    webfluxLimited: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/cpu/limited',
        trend: webfluxLimitedDuration,
        query: () => ({ n: N, chunks: WEBFLUX_CHUNKS }),
        tags: {
            suite: 'cpu-cross-sequential',
            app: 'webflux',
            mode: 'limited',
        },
    },
    fastapiAsyncBlocking: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/cpu/async-blocking',
        trend: fastapiAsyncBlockingDuration,
        query: () => ({ n: N }),
        tags: {
            suite: 'cpu-cross-sequential',
            app: 'fastapi',
            mode: 'async-blocking',
        },
    },
    fastapiProcess: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/cpu/process',
        trend: fastapiProcessDuration,
        query: () => ({ n: N, chunks: FASTAPI_CHUNKS }),
        tags: {
            suite: 'cpu-cross-sequential',
            app: 'fastapi',
            mode: 'process',
        },
    },
};

export const options = {
    scenarios: buildSequentialConstantVuScenarios(
        [
            {
                name: 'webflux_single_test',
                exec: 'webfluxSingleTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.webfluxSingle.tags,
            },
            {
                name: 'webflux_limited_test',
                exec: 'webfluxLimitedTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.webfluxLimited.tags,
            },
            {
                name: 'fastapi_async_blocking_test',
                exec: 'fastapiAsyncBlockingTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.fastapiAsyncBlocking.tags,
            },
            {
                name: 'fastapi_process_test',
                exec: 'fastapiProcessTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.fastapiProcess.tags,
            },
        ],
        {
            gapDuration: SCENARIO_GAP,
            gracefulStop: GRACEFUL_STOP,
        }
    ),
    summaryTrendStats,
};

function fetchCount(name, label) {
    const config = CROSS_CONFIG[name];
    const url = buildUrl(config.baseUrl, config.path, config.query());
    const response = requestAndCheck(url, `${label} setup`, {
        extraChecks: {
            [`${label} setup echoes n`]: (res) => Number(res.json('n')) === N,
            [`${label} setup returns count`]: (res) => Number(res.json('count')) > 0,
        },
    });

    return Number(response.json('count'));
}

export function setup() {
    const counts = {
        webfluxSingle: fetchCount('webfluxSingle', 'webflux single'),
        webfluxLimited: fetchCount('webfluxLimited', 'webflux limited'),
        fastapiAsyncBlocking: fetchCount('fastapiAsyncBlocking', 'fastapi async-blocking'),
        fastapiProcess: fetchCount('fastapiProcess', 'fastapi process'),
    };
    const uniqueCounts = new Set(Object.values(counts));

    const isConsistent = check(counts, {
        'cross-compare sequential setup counts are identical': () => uniqueCounts.size === 1,
    });

    if (!isConsistent) {
        throw new Error(`Cross-compare sequential count mismatch: ${JSON.stringify(counts)}`);
    }

    return counts;
}

function runComparison(name, label) {
    const config = CROSS_CONFIG[name];
    const url = buildUrl(config.baseUrl, config.path, config.query());
    const response = requestAndCheck(url, label, {
        extraChecks: {
            [`${label} returns count`]: (res) => Number(res.json('count')) > 0,
            [`${label} returns elapsedMs`]: (res) => Number(res.json('elapsedMs')) >= 0,
        },
    });

    config.trend.add(response.timings.duration);
    sleep(SLEEP_SECONDS);
}

export function webfluxSingleTest() {
    runComparison('webfluxSingle', 'webflux single');
}

export function webfluxLimitedTest() {
    runComparison('webfluxLimited', 'webflux limited');
}

export function fastapiAsyncBlockingTest() {
    runComparison('fastapiAsyncBlocking', 'fastapi async-blocking');
}

export function fastapiProcessTest() {
    runComparison('fastapiProcess', 'fastapi process');
}
