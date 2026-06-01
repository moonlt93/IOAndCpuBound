import http from 'k6/http';
import { check } from 'k6';

export const summaryTrendStats = ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)'];

export function getStringEnv(name, fallback) {
    return __ENV[name] || fallback;
}

export function getNumberEnv(name, fallback) {
    const value = Number(__ENV[name]);
    return Number.isFinite(value) && value > 0 ? value : fallback;
}

export function buildConstantVuScenario(exec, vus, duration, tags = {}) {
    return {
        executor: 'constant-vus',
        exec,
        vus,
        duration,
        tags,
    };
}

export function parseDurationMs(duration) {
    if (typeof duration !== 'string' || duration.trim().length === 0) {
        throw new Error(`Invalid duration: ${duration}`);
    }

    const normalized = duration.trim();
    const matches = normalized.matchAll(/(\d+(?:\.\d+)?)(ms|s|m|h)/g);
    let totalMs = 0;
    let consumed = '';
    let hasMatch = false;

    for (const match of matches) {
        hasMatch = true;
        const value = Number(match[1]);
        const unit = match[2];
        consumed += match[0];

        if (unit === 'ms') {
            totalMs += value;
            continue;
        }

        if (unit === 's') {
            totalMs += value * 1000;
            continue;
        }

        if (unit === 'm') {
            totalMs += value * 60 * 1000;
            continue;
        }

        if (unit === 'h') {
            totalMs += value * 60 * 60 * 1000;
        }
    }

    if (!hasMatch || consumed !== normalized || totalMs < 0) {
        throw new Error(`Unsupported duration format: ${duration}`);
    }

    return totalMs;
}

export function buildSequentialConstantVuScenarios(
    scenarioDefinitions,
    {
        gapDuration = '0s',
        gracefulStop = '30s',
    } = {}
) {
    const gapMs = parseDurationMs(gapDuration);
    const gracefulStopMs = parseDurationMs(gracefulStop);
    let startTimeMs = 0;

    return scenarioDefinitions.reduce((scenarios, definition) => {
        const scenario = buildConstantVuScenario(
            definition.exec,
            definition.vus,
            definition.duration,
            definition.tags
        );
        const durationMs = parseDurationMs(definition.duration);

        scenarios[definition.name] = {
            ...scenario,
            startTime: `${startTimeMs}ms`,
            gracefulStop,
        };
        startTimeMs += durationMs + gracefulStopMs + gapMs;
        return scenarios;
    }, {});
}

export function buildUrl(baseUrl, path, query = {}) {
    const queryString = Object.entries(query)
        .filter(([, value]) => value !== undefined && value !== null)
        .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`)
        .join('&');

    if (!queryString) {
        return `${baseUrl}${path}`;
    }

    return `${baseUrl}${path}?${queryString}`;
}

export function requestAndCheck(
    url,
    label,
    {
        params = undefined,
        extraChecks = {},
    } = {}
) {
    const response = http.get(url, params);

    check(response, {
        [`${label} status is 200`]: (res) => res.status === 200,
        ...extraChecks,
    });

    return response;
}

export function responseHasSseStep(response, step) {
    if (!response || typeof response.body !== 'string') {
        return false;
    }

    const stepPattern = new RegExp(`"step"\\s*:\\s*"${step}"`);
    return stepPattern.test(response.body);
}
