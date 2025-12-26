from prometheus_client import Counter, Histogram, Gauge

# Caching metrics
CACHE_HITS = Counter(
    'cache_hits_total',
    'Total number of cache hits'
)
CACHE_MISSES = Counter(
    'cache_misses_total',
    'Total number of cache misses'
)

# Provider call metrics
PROVIDER_CALLS = Counter(
    'provider_calls_total',
    'Total number of provider calls',
    ['provider'] 
)
PROVIDER_FAILURES = Counter(
    'provider_failures_total',
    'Total number of provider failures',
    ['provider']
)
PROVIDER_LATENCY = Histogram(
    'provider_call_latency_seconds',
    'Latency of provider calls in seconds',
    ['provider']
)   

# Gateway performance metrics
REQUEST_TOTAL = Counter(
    'gateway_requests_total',
    'Total number of requests to the gateway'
)
REQUEST_LATENCY = Histogram(
    'gateway_request_latency_seconds',
    'Latency of requests to the gateway in seconds'
)
ACTIVE_REQUESTS = Gauge(
    'gateway_active_requests',
    'Number of active requests being processed by the gateway'
)

# Rate limiter metrics
RATE_LIMIT_ALLOWED = Counter(
    "rate_limit_allowed_total",
    "Requests allowed by rate limiter"
)
RATE_LIMIT_BLOCKED = Counter(
    "rate_limit_blocked_total",
    "Requests blocked by rate limiter"
)

