import secrets

PUPPETDB_HOST = 'localhost'
PUPPETDB_PORT = 8080
PUPPETDB_PROTO = None
PUPPETDB_SSL_VERIFY = True
PUPPETDB_KEY = None
PUPPETDB_CERT = None
PUPPETDB_TIMEOUT = 20
DEFAULT_ENVIRONMENT = 'production'
# this empty string has to be changed, we validate it with check_secret_key()
SECRET_KEY = ''  # nosec
UNRESPONSIVE_HOURS = 2
ENABLE_QUERY = True
# Uncomment to restrict the enabled PuppetDB endpoints in the query page.
# ENABLED_QUERY_ENDPOINTS = ['facts', 'nodes']
# Read-only JSON API under /api/v1/ (docs/API.md). It has no authentication
# of its own, put it behind a reverse proxy with TLS and authentication.
ENABLE_API = False
API_DEFAULT_LIMIT = 100
API_MAX_LIMIT = 1000
API_MAX_QUERY_LENGTH = 4096
# Scalar API reference of openapi.json on /api/v1/docs (needs ENABLE_API)
API_DOCS = True
# Requests per minute and client IP for /api/ and /mcp, 0 disables the limit
API_RATE_LIMIT = 120
# Read-only MCP server on /mcp, only when served by puppetboard.asgi:app.
# Like the API it has no authentication of its own.
ENABLE_MCP = False
# Host headers accepted on /mcp (DNS rebinding protection), e.g.
# ['puppetboard.example.com']; empty refuses every request
MCP_ALLOWED_HOSTS: list[str] = []
# Origin headers accepted on /mcp, e.g. ['https://puppetboard.example.com']
MCP_ALLOWED_ORIGINS: list[str] = []
MCP_MAX_REQUEST_BODY = 65536
MCP_PROTOCOL_VERSIONS = ['2025-06-18', '2025-11-25', '2026-07-28']
# Path to YAML file containing preset queries (None to disable)
QUERY_PRESETS_FILE = None  # Example: '/etc/puppetboard/query_presets.yaml'
LOCALISE_TIMESTAMP = True
LOGLEVEL = 'info'
NORMAL_TABLE_COUNT = 100
LITTLE_TABLE_COUNT = 10
TABLE_COUNT_SELECTOR = [10, 20, 50, 100, 500]
DISPLAYED_METRICS = ['resources.total',
                     'events.failure',
                     'events.success',
                     'resources.skipped',
                     'events.noop']
OFFLINE_MODE = False
ENABLE_CATALOG = False
OVERVIEW_FILTER = None
PAGE_TITLE = "Puppetboard"
GRAPH_TYPE = 'donut'
GRAPH_FACTS = ['architecture',
               'clientversion',
               'domain',
               'lsbcodename',
               'lsbdistcodename',
               'lsbdistid',
               'lsbdistrelease',
               'lsbmajdistrelease',
               'netmask',
               'osfamily',
               'puppetversion',
               'processorcount']
INVENTORY_FACTS = [('Certname', 'certname'),
                   ('Hostname', 'networking.fqdn'),
                   ('IP Address', 'networking.ip'),
                   ('OS', 'os.name'),
                   ('Architecture', 'os.architecture'),
                   ('Kernel Version', 'kernelrelease'),
                   ('Puppet Version', 'puppetversion'), ]

INVENTORY_FACT_TEMPLATES = {
    'trusted': (
        """<a href="{{url_for('node', env=current_env, node_name=value.certname)}}">"""
        """{{value.hostname}}"""
        """</a>"""
    ),
    'os': "{{ fact_os_detection(value) }}",
}
REFRESH_RATE = 30
DAILY_REPORTS_CHART_ENABLED = True
DAILY_REPORTS_CHART_DAYS = 8
DAILY_REPORTS_CHART_MODE = 'stacked'
WITH_EVENT_NUMBERS = True
SHOW_ERROR_AS = 'friendly'  # or 'raw'
CODE_PREFIX_TO_REMOVE = '/etc/puppetlabs/code/environments(/.*?/modules)?'
FAVORITE_ENVS = [
    'production',
    'staging',
    'qa',
    'test',
    'dev',
]

ENABLE_CLASS = False
# mapping between the status of the events (from PuppetDB) and the columns of the table to display
CLASS_EVENTS_STATUS_COLUMNS = [
    # ('skipped', 'Skipped'),
    ('failure', 'Failure'),
    ('success', 'Success'),
    ('noop', 'Noop'),
]
# Type of caching object to use when `SCHEDULER_ENABLED` is set to `True`.
# If more than one worker, use a shared backend (e.g. `MemcachedCache`)
# to allow the sharing of the cache between the processes.
CACHE_TYPE = 'SimpleCache'
# Cache litefime in second
CACHE_DEFAULT_TIMEOUT = 3600

# List of scheduled jobs to trigger
#   * `id`: job's ID
#   * `func`: full path of the function to execute
#   * `trigger`: should be 'interval' if you want to run the job at regular intervals
#   * `seconds`: number of seconds between 2 triggered jobs
SCHEDULER_JOBS = [{
    'id': 'do_build_async_cache_1',
    'func': 'puppetboard.schedulers.classes:build_async_cache',
    'trigger': 'interval',
    'seconds': 300,
}]
SCHEDULER_ENABLED = False
SCHEDULER_LOCK_BIND_PORT = 49100
