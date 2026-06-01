import { sleep } from 'k6';
import { Trend } from 'k6/metrics';
import {
    buildSequentialConstantVuScenarios,
    buildUrl,
    getNumberEnv,
    getStringEnv,
    responseHasSseStep,
    requestAndCheck,
    summaryTrendStats,
} from '../common/benchmark-common.js';

const FASTAPI_BASE_URL = getStringEnv('FASTAPI_BASE_URL', 'http://localhost:8000');
const WEBFLUX_BASE_URL = getStringEnv('WEBFLUX_BASE_URL', 'http://localhost:8080');
const START_MONTH = getNumberEnv('START_MONTH', 1);
const END_MONTH = getNumberEnv('END_MONTH', 4);
const VUS = getNumberEnv('K6_VUS', 10);
const SLEEP_SECONDS = getNumberEnv('K6_SLEEP_SECONDS', 1);
const DURATION = getStringEnv('K6_DURATION', '30s');
const SCENARIO_GAP = getStringEnv('K6_SCENARIO_GAP', '5s');
const GRACEFUL_STOP = getStringEnv('K6_GRACEFUL_STOP', '30s');

const fastapiSyncDuration = new Trend('fastapi_service_sync_duration');
const fastapiAsyncDuration = new Trend('fastapi_service_async_duration');
const fastapiStreamDuration = new Trend('fastapi_service_stream_duration');
const webfluxSyncDuration = new Trend('webflux_benchmark_sync_duration');
const webfluxAsyncDuration = new Trend('webflux_benchmark_async_duration');
const webfluxStreamDuration = new Trend('webflux_benchmark_stream_duration');

const CROSS_CONFIG = {
    fastapiSync: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/service/sync',
        trend: fastapiSyncDuration,
        isStream: false,
        tags: {
            suite: 'service-cross-sequential',
            app: 'fastapi',
            mode: 'sync',
        },
    },
    fastapiAsync: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/service/async',
        trend: fastapiAsyncDuration,
        isStream: false,
        tags: {
            suite: 'service-cross-sequential',
            app: 'fastapi',
            mode: 'async',
        },
    },
    fastapiStream: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/service/stream',
        trend: fastapiStreamDuration,
        isStream: true,
        tags: {
            suite: 'service-cross-sequential',
            app: 'fastapi',
            mode: 'stream',
        },
    },
    webfluxSync: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/sync',
        trend: webfluxSyncDuration,
        isStream: false,
        tags: {
            suite: 'service-cross-sequential',
            app: 'webflux',
            mode: 'sync',
        },
    },
    webfluxAsync: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/async',
        trend: webfluxAsyncDuration,
        isStream: false,
        tags: {
            suite: 'service-cross-sequential',
            app: 'webflux',
            mode: 'async',
        },
    },
    webfluxStream: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/stream',
        trend: webfluxStreamDuration,
        isStream: true,
        tags: {
            suite: 'service-cross-sequential',
            app: 'webflux',
            mode: 'stream',
        },
    },
};

export const options = {
    scenarios: buildSequentialConstantVuScenarios(
        [
            {
                name: 'fastapi_sync_test',
                exec: 'fastapiSyncTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.fastapiSync.tags,
            },
            {
                name: 'fastapi_async_test',
                exec: 'fastapiAsyncTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.fastapiAsync.tags,
            },
            {
                name: 'fastapi_stream_test',
                exec: 'fastapiStreamTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.fastapiStream.tags,
            },
            {
                name: 'webflux_sync_test',
                exec: 'webfluxSyncTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.webfluxSync.tags,
            },
            {
                name: 'webflux_async_test',
                exec: 'webfluxAsyncTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.webfluxAsync.tags,
            },
            {
                name: 'webflux_stream_test',
                exec: 'webfluxStreamTest',
                vus: VUS,
                duration: DURATION,
                tags: CROSS_CONFIG.webfluxStream.tags,
            },
        ],
        {
            gapDuration: SCENARIO_GAP,
            gracefulStop: GRACEFUL_STOP,
        }
    ),
    summaryTrendStats,
};

function buildServiceChecks(label, isStream) {
    if (isStream) {
        return {
            [`${label} is event-stream`]: (res) =>
                (res.headers['Content-Type'] || '').includes('text/event-stream'),
            [`${label} contains DONE step`]: (res) => responseHasSseStep(res, 'DONE'),
        };
    }

    return {
        [`${label} returns result`]: (res) => Number(res.json('result')) > 0,
        [`${label} returns elapsedMs`]: (res) => Number(res.json('elapsedMs')) >= 0,
    };
}

function runComparison(name, label) {
    const config = CROSS_CONFIG[name];
    const url = buildUrl(config.baseUrl, config.path, {
        startMonth: START_MONTH,
        endMonth: END_MONTH,
    });
    const response = requestAndCheck(url, label, {
        params: config.isStream
            ? {
                  headers: {
                      Accept: 'text/event-stream',
                  },
              }
            : undefined,
        extraChecks: buildServiceChecks(label, config.isStream),
    });

    config.trend.add(response.timings.duration);
    sleep(SLEEP_SECONDS);
}

export function fastapiSyncTest() {
    runComparison('fastapiSync', 'fastapi service sync');
}

export function fastapiAsyncTest() {
    runComparison('fastapiAsync', 'fastapi service async');
}

export function fastapiStreamTest() {
    runComparison('fastapiStream', 'fastapi service stream');
}

export function webfluxSyncTest() {
    runComparison('webfluxSync', 'webflux benchmark sync');
}

export function webfluxAsyncTest() {
    runComparison('webfluxAsync', 'webflux benchmark async');
}

export function webfluxStreamTest() {
    runComparison('webfluxStream', 'webflux benchmark stream');
}
