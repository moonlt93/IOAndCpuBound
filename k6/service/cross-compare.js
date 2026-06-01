import { sleep } from 'k6';
import { Trend } from 'k6/metrics';
import {
    buildConstantVuScenario,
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
    },
    fastapiAsync: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/service/async',
        trend: fastapiAsyncDuration,
        isStream: false,
    },
    fastapiStream: {
        baseUrl: FASTAPI_BASE_URL,
        path: '/service/stream',
        trend: fastapiStreamDuration,
        isStream: true,
    },
    webfluxSync: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/sync',
        trend: webfluxSyncDuration,
        isStream: false,
    },
    webfluxAsync: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/async',
        trend: webfluxAsyncDuration,
        isStream: false,
    },
    webfluxStream: {
        baseUrl: WEBFLUX_BASE_URL,
        path: '/benchmark/stream',
        trend: webfluxStreamDuration,
        isStream: true,
    },
};

export const options = {
    scenarios: {
        fastapi_sync_test: buildConstantVuScenario('fastapiSyncTest', VUS, DURATION, {
            suite: 'service-cross',
            app: 'fastapi',
            mode: 'sync',
        }),
        fastapi_async_test: buildConstantVuScenario(
            'fastapiAsyncTest',
            VUS,
            DURATION,
            {
                suite: 'service-cross',
                app: 'fastapi',
                mode: 'async',
            }
        ),
        fastapi_stream_test: buildConstantVuScenario('fastapiStreamTest', VUS, DURATION, {
            suite: 'service-cross',
            app: 'fastapi',
            mode: 'stream',
        }),
        webflux_sync_test: buildConstantVuScenario('webfluxSyncTest', VUS, DURATION, {
            suite: 'service-cross',
            app: 'webflux',
            mode: 'sync',
        }),
        webflux_async_test: buildConstantVuScenario('webfluxAsyncTest', VUS, DURATION, {
            suite: 'service-cross',
            app: 'webflux',
            mode: 'async',
        }),
        webflux_stream_test: buildConstantVuScenario('webfluxStreamTest', VUS, DURATION, {
            suite: 'service-cross',
            app: 'webflux',
            mode: 'stream',
        }),
    },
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
