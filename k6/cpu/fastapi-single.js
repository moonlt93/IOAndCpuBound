import { check, sleep } from 'k6';
import {
    buildUrl,
    getNumberEnv,
    getStringEnv,
    requestAndCheck,
} from '../common/benchmark-common.js';

const BASE_URL = getStringEnv('BASE_URL', 'http://localhost:8000');
const N = getNumberEnv('N', 3000000);
const VUS = getNumberEnv('K6_VUS', 10);
const SLEEP_SECONDS = getNumberEnv('K6_SLEEP_SECONDS', 1);
const DURATION = getStringEnv('K6_DURATION', '30s');
const LATENCY_THRESHOLD_MS = getNumberEnv('K6_LATENCY_THRESHOLD_MS', 10000);

export const options = {
    vus: VUS,
    duration: DURATION,
};

export default function () {
    const url = buildUrl(BASE_URL, '/cpu/single', { n: N });
    const response = requestAndCheck(url, 'single');

    check(response, {
        [`single latency < ${LATENCY_THRESHOLD_MS}ms`]: (res) =>
            res.timings.duration < LATENCY_THRESHOLD_MS,
    });

    sleep(SLEEP_SECONDS);
}
