<!-- qa-skills performance 2.10.0 -->
# Response time and load

## Percentiles

| Value | Meaning |
|---|---|
| P50 (median) | half of the requests are at or under this time: the typical user |
| P90, P95 | nine in ten, nineteen in twenty |
| P97 | 3 requests in 100 are slower |
| P99 | 1 request in 100 is slower: the slow tail that averages hide |

Report P50, P95 or P97, and P99 together with the number of requests, errors, concurrent users, duration and environment. With fewer than about 100 requests P99 is close to the single slowest one, so do not judge it. Never average percentiles of different runs; compute them again from the raw times.

## Kinds of test

| Kind | Load | Finds |
|---|---|---|
| Smoke | a few users, short | the script and the system work |
| Load | the expected traffic | whether the targets are met |
| Stress | above expected, rising | the breaking point and how it recovers |
| Spike | a sudden jump | behavior under a burst |
| Soak | expected traffic for hours | leaks and slow degradation |

## Running it

Agree first: the target (for example P95 under 500 ms and errors under 1 percent), the environment, the time window and who is told. Never load production. Load a shared environment or a third party service only with written permission.

Use the load tool the project has (k6, JMeter, Gatling, Locust); do not compute percentiles by hand. k6 example:

```javascript
import http from 'k6/http';

export const options = {
  vus: 10,
  duration: '2m',
  summaryTrendStats: ['avg', 'med', 'max', 'p(50)', 'p(95)', 'p(97)', 'p(99)'],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  http.get(`${__ENV.BASE_URL}/health`);
}
```

Keep the script in `2-process/perf/` and the raw summary (`k6 run --summary-export`) in `3-output/evidence/`.

A failed threshold makes k6 exit with a non-zero code. A response time of one request, from `api_check.py` or the browser, is an observation, not a performance result.
