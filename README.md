<p align="center"><img src="https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/puppetboard/static/favicon.svg" alt="Puppetboard" width="96"></p>

# Puppetboard

[![PyPI Version](https://img.shields.io/pypi/v/puppetboard-extended)](https://pypi.org/project/puppetboard-extended/)
![Tests Status](https://github.com/DennisPohlmann/puppetboard/actions/workflows/tests.yml/badge.svg)

A web interface to [OpenVoxDB](https://docs.openvoxproject.org/openvoxdb/latest/index.html) and PuppetDB for [OpenVox](https://voxpupuli.org/openvox/) and
open source Puppet:
which nodes failed, changed or stopped reporting, what each Puppet run did, and which facts your nodes have.

This is a fork of [voxpupuli/puppetboard](https://github.com/voxpupuli/puppetboard) by
[Vox Pupuli](https://voxpupuli.org). It adds a **read-only JSON API** and an **MCP server for AI assistants**,
runs on ASGI only, keeps its dependencies current and ships a hardened container image, a Helm chart and
Compose examples.

![Overview](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/overview.png)

## What this fork adds

- **Read-only JSON API** under `/api/v1/` (`ENABLE_API`): nodes, facts, reports, catalog resources and PQL
  queries, `GET` only, described as OpenAPI 3.1 at `/api/v1/openapi.json` and browsable at `/api/v1/docs`
  (short: `/doc` or `/api`).
  [docs/API.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/API.md#json-api)
- **MCP server** under `/mcp` (`ENABLE_MCP`): Claude and other MCP clients read nodes, facts, reports and
  catalog resources. Thirteen read-only tools that discover your facts first, so no fact of its own is needed.
  [docs/MCP.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/MCP.md)
- **Built along the CIS benchmarks:** API and MCP follow the CIS API Security Guide and the CIS MCP Server
  Benchmark: every parameter validated, paging and result limits, rate limit, audit log, DNS rebinding
  protection for `/mcp`. Authentication belongs in the reverse proxy in front.
  [docs/API.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/API.md#securing-api-and-mcp)
- **One package, one entry point:** `pip install puppetboard-extended` brings gunicorn and the MCP dependencies;
  `gunicorn -k asgi puppetboard.asgi:app` serves web interface, API and MCP. WSGI is gone.
- **Hardened container image** `ghcr.io/dennispohlmann/puppetboard`: official `python:3.15-alpine` pinned by
  digest, no shell, no package manager and no compiler, unprivileged user (uid 10001), port 8080. `:latest` is the last release,
  `:edge` the newest commit on `main`.
- **Kubernetes and Compose:** a [Helm chart](https://github.com/DennisPohlmann/puppetboard/tree/main/charts/puppetboard) released as
  `oci://ghcr.io/dennispohlmann/charts/puppetboard`, and [docker-compose examples](https://github.com/DennisPohlmann/puppetboard/tree/main/docker-compose) for
  Puppetboard alone or behind nginx with TLS and Basic-Auth.
- **Ready for RHEL:** Python 3.12 is enough (the system Python of RHEL 10); a systemd unit, SELinux labels
  and nginx or Apache in front are in [docs/Deployment-setups.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Deployment-setups.md).
- **Security fixes:** stored and reflected XSS through node data and URL parameters closed on every page;
  forged audit log lines and spoofed client addresses for the rate limit prevented.
- **Run times on the overview:** charts of the fastest, slowest and average fact generation, catalog
  retrieval and catalog application time per day, in the order of an agent run, on a log axis over a pale
  min to max band so one slow run does not flatten the others, and a switch for all overview charts between the
  last 24 hours and the last days.
- **Faster with many nodes:** quicker facts overview, failures, inventory, nodes and daily chart; the
  environment list is cached for 60 seconds and the run time charts per hour, filled one hour of reports at a time
  so the workers stay small.
- **Run times per node:** the node page charts the fastest, slowest and average fact generation, catalog
  retrieval (`time.config_retrieval`: compile on the server plus download, as the agent measures it) and catalog
  application time next to the node details.
- **Node details:** the node page shows FQDN, IP address, operating system, Puppet version, virtualization,
  CPUs, memory, uptime and kernel from the facts.
- **A calmer look:** system font, white panels on a light grey page (dark in dark mode), an overview with one
  number bar and chart cards, boxes with a tinted header that holds the table search, a node page head with
  certname and the last 24 runs (newest left), a report page head with buttons to logs, events and metrics, grey
  skeleton rows while a table loads and a thin bar on top while a page loads; motion that stays still with
  the system setting for reduced motion.
- **Reports by date and time:** the report list filters the end time of the runs from and to a date with time, in the
  browser's time zone.
- **Logs by level:** checkboxes above the log table of a report show only the chosen levels, for example only
  warnings and errors.
- **Fact charts as donuts:** the fact page shows its chart as a donut with the node count in the middle.
- **Linkable table pages:** page and page size of the big tables are in the URL, and "Page [n] of N" jumps to any
  page; a table with one page shows no pager.
- **Easy to find your way back:** detail pages show a breadcrumb (Overview › Nodes › node01), the menu marks the
  list a detail page belongs to, and the logo leads to the overview. The radiator has the same top menu with
  its environment picker; it slides away so the rows get the whole window, and the radiator follows the
  light/dark switch.
- **Usable on phones:** the menu folds away, tables turn into cards and node lists stack, desktop stays as it was.
- **Current libraries:** DataTables, Fomantic-UI, jQuery, billboard.js and the Python dependencies kept up
  to date; Python 3.12 to 3.15.

Everything Puppetboard already does stays: overview, nodes, reports, failures, facts with charts, query page
with saved presets, metrics, inventory, classes, a radiator for wall displays, offline mode and dark mode.
The full list of changes is in the [CHANGELOG](https://github.com/DennisPohlmann/puppetboard/blob/main/CHANGELOG.md).

## Screenshots

**Single node with its reports**

![Single node](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/node.png)

**Failures: the errors of all failing nodes**

![Failures](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/failures.png)

**A fact with its chart**

![Single fact, with graphs](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/fact.png)

**MCP server: real questions from Claude, answered from PuppetDB** ([docs/MCP.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/MCP.md))

![MCP: which nodes failed their last Puppet run, and why?](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/mcp_failed_nodes.png)

![MCP: which operating system versions do my nodes run, per environment?](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/mcp_os_versions.png)

![MCP: which nodes have not reported to Puppet in the last hour?](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/mcp_unreported.png)

**JSON API: real `curl` calls and their answers** ([docs/API.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/API.md#examples))

![API: nodes that failed their last run](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/api_failed_nodes.png)

![API: two facts of one node](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/api_node_facts.png)

![API: a PQL query for the status of all database nodes](https://raw.githubusercontent.com/DennisPohlmann/puppetboard/main/screenshots/api_pql.png)

All views: [docs/Screenshots.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Screenshots.md).

## Requirements

- OpenVoxDB (tested with 9.3) or PuppetDB 5.2 to 8.x (not 8.1.0 because of
  [this bug](https://github.com/puppetlabs/puppetdb/issues/3866), use 8.1.1 or newer), with the OpenVox Server or
  Puppet Server [storing its reports in OpenVoxDB](https://docs.openvoxproject.org/openvoxdb/latest/connect_puppet_server.html).
  Puppetboard reads both through the same PuppetDB query API; everything below that says PuppetDB means either.
- Docker or Podman, Kubernetes with Helm, or Python 3.12 to 3.15
- A reverse proxy with TLS in front; with API or MCP enabled it must also authenticate clients

## Quick start

On the OpenVoxDB or PuppetDB host, with the container image:

```bash
docker run -d --name puppetboard --net=host \
  -e PUPPETDB_HOST=localhost -e PUPPETDB_PORT=8080 \
  -e PUPPETBOARD_PORT=8088 \
  -e SECRET_KEY="$(openssl rand -hex 32)" \
  ghcr.io/dennispohlmann/puppetboard
```

Then open `http://localhost:8088`. With `--net=host` next to OpenVoxDB or PuppetDB, `PUPPETBOARD_PORT` must differ from
their port 8080.

From PyPI, in a virtual environment (the package is `puppetboard-extended`, up to 9.9.0 `puppetboard-dp`; the module is still `puppetboard`):

```bash
python3 -m venv /opt/puppetboard
/opt/puppetboard/bin/pip install puppetboard-extended
PUPPETBOARD_SETTINGS=/etc/puppetboard/settings.py \
  /opt/puppetboard/bin/gunicorn -k asgi -b 127.0.0.1:8080 puppetboard.asgi:app
```

On Kubernetes, for an existing OpenVoxDB or PuppetDB (certificate Secret and all values:
[charts/puppetboard](https://github.com/DennisPohlmann/puppetboard/blob/main/charts/puppetboard/README.md)):

```bash
helm install puppetboard oci://ghcr.io/dennispohlmann/charts/puppetboard \
  --namespace puppetboard --create-namespace \
  --set secretKey="$(openssl rand -hex 32)" \
  --set puppetdb.host=puppetdb.example.com \
  --set puppetdb.tls.existingSecret=puppetboard-puppetdb-tls
```

With Compose, for Puppetboard alone or behind nginx with TLS and Basic-Auth: [docker-compose/](https://github.com/DennisPohlmann/puppetboard/tree/main/docker-compose).

To turn on the JSON API and the MCP server, add `ENABLE_API=true`, `ENABLE_MCP=true` and
`MCP_ALLOWED_HOSTS=puppetboard.example.com` (your host name). Both have **no authentication of their own**,
so put a TLS reverse proxy with authentication in front, see
[Securing API and MCP](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/API.md#securing-api-and-mcp).

## Configuration

Outside the container Puppetboard reads a Python file named by `PUPPETBOARD_SETTINGS` that overrides only
what differs from [default_settings.py](https://github.com/DennisPohlmann/puppetboard/blob/main/puppetboard/default_settings.py); the container image, the Helm
chart and Compose take the same names as environment variables. On the PuppetDB host the defaults are
enough. Elsewhere set at least `PUPPETDB_HOST`, `PUPPETDB_PORT` and the client certificate
(`PUPPETDB_SSL_VERIFY`, `PUPPETDB_KEY`, `PUPPETDB_CERT`), and always a `SECRET_KEY`.

Every setting: [docs/Configuration.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Configuration.md).

## Documentation

| File | Content |
|---|---|
| [docs/Configuration.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Configuration.md) | all settings, PuppetDB certificates, Puppet agent and PuppetDB configuration |
| [docs/Deployment-setups.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Deployment-setups.md) | container, Puppet-managed container, pip with gunicorn and systemd, SELinux on RHEL, nginx and Apache in front |
| [docs/API.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/API.md) | JSON API endpoints, securing API and MCP, CIS benchmark coverage |
| [docs/MCP.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/MCP.md) | MCP server, its settings and tools, example questions |
| [docker-compose/](https://github.com/DennisPohlmann/puppetboard/tree/main/docker-compose) | Compose examples: `standalone` and `proxy` (nginx with TLS and Basic-Auth) |
| [charts/puppetboard/](https://github.com/DennisPohlmann/puppetboard/blob/main/charts/puppetboard/README.md) | Helm chart: install from ghcr.io, PuppetDB certificate, all values |
| [QUERY_PRESETS.md](https://github.com/DennisPohlmann/puppetboard/blob/main/QUERY_PRESETS.md) | saved queries on the Query page |
| [docs/Screenshots.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Screenshots.md) | every view |
| [docs/Development.md](https://github.com/DennisPohlmann/puppetboard/blob/main/docs/Development.md) | local development, tests, commit messages |
| [RELEASE.md](https://github.com/DennisPohlmann/puppetboard/blob/main/RELEASE.md) | how a release is built |
| [CHANGELOG.md](https://github.com/DennisPohlmann/puppetboard/blob/main/CHANGELOG.md) | changes per version, including the upstream history |
| [.github/SECURITY.md](https://github.com/DennisPohlmann/puppetboard/blob/main/.github/SECURITY.md) | security policy, how to report a vulnerability |
| [THIRD_PARTY.md](https://github.com/DennisPohlmann/puppetboard/blob/main/THIRD_PARTY.md) | bundled third-party files and their licenses |

## Getting help

Questions and bug reports go to the [issues](https://github.com/DennisPohlmann/puppetboard/issues).
Security problems please report privately, see [SECURITY.md](https://github.com/DennisPohlmann/puppetboard/blob/main/.github/SECURITY.md).

## License and credits

Puppetboard is licensed under the [Apache License, Version 2.0](https://github.com/DennisPohlmann/puppetboard/blob/main/LICENSE). Bundled third-party files and their
licenses are listed in [THIRD_PARTY.md](https://github.com/DennisPohlmann/puppetboard/blob/main/THIRD_PARTY.md).

The original Puppetboard is developed by [Vox Pupuli](https://voxpupuli.org) at
[voxpupuli/puppetboard](https://github.com/voxpupuli/puppetboard); this fork builds on their work.
It relies on [pypuppetdb](https://pypi.org/project/pypuppetdb/) and [Flask](https://flask.palletsprojects.com).

The favicon has been created based on the icon created by [ShellyCoen](https://github.com/ShellyCoen/) under the
[Creative Commons Attribution-ShareAlike 4.0 International License](http://creativecommons.org/licenses/by-sa/4.0/),
downloaded from the [voxpupuli/logos](https://github.com/voxpupuli/logos), resized and centered.
