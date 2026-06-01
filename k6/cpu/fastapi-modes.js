import { sleep } from 'k6';
import { Trend } from 'k6/metrics';
import {
    buildConstantVuScenario,
    buildUrl,
    getNumberEnv,
    getStringEnv,
    requestAndCheck,
    summaryTrendStats,
} from '../common/benchmark-common.js';

const BASE_URL = getStringEnv('BASE_URL', 'http://localhost:8000');
const N = getNumberEnv('N', 3000000);
const CHUNKS = getNumberEnv('CHUNKS', 8);
const VUS = getNumberEnv('K6_VUS', 10);
const SLEEP_SECONDS = getNumberEnv('K6_SLEEP_SECONDS', 1);
const DURATION = getStringEnv('K6_DURATION', '30s');

const singleDuration = new Trend('single_duration');
const asyncBlockingDuration = new Trend('async_blocking_duration');
const threadpoolDuration = new Trend('threadpool_duration');
const processDuration = new Trend('process_duration');

const MODE_CONFIG = {
    single: {
        path: '/cpu/single',
        trend: singleDuration,
        query: () => ({ n: N }),
    },
    asyncBlocking: {
        path: '/cpu/async-blocking',
        trend: asyncBlockingDuration,
        query: () => ({ n: N }),
    },
    threadpool: {
        path: '/cpu/threadpool',
        trend: threadpoolDuration,
        query: () => ({ n: N }),
    },
    process: {
        path: '/cpu/process',
        trend: processDuration,
        query: () => ({ n: N, chunks: CHUNKS }),
    },
};

export const options = {
    scenarios: {
        single_test: buildConstantVuScenario('singleTest', VUS, DURATION, {
            suite: 'cpu',
            mode: 'single',
        }),
        async_blocking_test: buildConstantVuScenario('asyncBlockingTest', VUS, DURATION, {
            suite: 'cpu',
            mode: 'async-blocking',
        }),
        threadpool_test: buildConstantVuScenario('threadpoolTest', VUS, DURATION, {
            suite: 'cpu',
            mode: 'threadpool',
        }),
        process_test: buildConstantVuScenario('processTest', VUS, DURATION, {
            suite: 'cpu',
            mode: 'process',
        }),
    },
    summaryTrendStats,
};

function runMode(name, label) {
    const config = MODE_CONFIG[name];
    const url = buildUrl(BASE_URL, config.path, config.query());
    const response = requestAndCheck(url, label, {
        extraChecks: {
            [`${label} returns count`]: (res) => Number(res.json('count')) > 0,
            [`${label} returns elapsedMs`]: (res) => Number(res.json('elapsedMs')) >= 0,
        },
    });

    config.trend.add(response.timings.duration);
    sleep(SLEEP_SECONDS);
}

export function singleTest() {
    runMode('single', 'single');
}

export function asyncBlockingTest() {
    runMode('asyncBlocking', 'async-blocking');
}

export function threadpoolTest() {
    runMode('threadpool', 'threadpool');
}

export function processTest() {
    runMode('process', 'process');
}
