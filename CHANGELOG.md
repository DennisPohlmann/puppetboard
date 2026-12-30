# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

**Fixed**

- Tables sort numbers inside a value by their size, on every page and for every fact: kernel 6.4 comes before 6.12,
  version 8.9 before 8.10, node2 before node10. IPv4 and IPv6 addresses, sizes such as `512 MiB` and `1.5 GiB`, and
  uptimes sort by value too. Before, only a few named facts did, and the inventory none. The Reports and Catalogs
  lists are still sorted by PuppetDB, which compares certnames as text.
- Facts, metrics and environments are listed with numbers by value: eth2 before eth10.
- Report page: the log lines of a run that passes midnight stay in order.

## [10.2.0](https://github.com/DennisPohlmann/puppetboard/tree/10.2.0) (2026-12-29)

**Changed**

- A clicked link, the environment menu and the fact tree show a thin bar on top of the page while they load, instead
  of a spinning ring. The ring pushed the menu entries to the right. With reduced motion the bar stands still.
- Updated annotated-types to 0.9.0 and rpds-py to 2026.12.2.
- Updated httpx2 and httpcore2 to 2.18.4. httpx2 now states its license as BSD-3-Clause AND MIT; the MIT code was
  already in 2.18.1.
- Updated sse-starlette to 5.0.0. Its breaking changes do not affect Puppetboard: `/mcp` answers in JSON, and the MCP
  SDK sends no event names or ids with line breaks.
- The container base image is the rebuilt python:3.15-alpine of 2026-12-17.

**Fixed**

- Facts: a second click on a fact that is still loading no longer lists its children twice.
- Inventory: the first column is now the certname with the link to the node, and the table is sorted by it from A to Z.
  The Hostname column follows and shows the FQDN (`networking.fqdn`) instead of the short name. A custom
  `INVENTORY_FACTS` keeps its columns.

## [10.1.0](https://github.com/DennisPohlmann/puppetboard/tree/10.1.0) (2026-12-23)

**Added**

- Report page: checkboxes above the log table show only the chosen levels, for example only warnings and errors.

**Changed**

- Updated billboard.js (charts) from 4.1.5 to 4.2.1.
- Updated the Scalar API reference on `/api/v1/docs` from 1.88.2 to 1.89.0.
- Updated python-multipart to 0.0.37, starlette to 1.11.2 and opentelemetry-api to 1.46.2.
- Updated the MCP SDK (mcp and mcp-types) from 2.3.0 to 2.4.1. The text of MCP tool results is now compact JSON
  without indentation; the content is the same. Error messages for invalid tool arguments no longer
  repeat the value that was sent.

**Security**

- The container image no longer contains BusyBox (shell and `wget`) or apk: the run-time stage starts from an empty
  image and gets only the Alpine libraries Python needs, signed and at their newest version. BusyBox CVEs such
  as CVE-2026-38753 and CVE-2026-38755 no longer reach the image. `docker exec ... sh` no longer works; use
  `docker exec ... python` instead.

**Fixed**

- Run time charts: pointing at Max or Average in the legend now fills that series in its colour down to the axis, as
  Min already did. Before, only the line lit up and the band below it faded with the rest.
- Dark mode: the total, failed and changed counts next to the status have their colour, as in light mode, and so do
  the node totals on the classes page. Before, they were dark grey like the zeros.
- Dark mode: a checkbox just clicked keeps its dark background and visible checkmark. Before, it turned white until the
  focus moved on, so checked and unchecked looked the same.
- Dark mode: the log rows of a report are coloured by level (error red, warning yellow, info and notice green), and
  the events by status, as in light mode. Before, all rows were grey and errors were hard to find.

## [10.0.1](https://github.com/DennisPohlmann/puppetboard/tree/10.0.1) (2026-12-17)

**Changed**

- Documented OpenVoxDB support: Puppetboard, the JSON API and the MCP server work with OpenVoxDB (tested with 9.3.0)
  as with PuppetDB (tested with 8.8.1). README, docs, Helm chart and the PyPI description name both, and the
  documentation links now point to the OpenVoxDB documentation.
- Updated markdown-it-py to 4.4.0, uvicorn to 0.58.0 and python-multipart to 0.0.35 (mypy 2.5.0 for the tests).
- Updated the Scalar API reference on `/api/v1/docs` from 1.88.1 to 1.88.2.

**Fixed**

- Run time charts: clicking Max or Average in the legend now hides that series. Before, only its line went away and
  the coloured band below it stayed, so only Min seemed to react.
- Table search, page size and buttons sit in the box header from the start, not only after the first load: with a
  slow PuppetDB they stayed below the box until the table had its data.
- Charts show their tooltip under the mouse also on laptops and 2-in-1s with a touchscreen. Before, billboard.js
  switched those devices to touch input only, so hovering over bars and lines showed nothing.

## [10.0.0](https://github.com/DennisPohlmann/puppetboard/tree/10.0.0) (2026-12-16)

**Changed**

- The PyPI package is now `puppetboard-extended` (was `puppetboard-dp` up to 9.9.0): `pip install puppetboard-extended`.
  Module, settings, container image and Helm chart keep their names. An existing venv: `pip uninstall puppetboard-dp`,
  then `pip install puppetboard-extended`.
- Updated pyparsing to 3.3.4 and sse-starlette to 4.0.1 (patch releases). The container base image is the rebuilt
  `python:3.15-alpine` of 2026-12-16 (Python 3.15.3 on Alpine 3.25.1).
- Updated the Scalar API reference on `/api/v1/docs` from 1.88.0 to 1.88.1.
- The configuration version on the report page is rendered with markdown-it-py instead of commonmark, which is no
  longer maintained (archived). Raw HTML in it is now shown escaped instead of being dropped; links with unsafe
  schemes such as `javascript:` stay plain text.
- On /reports the "entries per page" menu and the search field sit right in the Filter box header.

## [9.9.0](https://github.com/DennisPohlmann/puppetboard/tree/9.9.0) (2026-12-15)

**Added**

- `/api` leads to the API reference on `/api/v1/docs` like `/doc` (with `ENABLE_API` and `API_DOCS`). All existing
  URLs stay as they are: a Puppet environment named `api` keeps its overview there, and without the reference `/api`
  answers as before.

**Changed**

- Loading: tables show grey skeleton rows that slowly fade in and out instead of the "Processing" box, charts an
  empty box of their own height until they are drawn. A clicked link gets a small spinning ring until the next page
  is there; a sent form and the environment menu are dimmed with a progress cursor (at most 10 s). No animation with
  `prefers-reduced-motion`.
- All charts share one opacity, the one of the daily report bars (85 %, CSS variable `--chart-opacity`): the run
  time chart areas (were 15 %) and the fact chart slices now match the bars.
- Radiator: the top menu slides up out of sight so the rows get the whole window. On the first visit it shows for
  a moment and then slides away slowly; on the automatic reloads it stays away. The mouse at the top edge (a tap
  there on phones) brings it back.
- Radiator: a light mode, switched with the dark mode switch like every other page. Dark stays as it was.
- Node page head: the run strip shows the newest run on the left with an outline, the oldest on the right, and both
  ends are labelled with their time. The status label next to the certname is gone.
- Report page: a head box as on the node page, with the certname, the status and buttons to the Logs, Events and
  Metrics boxes in place of the "Scroll to" links.
- Report page: the breadcrumb reads Overview > Reports > certname > end time; the certname leads to the node's
  report list.
- Box headers are larger and set off from the content by a tinted band. The table search, the table's buttons and
  the box's own switches (report Logs: "Friendly error messages", "Minimal / More columns") sit in the header,
  right of the title; on phones they take a row under it.
- One spacing everywhere: the same gap between all boxes, across and down (the node page had 28 and 42 px), tables
  start right under the box header, and the column header row has the same height in every box.
- Node page Reports box: it shows as many reports as fit, so it ends level with the Graphs box beside it (on
  desktop with the daily chart on; phones and `?length=` in the URL keep `LITTLE_TABLE_COUNT`). One row under the
  reports holds a short entry count ("1–12 of 340"), the page buttons and "Page [n] of N"; the page size menu is
  gone and "Show All" (the node's report list) sits in the box header.
- A filter field and the controls next to it have one height: the node list filter and "Filter By Status" (now one
  row on phones too, the menu label on one line), the report list Clear button, and the buttons next to a table
  search in a box header.
- Box headers stand off more from the page: a stronger tint (CSS variable `--color-panel-header`), darker in light
  mode and lighter in dark mode.

- CI: Helm 4.3.3 (security release) for the chart tests and the chart package of a release.

**Fixed**

- The value on a fact value page (`/fact/<name>/<value>`) is shown below the title in body text size; a structured
  value used to sit inside the title and came out huge.
- The node list on a fact value page stays filled for structured values; quotes in the value cut the list's data
  URL short, so it showed no nodes.

## [9.8.0](https://github.com/DennisPohlmann/puppetboard/tree/9.8.0) (2026-12-15)

**Added**

- Container image `ghcr.io/dennispohlmann/puppetboard:edge` (and `:sha-<commit>`), built for amd64 and arm64 on
  every push to `main` whose commit GitHub verified as signed by the repository owner. `:latest` and the version
  tags stay with the signed releases.

**Changed**

- Report list filter: the end time range takes a date and a time (in the browser's time zone, or UTC with
  `LOCALISE_TIMESTAMP = False`; the "to" time includes its whole minute), and the filters sit in one "Filter" box
  with a Clear button. A malformed time filter is a 400 instead of a PuppetDB error.
- Section headings are the header row of their box instead of a title above it (overview node list, node page
  Details/Graphs/Reports/Facts, report, catalog, class, fact, metric and query pages). Search, pager and "Show All"
  sit inside the box too.
- Fact chart: a donut by default, in the container too (`GRAPH_TYPE = 'pie'` keeps the full pie) with small gaps
  between the slices, a soft shadow, the node count in the middle and white percentages that stay readable on every
  slice colour.
- Node page: the status label sits right of the certname and the fact chips below it are gone (the Details table
  lists them). Reports follow Details on the left next to the graphs, the facts take the full width at the bottom.
- Radiator: the top menu is the one of the other pages (logo, all entries, environment picker, dark mode
  switch, version; folds behind the menu button on phones). Reload countdown and clock sit in a slim bar below it.
- Updated PyYAML to 6.0.5, urllib3 to 2.8.1 and sse-starlette to 4.0.0 (its breaking change concerns only the close
  handler of SSE streams, which the MCP server in stateless JSON mode does not use). The container base image is the
  rebuilt `python:3.15-alpine` of 2026-12-14 (still Python 3.15.3 on Alpine 3.25.0).

**Fixed**

- Memory: filling the overview run time charts no longer grows each worker by hundreds of MB for good (about
  800 MB per worker with 77,000 reports in 8 days, now about 120 MB). The reports are fetched one hour per query
  instead of one day, so only a few hours of report metrics are in memory at a time.
- Run time charts: the tooltip shows only Max, Average and Min again, not the coloured areas (since 9.7.0).
- Top bar: logo and name no longer light up under the mouse since they became a link (9.7.0).
- Chart tooltips lie on top of everything: a tall one no longer slides under the next card.
- Environment selector: typing filters the list and hides the entries that do not match, the list opens at its
  top, and the closed selector shows only the coloured dot, without the star or server icon next to it.

## [9.7.0](https://github.com/DennisPohlmann/puppetboard/tree/9.7.0) (2026-12-14)

**Changed**

- Dropped the unmaintained Flask-APScheduler (last release November 2023). The background jobs of `SCHEDULER_JOBS`
  (the classes cache) now run in a plain thread per job; the settings and their meaning are unchanged, only the
  `interval` trigger was ever documented and stays the one supported. The `SCHEDULER_LOCK_BIND_PORT` lock now holds
  for the life of the worker, so with several workers really only one runs the jobs.
- Helm chart: with `ingress.enabled` or `httpRoute.enabled` the chart needs `networkPolicy.enabled` and a
  `networkPolicy.ingressFrom` that names the ingress controller or gateway. Without it, any pod in the cluster
  reached Puppetboard directly and got past the Basic-Auth at the ingress; `helm upgrade` now stops with a message
  until it is set.
- Release: the PyPI workflow tests and builds in a job without publish rights and installs only
  `requirements-release.txt`, a lock with hashes of every package including the build backend; a second job
  uploads that build. `poetry-core` is pinned in `pyproject.toml`.
- Container image: installs only `requirements-image.txt`, a lock with hashes of every runtime package and the
  build backend, and checks it with `pip check`.
- Release: the PyPI, image and chart workflows stop unless GitHub verified the signatures of the release tag and
  of the tagged commit as the repository owner's; a lightweight, unsigned or foreign-signed tag no longer publishes.
- Look: square corners again (one 4 px radius for cards, tables, buttons and labels), square chart bars.
- Overview: the same gap between all cards, across and down; the environment selector no longer touches the edge.
- Node page: each graph sits in its own card, as on the overview; the daily chart has its title.
- Look: a faint shadow under cards and tables, a little deeper under the pointer; cards rise 1 px on hover
  (not with reduced motion).
- Look: text uses the platform's own font rendering (ClearType, subpixel) instead of grey antialiasing; Segoe UI
  first on Windows.
- Top bar: the pixel fox at its own 37 px, sharp, with a 1 px outline so its white face shows on a light bar.
- Overview: the status counts get a stripe and a faint wash in their colour; a zero count steps back.
- Top bar: the logo and the name "Puppetboard" lead to the overview of the current environment.
- Menu: a detail page marks its list, so a node page marks "Nodes" and a single report "Reports" (also facts,
  metrics, catalogs and classes).
- Environment list: even rows, one thin line between All, the favourites and the rest, an orange favourite star.
- Charts: the run time charts show Max, Average and Min on a log axis over a pale min to max band, so all three
  stay readable next to one slow run; the daily bars are slightly transparent over a grid of a few round values.
- Radiator: the environment can be picked in its top bar, from the same list as on the other pages.
- Detail pages (node, report, fact, catalog, class, metric) show a breadcrumb such as Overview › Nodes › node01,
  to get back to the list.
- Facts page: the letters get a soft shadow under their label.
- Tables: the pager is a segmented control like the chart toggles, in both themes (no white frame in dark
  mode); a table with one page shows no pager.
- Run time charts: the area under each line has its colour (max to average orange, average to min blue, under
  min green); the daily bars are only slightly transparent.

**Fixed**

- Facts page: the letter groups are cards in dark mode again instead of melting into the black page.
- Node page: the facts table was empty since the page jump box came in (9.6.0); a table without paging broke
  DataTables. Tables without paging now get an empty place for the jump box.
- API reference: the "Test Request" button is back. It sends the request only to this Puppetboard (same origin,
  with the proxy's Basic-Auth), never through Scalar's request proxy.
- The API reference is also reachable under `/doc`, which leads to `/api/v1/docs` when `ENABLE_API` and `API_DOCS`
  are on. A Puppet environment named `doc` keeps its overview there, and without the reference `/doc` answers as
  before.
- Class view: the nodes of a class whose latest report has no events in it are remembered, so a request no longer
  asks PuppetDB twice per such node every time. A failed read is asked again on the next request.
- Classes list: a request finds each node's cached report with one lookup instead of a pass over every cached
  class, so the work grows with nodes plus classes, not nodes times classes.

## [9.6.0](https://github.com/DennisPohlmann/puppetboard/tree/9.6.0) (2026-12-14)

**Added**

- Tables: the page and the page size are part of the URL (`?page=371&length=50`), so a page of the reports,
  node reports, facts, classes, inventory or catalogs lists can be linked and opened again; Back and Forward walk
  through the pages. A page past the end opens the last page. Page 1 and the default page size keep the URL clean.
- Tables: "Page [n] of N" with a Go button next to the pager jumps straight to any page (Enter works too; numbers
  outside the table go to the first or last page). Phones show five page buttons without « and », so the pager
  fits the screen, and the scroll-to-top button no longer covers it.
- Helm chart: documented the optional Gateway API `HTTPRoute` (`httpRoute.*`, off by default) with an example; `helm
  install` prints its host names. The Ingress is unchanged.

**Changed**

- New look: system font (Lato stays the fallback and the offline font), white panels on a light grey page (black
  and dark grey in dark mode), a translucent top bar with the Puppetboard logo instead of the navy band, the
  environment as a grey pill, segmented chart switches and status labels as capsules. The status colours
  are unchanged.
- Overview: the eight numbers form one bar (failed, pending, changed, unchanged, unreported, population, resources
  managed, average resources per node); the status counts still lead to the filtered node list. The daily reports
  and run time charts sit in cards; each run time chart keeps its Max, Average and Min lines and shows the latest
  values above it. Bars have slightly rounded tops, grid lines are quiet.
- Node page: a head shows the status of the latest run (unreported when it is older than `UNRESPONSIVE_HOURS`), the certname large, the key facts as chips, buttons for
  Facts, Catalog and the latest report, and the last 24 runs as a strip in status colours (each a link to its
  report; phones show the newest twelve).
- Radiator: same rows as before (Failed, Unreported, Noop, Changed, Unchanged, Total with the number on the left),
  now with the bar behind the name so the name stays readable, the share in percent on the right, a slim bar on top
  with the environment, the clock and the seconds to the next reload (only with `REFRESH_RATE` above 0), and a
  slowly blinking failed number while nodes fail. It stays dark and fits phones.
- Motion: cards slide in one after the other on load (300 ms each, all in place after about half a second), the
  overview numbers count up in half a second, charts draw in 400 ms and the run strip grows in without a bounce.
  Buttons give way slightly when pressed. With the system setting for reduced motion nothing moves: cards only fade
  in, all at once, and charts draw at once.
- Updated DataTables to 3.1.8.
- Updated the Scalar API reference on `/api/v1/docs` from 1.87.1 to 1.88.0.
- Updated idna to 3.22 and sse-starlette to 3.8.0.
- Container: updated the base image `python:3.15-alpine` to the rebuild of 2026-12-12 (still Python 3.15.3 on Alpine 3.25).

**Fixed**

- Reports list: a page past the end now reports the real total instead of 0, so the table can go to the last page.
- The back-to-top button fades in 200 ms instead of half a second, scrolls with the browser's own smooth scrolling
  (an instant jump with reduced motion) and gives way slightly when pressed.
- Helm chart: `httpRoute.enabled` without `httpRoute.parentRefs` now stops the installation instead of creating a
  route that attaches to no Gateway.
- API reference: the page hands the OpenAPI document to Scalar instead of its address, so Scalar 1.88 does not offer
  "Open in ChatGPT, Claude, Perplexity, Grok or Cursor" links that would pass the address of Puppetboard to those
  services.

## [9.5.0](https://github.com/DennisPohlmann/puppetboard/tree/9.5.0) (2026-12-09)

**Added**

- The node page Details list also shows CPUs (count and model), memory, virtualization (`kvm`, `vmware`, `docker`,
  ... or Physical), uptime and Puppet version from the standard facts; rows whose facts are missing are left out.

**Changed**

- The node page Details list starts with the certname again, in bold; the name (`networking.fqdn`) follows below it.
- The node page Details rows are sorted by relevance: Certname, Name, IP Address, Operating System, Puppet Version,
  Virtualization, CPUs, Memory, Uptime, Kernel; the upload times of facts, catalog and report stay at the end.
- The node page is laid out in four named blocks: Details next to Graphs (the reports chart and the fact generation,
  catalog retrieval and catalog application time of the node, in the order of an agent run), and the Reports list
  next to Facts at the same height. On phones they stack in that order.
- The overview shows three run time charts in the order of an agent run: fact generation, catalog retrieval
  (compile and download) and catalog application. On phones they stack.
- Updated pypuppetdb from 3.2.0 to 4.0.0. Its only breaking change is the minimum Python version 3.12, which
  puppetboard already requires.
- Updated the Scalar API reference on `/api/v1/docs` from 1.86.2 to 1.87.1.
- The container image is based on Python 3.15.3 on Alpine 3.25.0 (was Python 3.15.2 on Alpine 3.24.4).
- Updated httpx2 and httpcore2 to 2.18.1, uvicorn to 0.56.0, opentelemetry-api to 1.46.1 and a2wsgi to 1.10.11.

**Fixed**

- Security: the DataTables JSON endpoints (`/reports/json`, `/catalogs/json`, `/classes/json`, `/class_resource/<class>/json`,
  `/inventory/json`) were served as `text/html`. A crafted link such as `/catalogs/compare/<text>/json` opened in a
  browser ran script on the Puppetboard origin (reflected XSS). They are `application/json` now, and every response
  carries `X-Content-Type-Options: nosniff`.
- `/catalogs/json` and the class JSON endpoints answered even with `ENABLE_CATALOG`/`ENABLE_CLASS` off. They return 403 now,
  like their pages.
- `/reports/json` and `/catalogs/json` passed any `length`/`start` to PuppetDB, so `length=1000000000` loaded every
  report into the worker. Both are bounded now (`length` 1 to the largest `TABLE_COUNT_SELECTOR` entry, `start` from 0),
  anything else is a 400.
- `/classes/json` never cached reports without class events, so every request queried PuppetDB twice for each
  converged node. Those reports are remembered now until the node reports again. A report whose events PuppetDB failed
  to return is not remembered, so the next request asks again.
- `/class_resource/<class>/json` stored every requested class name in the cache, even unknown ones. Only classes with
  reports are cached now.
- Expanding a structured fact took time quadratic in its number of keys (about 12 s of CPU at 8000 keys). It is linear
  now.
- An empty `PUPPETDB_SSL_VERIFY=` (set but blank, e.g. in a compose `.env`) switched PuppetDB certificate
  verification off; it now counts as unset and keeps the default `True`.
- The test dependency `mockey` was the only unpinned requirement and ran inside the PyPI publish job; it is pinned
  now (0.3.0), and a test keeps every requirement pinned.

## [9.4.0](https://github.com/DennisPohlmann/puppetboard/tree/9.4.0) (2026-12-04)

**Added**

- The node page has a chart of the node's catalog retrieval time (fastest, slowest, average) per day or per hour,
  switched with the reports chart. It shows the agent's `time.config_retrieval` metric, which is the compile time on
  the server plus the download; PuppetDB does not store the pure compile time.

**Fixed**

- On desktop screens the status column (label and counts) has the same width as on the overview on every page:
  /nodes, the node page and /reports no longer stretch it with the window; the other columns take the rest.
- Long values in tables (e.g. `{sha512}` hashes in the report events, `/Stage[main]/...` paths in the report logs)
  wrap inside their cell instead of pushing the table past the edge of the page; one-word columns such as
  Status and Level stay on one line. This also holds for the events table's Print page on an A4 sheet.

**Changed**

- Updated the Scalar API reference on `/api/v1/docs` from 1.86.1 to 1.86.2.
- Updated cryptography to 51.0.1, httpx2 and httpcore2 to 2.17.2 and idna to 3.21.
- The container image scan also runs daily, so its code scanning alerts close as soon as Alpine or Python ship a fix.

## [9.3.0](https://github.com/DennisPohlmann/puppetboard/tree/9.3.0) (2026-12-03)

**Added**

- The node page shows the node's name (`networking.fqdn`) above Certname, and the full operating system name, kernel
  and main IP address between Certname and Facts, taken from the facts `os.distro.description` without the word
  "release" (else `os.name`, `os.release.full` and `os.distro.codename`), `kernelrelease` and `networking.ip`.
  Rows whose facts are missing are left out.

**Fixed**

- On desktop screens narrower than about 1600 px the menu bar no longer makes the page wider than the window:
  its entries and the environment selector get narrower, and below about 1250 px the bar wraps to a second line.
- Every page was 14 px wider than the window on desktop screens, so a horizontal scroll bar showed up.
- On the overview and /nodes the status label and its counts reach the right edge of the status column again;
  the gap to the certname now sits left of the certname.
- The status label in the status column has the same width in every row; next to UNREPORTED the time used to
  squeeze it differently than the counts of the other rows.

## [9.2.0](https://github.com/DennisPohlmann/puppetboard/tree/9.2.0) (2026-12-02)

**Changed**

- Updated the Scalar API reference on `/api/v1/docs` from 1.85.0 to 1.86.1.
- Updated cryptography to 51.0.0, httpx2 and httpcore2 to 2.17.0 and opentelemetry-api to 1.45.3.
- Every page is usable on phones: below 768 px the menu folds behind a button, the content uses the full width,
  wide lists scroll inside their box, plain tables become cards with the column name above each value, and the
  node lists show the certname on top with status and counts below. Desktop stays as it was.
- The status label and its counts in the report lists of the node page and the reports page fill the status
  column; on phones the label gets its own line and the counts the next one.

**Fixed**

- The JSON endpoints of the reports and catalogs tables accept only `asc` or `desc` as sort direction and answer
  anything else with 400, so the value can no longer change the PuppetDB query (upstream voxpupuli/puppetboard#1527).

## [9.1.1](https://github.com/DennisPohlmann/puppetboard/tree/9.1.1) (2026-11-30)

**Changed**

- Updated the Scalar API reference on `/api/v1/docs` from 1.83.0 to 1.85.0.
- Updated uvicorn to 0.55.0.
- Moment.js is gone: dates and times are formatted with the browser's own `Date`. The output stays the same.

**Fixed**

- The status in the report lists of the node page and the reports page is as wide as on the overview again, and
  its counts no longer wrap below the label on desktop screens under about 1440 px.

## [9.1.0](https://github.com/DennisPohlmann/puppetboard/tree/9.1.0) (2026-11-24)

**Added**

- Helm chart: `api.docs` sets `API_DOCS`. The proxy Compose example and docs/Configuration.md name `API_DOCS` too.

**Changed**

- Updated the Scalar API reference on `/api/v1/docs` from 1.77.0 to 1.83.0.
- Updated DataTables to 3.1.6 and DataTables Buttons to 4.1.4.
- Updated charset-normalizer to 3.5.3, packaging to 26.4 and sse-starlette to 3.7.1.
- The run time charts on the overview load fast after the first load: each Puppetboard process keeps the run
  times per hour and asks PuppetDB again only for the last two hours. Before, every page load (also the automatic
  refresh) fetched the metrics of all reports of the last days, which took long on big fleets. A refresh while the
  first load is still running waits for it instead of starting over.
- The report lists on the node page and the reports page use the compact row height of the overview, so a
  report row fits on one line on desktop.
- Overview: the report book icon sits at the end of the Report cell instead of its own column, so the Report sort
  arrow is at the right edge of the table and phone rows are lower.

**Fixed**

- The run time chart data of an environment that does not exist answers 404 instead of adding a cache entry
  for every made-up environment name.

## [9.0.0](https://github.com/DennisPohlmann/puppetboard/tree/9.0.0) (2026-11-21)

**Added**

- Overview: two charts below the daily reports chart with the fastest, slowest and average catalog application
  and fact generation time of all agent runs per day (report metrics `time.catalog_application` and
  `time.fact_generation`).
- The daily reports chart and the run time charts switch between the last 24 hours (per hour, in local time)
  and the last days.
- MCP tool `get_current_time` and server instructions that explain the UTC timestamps and which come from the
  agent's clock, so assistants no longer report Puppet runs "in the future".
- API reference on `/api/v1/docs`: [Scalar](https://github.com/scalar/scalar) 1.77.0 renders `openapi.json`,
  shipped with Puppetboard (no CDN, no external fonts, no telemetry, no request sending, strict CSP).
  `API_DOCS = False` turns it off.

**Changed**

- Updated certifi to 2026.11.20, pydantic to 2.14.4, pydantic_core to 2.50.5 and PyYAML to 6.0.4.

**Fixed**

- The overview and node pages loaded the chart script twice, so every chart was drawn and fetched twice.
- The container image reads `QUERY_PRESETS_FILE` from the environment, so saved queries work there too.
- `pip install puppetboard-dp` requires gunicorn 24 or newer, the first release with the `-k asgi` worker.
- The systemd unit in the deployment docs also sets `Group=puppetboard`, and `useradd --user-group` creates it.
- The Apache example sends the same proxy headers and 60 s timeout as the nginx one.
- The SELinux labels in the deployment docs use the venv path of the install, `/opt/puppetboard`.
- The systemd setup in the deployment docs keeps all PuppetDB files in `/etc/puppetboard` and makes
  `settings.py` and `key.pem` readable for the group `puppetboard` only.
- The nginx and Apache examples say to use port 8088 for the Puppet-managed container.

**Removed**

- **Breaking:** WSGI is no longer supported: `puppetboard.asgi:app` (`gunicorn -k asgi`) is the only entry point. Setups with
  Apache mod_wsgi or `gunicorn puppetboard.app:app` switch to it, see [docs/Deployment-setups.md](docs/Deployment-setups.md).

## [8.2.1](https://github.com/DennisPohlmann/puppetboard/tree/8.2.1) (2026-11-19)

**Changed**

- `pip install puppetboard-dp` now installs gunicorn and the MCP dependencies, so web, API and MCP run with
  `gunicorn -k asgi puppetboard.asgi:app`. The extra `mcp` stays as an empty alias.

## [8.2.0](https://github.com/DennisPohlmann/puppetboard/tree/8.2.0) (2026-11-18)

First release of the fork DennisPohlmann/puppetboard, based on 8.1.0.

**New**

- Read-only JSON API under `/api/v1/` (`ENABLE_API`), documented as OpenAPI 3.1, see [docs/API.md](docs/API.md).
- Read-only MCP server under `/mcp` (`ENABLE_MCP`) on the ASGI entry point `puppetboard.asgi:app`.
- API and MCP follow the CIS API Security Guide and the CIS MCP Server Benchmark: input validation, limits,
  rate limit, audit log; authentication belongs in the reverse proxy.
- Published as `puppetboard-dp` on PyPI (Trusted Publishing) and as `ghcr.io/dennispohlmann/puppetboard`.
- Helm chart in `charts/puppetboard` and docker-compose examples in `docker-compose/` (Puppetboard only,
  for an existing PuppetDB).

**Changed**

- Container: official `python:3.15-alpine` pinned by digest, gunicorn ASGI worker, user `puppetboard` (uid 10001),
  port **8080** instead of 80, no compiler and no pip in the image.
- JavaScript libraries: DataTables 3.1.5, Buttons 4.1.3, Fomantic-UI 2.9.4 (Lato now bundled), jQuery 4.1.0,
  billboard.js 4.1.5, Moment.js 2.31.0, JSZip 3.10.2.
- Python dependencies updated; Python 3.12 to 3.15 supported.
- Faster pages with many nodes: facts overview, failures, inventory, nodes, daily chart; environment list cached
  for 60 s.
- Release tags are plain versions without `v` (e.g. `8.2.0`).

**Fixed**

- 500 instead of 404 for unknown URLs.
- XLSX export on the query page in offline mode (JSZip was not loaded).
- Certnames matched as regex in friendly error messages; client values could forge API audit log lines.
- Stored and reflected XSS: node data (facts, certnames, report logs, configuration version, event values) and
  URL parameters were rendered as HTML on several pages; now escaped everywhere.
- API and MCP served catalog resources while `ENABLE_CATALOG` was off.
- MCP rate limit and audit log could be keyed on a client-chosen X-Forwarded-For address.
- Release workflows publish only from tags on `main` that match the package version, after the unit tests.

**Removed**

- Docker Hub publishing, the OpenShift template, `setup.py`, `MANIFEST.in`, the Ruby changelog tooling and the
  CentOS 7 / Debian Jessie guides.

## [v8.1.0](https://github.com/voxpupuli/puppetboard/tree/v8.1.0) (2026-10-12)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v8.0.0...v8.1.0)

**Implemented enhancements:**

- Stacked/Split views [\#1418](https://github.com/voxpupuli/puppetboard/issues/1418)

**Fixed bugs:**

- fix split mode axes and curve overshoot on dailychart [\#1489](https://github.com/voxpupuli/puppetboard/pull/1489) ([vchepkov](https://github.com/vchepkov))

**Merged pull requests:**

- docs: document DAILY\_REPORTS\_CHART\_MODE and update supported python versions [\#1490](https://github.com/voxpupuli/puppetboard/pull/1490) ([vchepkov](https://github.com/vchepkov))
- build\(deps\): bump types-toml from 0.10.8.20240310 to 0.10.8.20260518 [\#1488](https://github.com/voxpupuli/puppetboard/pull/1488) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 13 updates [\#1487](https://github.com/voxpupuli/puppetboard/pull/1487) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.15.0rc2-alpine to 3.15.0rc3-alpine [\#1486](https://github.com/voxpupuli/puppetboard/pull/1486) ([dependabot[bot]](https://github.com/apps/dependabot))
- test: add mockey autospec enforcement and fix silent mock bugs [\#1434](https://github.com/voxpupuli/puppetboard/pull/1434) ([anisia19](https://github.com/anisia19))

## [v8.0.0](https://github.com/voxpupuli/puppetboard/tree/v8.0.0) (2026-10-09)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v7.0.4...v8.0.0)

**Breaking changes:**

- Drop EoL Python 3.11 support [\#1482](https://github.com/voxpupuli/puppetboard/pull/1482) ([bastelfreak](https://github.com/bastelfreak))
- Drop EoL python 3.10 support [\#1472](https://github.com/voxpupuli/puppetboard/pull/1472) ([bastelfreak](https://github.com/bastelfreak))
- Drop EoL python 3.9 support [\#1471](https://github.com/voxpupuli/puppetboard/pull/1471) ([bastelfreak](https://github.com/bastelfreak))

**Implemented enhancements:**

- update all dependencies [\#1484](https://github.com/voxpupuli/puppetboard/pull/1484) ([bastelfreak](https://github.com/bastelfreak))
- add ability to stack/split chart on dailychart for easier readability [\#1483](https://github.com/voxpupuli/puppetboard/pull/1483) ([rismoney](https://github.com/rismoney))
- nodes: add facts timestamp column and place it last [\#1431](https://github.com/voxpupuli/puppetboard/pull/1431) ([tparkercbn](https://github.com/tparkercbn))
- proposal: change icon to 8bit vox [\#1411](https://github.com/voxpupuli/puppetboard/pull/1411) ([d1nuc0m](https://github.com/d1nuc0m))

**Fixed bugs:**

- fix numerous sort issues relating to ip, disk and mem sizes [\#1409](https://github.com/voxpupuli/puppetboard/pull/1409) ([rismoney](https://github.com/rismoney))

**Merged pull requests:**

- build\(deps\): bump requests from 2.33.0 to 2.34.2 [\#1480](https://github.com/voxpupuli/puppetboard/pull/1480) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump pytest from 8.4.2 to 9.0.3 [\#1479](https://github.com/voxpupuli/puppetboard/pull/1479) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump requests from 2.32.5 to 2.33.0 [\#1478](https://github.com/voxpupuli/puppetboard/pull/1478) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps-dev\): bump filelock from 3.20.3 to 4.0.12 [\#1477](https://github.com/voxpupuli/puppetboard/pull/1477) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump pytest from 8.4.2 to 9.0.3 [\#1476](https://github.com/voxpupuli/puppetboard/pull/1476) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps-dev\): bump soupsieve from 2.6 to 2.9 [\#1475](https://github.com/voxpupuli/puppetboard/pull/1475) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps-dev\): bump filelock from 3.16.1 to 3.20.3 [\#1474](https://github.com/voxpupuli/puppetboard/pull/1474) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump requests from 2.32.5 to 2.33.0 [\#1473](https://github.com/voxpupuli/puppetboard/pull/1473) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v7.0.4](https://github.com/voxpupuli/puppetboard/tree/v7.0.4) (2026-10-08)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v7.0.3...v7.0.4)

**Fixed bugs:**

- Improve query\_pressets examples [\#1464](https://github.com/voxpupuli/puppetboard/pull/1464) ([smortex](https://github.com/smortex))

**Merged pull requests:**

- build\(deps\): bump the python group across 1 directory with 9 updates [\#1466](https://github.com/voxpupuli/puppetboard/pull/1466) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps-dev\): bump pygments from 2.18.0 to 2.20.0 [\#1459](https://github.com/voxpupuli/puppetboard/pull/1459) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.15.0b2-alpine to 3.15.0rc2-alpine [\#1457](https://github.com/voxpupuli/puppetboard/pull/1457) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v7.0.3](https://github.com/voxpupuli/puppetboard/tree/v7.0.3) (2026-10-08)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v7.0.2...v7.0.3)

**Fixed bugs:**

- Query form has issues with LocalStorage "selectedPresetIndex" when links to the query page are opened [\#1400](https://github.com/voxpupuli/puppetboard/issues/1400)

**Merged pull requests:**

- build\(deps\): bump the python group across 1 directory with 11 updates [\#1461](https://github.com/voxpupuli/puppetboard/pull/1461) ([dependabot[bot]](https://github.com/apps/dependabot))
- Fix filtering issue in failures tab [\#1456](https://github.com/voxpupuli/puppetboard/pull/1456) ([marek130](https://github.com/marek130))
- build\(deps\): bump python from 3.15.0b1-alpine to 3.15.0b2-alpine [\#1435](https://github.com/voxpupuli/puppetboard/pull/1435) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 2 updates [\#1433](https://github.com/voxpupuli/puppetboard/pull/1433) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump idna from 3.16 to 3.17 in the python group [\#1432](https://github.com/voxpupuli/puppetboard/pull/1432) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump idna from 3.15 to 3.16 in the python group [\#1430](https://github.com/voxpupuli/puppetboard/pull/1430) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump idna from 3.15 to 3.16 in the python group [\#1429](https://github.com/voxpupuli/puppetboard/pull/1429) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump packaging from 26.0 to 26.2 in the python group [\#1428](https://github.com/voxpupuli/puppetboard/pull/1428) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1427](https://github.com/voxpupuli/puppetboard/pull/1427) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump idna from 3.11 to 3.15 [\#1426](https://github.com/voxpupuli/puppetboard/pull/1426) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.15.0a8-alpine to 3.15.0b1-alpine [\#1424](https://github.com/voxpupuli/puppetboard/pull/1424) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 4 updates [\#1422](https://github.com/voxpupuli/puppetboard/pull/1422) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1420](https://github.com/voxpupuli/puppetboard/pull/1420) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.15.0a7-alpine to 3.15.0a8-alpine [\#1417](https://github.com/voxpupuli/puppetboard/pull/1417) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump pytest-cov from 7.0.0 to 7.1.0 in the python group [\#1410](https://github.com/voxpupuli/puppetboard/pull/1410) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 2 updates [\#1408](https://github.com/voxpupuli/puppetboard/pull/1408) ([dependabot[bot]](https://github.com/apps/dependabot))
- Improve color palette consistency [\#1406](https://github.com/voxpupuli/puppetboard/pull/1406) ([rismoney](https://github.com/rismoney))

## [v7.0.2](https://github.com/voxpupuli/puppetboard/tree/v7.0.2) (2026-03-19)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v7.0.1...v7.0.2)

**Implemented enhancements:**

- better support structured facts [\#960](https://github.com/voxpupuli/puppetboard/issues/960)
- save puppet queries/list [\#642](https://github.com/voxpupuli/puppetboard/issues/642)
- fix a bunch of dark mode color aesthetics: [\#1398](https://github.com/voxpupuli/puppetboard/pull/1398) ([rismoney](https://github.com/rismoney))

**Fixed bugs:**

- Fix Python 3.9 compatibility [\#1404](https://github.com/voxpupuli/puppetboard/pull/1404) ([yakatz](https://github.com/yakatz))
- fix query bug introduced on issue \#1400 [\#1401](https://github.com/voxpupuli/puppetboard/pull/1401) ([rismoney](https://github.com/rismoney))

**Closed issues:**

- Not showing some nodes in error [\#1402](https://github.com/voxpupuli/puppetboard/issues/1402)
- 7.0.0 structured facts not enumerating [\#1393](https://github.com/voxpupuli/puppetboard/issues/1393)

**Merged pull requests:**

- Release 7.0.2 [\#1405](https://github.com/voxpupuli/puppetboard/pull/1405) ([d1nuc0m](https://github.com/d1nuc0m))
- build\(deps\): bump the python group across 1 directory with 2 updates [\#1399](https://github.com/voxpupuli/puppetboard/pull/1399) ([dependabot[bot]](https://github.com/apps/dependabot))
- fix url prefix problem in facts.html [\#1394](https://github.com/voxpupuli/puppetboard/pull/1394) ([rismoney](https://github.com/rismoney))

## [v7.0.1](https://github.com/voxpupuli/puppetboard/tree/v7.0.1) (2026-03-13)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v7.0.0...v7.0.1)

**Fixed bugs:**

- Add misssing PyYAML dependency [\#1392](https://github.com/voxpupuli/puppetboard/pull/1392) ([yakatz](https://github.com/yakatz))

**Closed issues:**

- Missing module 'yaml' after upgrade to 7.0.0 [\#1391](https://github.com/voxpupuli/puppetboard/issues/1391)

**Merged pull requests:**

- build\(deps\): bump python from 3.15.0a6-alpine to 3.15.0a7-alpine [\#1390](https://github.com/voxpupuli/puppetboard/pull/1390) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v7.0.0](https://github.com/voxpupuli/puppetboard/tree/v7.0.0) (2026-03-12)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v6.0.1...v7.0.0)

This release of Puppetboard makes significant changes to the fact filtering views to support structured/nested facts.
Filtering structured facts is done in memory in this application instead of in the database query.
This has been tested, but could result in performance implications in large environments.
We would like to hear about performance (good and bad) in the [Performance Poll](https://github.com/orgs/voxpupuli/discussions/94).

**Breaking changes:**

- Add structured facts support with hierarchical display [\#1374](https://github.com/voxpupuli/puppetboard/pull/1374) ([rismoney](https://github.com/rismoney))

**Implemented enhancements:**

- The PUPPETBOARD\_URL\_PREFIX does not set flask's APPLICATION\_ROOT [\#1092](https://github.com/voxpupuli/puppetboard/issues/1092)
- Add OpenShift Template to build Puppetboard [\#1071](https://github.com/voxpupuli/puppetboard/issues/1071)
- Darkmode [\#1384](https://github.com/voxpupuli/puppetboard/pull/1384) ([rismoney](https://github.com/rismoney))
- Add Query Presets feature [\#1383](https://github.com/voxpupuli/puppetboard/pull/1383) ([rismoney](https://github.com/rismoney))
- Add UNRESPONSIVE\_HOURS parameter to OpenShift template. [\#1346](https://github.com/voxpupuli/puppetboard/pull/1346) ([bschonec](https://github.com/bschonec))
- Support nested facts in inventory view [\#1291](https://github.com/voxpupuli/puppetboard/pull/1291) ([nikolaik](https://github.com/nikolaik))

**Fixed bugs:**

- Inventory tab feature legacy facts [\#874](https://github.com/voxpupuli/puppetboard/issues/874)
- Resolve datetime deprecation warnings [\#1269](https://github.com/voxpupuli/puppetboard/pull/1269) ([emmanuel-ferdman](https://github.com/emmanuel-ferdman))
- Add APPLICATION\_ROOT to docker\_settings.py [\#1206](https://github.com/voxpupuli/puppetboard/pull/1206) ([HielkeJ](https://github.com/HielkeJ))

**Merged pull requests:**

- build\(deps\): bump the python group across 1 directory with 2 updates [\#1389](https://github.com/voxpupuli/puppetboard/pull/1389) ([dependabot[bot]](https://github.com/apps/dependabot))
- test: add Python 3.14 checks [\#1386](https://github.com/voxpupuli/puppetboard/pull/1386) ([d1nuc0m](https://github.com/d1nuc0m))
- template: add raw number to tooltip [\#1382](https://github.com/voxpupuli/puppetboard/pull/1382) ([rismoney](https://github.com/rismoney))
- build\(deps\): bump the python group across 1 directory with 2 updates [\#1381](https://github.com/voxpupuli/puppetboard/pull/1381) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump flask from 3.1.2 to 3.1.3 [\#1379](https://github.com/voxpupuli/puppetboard/pull/1379) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1378](https://github.com/voxpupuli/puppetboard/pull/1378) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.15.0a5-alpine to 3.15.0a6-alpine [\#1373](https://github.com/voxpupuli/puppetboard/pull/1373) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 3 updates [\#1370](https://github.com/voxpupuli/puppetboard/pull/1370) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1369](https://github.com/voxpupuli/puppetboard/pull/1369) ([dependabot[bot]](https://github.com/apps/dependabot))
- Fix development instructions [\#1366](https://github.com/voxpupuli/puppetboard/pull/1366) ([smortex](https://github.com/smortex))
- build\(deps\): bump werkzeug from 3.1.4 to 3.1.5 [\#1365](https://github.com/voxpupuli/puppetboard/pull/1365) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.4.20250809 to 2.32.4.20260107 [\#1364](https://github.com/voxpupuli/puppetboard/pull/1364) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump urllib3 from 2.6.2 to 2.6.3 [\#1363](https://github.com/voxpupuli/puppetboard/pull/1363) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250822 to 80.9.0.20251223 [\#1362](https://github.com/voxpupuli/puppetboard/pull/1362) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.4.20250809 to 2.32.4.20260107 [\#1361](https://github.com/voxpupuli/puppetboard/pull/1361) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250822 to 80.9.0.20251223 [\#1360](https://github.com/voxpupuli/puppetboard/pull/1360) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump pyparsing from 3.2.4 to 3.3.1 in the python group [\#1359](https://github.com/voxpupuli/puppetboard/pull/1359) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 8 updates [\#1358](https://github.com/voxpupuli/puppetboard/pull/1358) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.13.7-alpine to 3.14.2-alpine [\#1357](https://github.com/voxpupuli/puppetboard/pull/1357) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 10 updates [\#1350](https://github.com/voxpupuli/puppetboard/pull/1350) ([dependabot[bot]](https://github.com/apps/dependabot))
- Add most \(but not all\) parameters to the OpenShift template. [\#1347](https://github.com/voxpupuli/puppetboard/pull/1347) ([bschonec](https://github.com/bschonec))
- Cleanup github code scanning [\#1336](https://github.com/voxpupuli/puppetboard/pull/1336) ([bastelfreak](https://github.com/bastelfreak))
- build\(deps\): bump mypy from 1.18.1 to 1.18.2 in the python group [\#1334](https://github.com/voxpupuli/puppetboard/pull/1334) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 3 updates [\#1333](https://github.com/voxpupuli/puppetboard/pull/1333) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1332](https://github.com/voxpupuli/puppetboard/pull/1332) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.4.20250809 to 2.32.4.20250913 [\#1330](https://github.com/voxpupuli/puppetboard/pull/1330) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump mypy from 1.17.1 to 1.18.1 in the python group [\#1328](https://github.com/voxpupuli/puppetboard/pull/1328) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 2 updates [\#1327](https://github.com/voxpupuli/puppetboard/pull/1327) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 5 updates [\#1326](https://github.com/voxpupuli/puppetboard/pull/1326) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1324](https://github.com/voxpupuli/puppetboard/pull/1324) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 3 updates [\#1318](https://github.com/voxpupuli/puppetboard/pull/1318) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 3 updates [\#1317](https://github.com/voxpupuli/puppetboard/pull/1317) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250809 to 80.9.0.20250822 [\#1316](https://github.com/voxpupuli/puppetboard/pull/1316) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250809 to 80.9.0.20250822 [\#1315](https://github.com/voxpupuli/puppetboard/pull/1315) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump flask from 3.1.1 to 3.1.2 in the python group [\#1313](https://github.com/voxpupuli/puppetboard/pull/1313) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 4 updates [\#1312](https://github.com/voxpupuli/puppetboard/pull/1312) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.4.20250611 to 2.32.4.20250809 [\#1311](https://github.com/voxpupuli/puppetboard/pull/1311) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250801 to 80.9.0.20250809 [\#1310](https://github.com/voxpupuli/puppetboard/pull/1310) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 4 updates [\#1309](https://github.com/voxpupuli/puppetboard/pull/1309) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump python from 3.13-alpine to 3.13.7-alpine [\#1308](https://github.com/voxpupuli/puppetboard/pull/1308) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-setuptools from 80.9.0.20250801 to 80.9.0.20250809 [\#1307](https://github.com/voxpupuli/puppetboard/pull/1307) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.4.20250611 to 2.32.4.20250809 [\#1305](https://github.com/voxpupuli/puppetboard/pull/1305) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 10 updates [\#1303](https://github.com/voxpupuli/puppetboard/pull/1303) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 13 updates [\#1301](https://github.com/voxpupuli/puppetboard/pull/1301) ([dependabot[bot]](https://github.com/apps/dependabot))
- Document all environments option for `DEFAULT_ENVIRONMENT` [\#1298](https://github.com/voxpupuli/puppetboard/pull/1298) ([markeganfuller](https://github.com/markeganfuller))
- build\(deps\): bump types-setuptools from 80.3.0.20250505 to 80.4.0.20250511 in the python group across 1 directory [\#1281](https://github.com/voxpupuli/puppetboard/pull/1281) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 3 updates [\#1279](https://github.com/voxpupuli/puppetboard/pull/1279) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump flask from 3.1.0 to 3.1.1 in the pip group [\#1278](https://github.com/voxpupuli/puppetboard/pull/1278) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump flask from 3.1.0 to 3.1.1 in the pip group [\#1277](https://github.com/voxpupuli/puppetboard/pull/1277) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 4 updates [\#1274](https://github.com/voxpupuli/puppetboard/pull/1274) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.0.20250306 to 2.32.0.20250328 [\#1272](https://github.com/voxpupuli/puppetboard/pull/1272) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 6 updates [\#1270](https://github.com/voxpupuli/puppetboard/pull/1270) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 10 updates [\#1268](https://github.com/voxpupuli/puppetboard/pull/1268) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.0.20250306 to 2.32.0.20250328 [\#1263](https://github.com/voxpupuli/puppetboard/pull/1263) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 6 updates [\#1261](https://github.com/voxpupuli/puppetboard/pull/1261) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group across 1 directory with 2 updates [\#1256](https://github.com/voxpupuli/puppetboard/pull/1256) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.0.20241016 to 2.32.0.20250306 [\#1254](https://github.com/voxpupuli/puppetboard/pull/1254) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump types-requests from 2.32.0.20241016 to 2.32.0.20250306 [\#1253](https://github.com/voxpupuli/puppetboard/pull/1253) ([dependabot[bot]](https://github.com/apps/dependabot))
- build\(deps\): bump the python group with 5 updates [\#1252](https://github.com/voxpupuli/puppetboard/pull/1252) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 6 updates [\#1251](https://github.com/voxpupuli/puppetboard/pull/1251) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v6.0.1](https://github.com/voxpupuli/puppetboard/tree/v6.0.1) (2025-02-13)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v6.0.0...v6.0.1)

There were some pipeline issues for the 6.0.0, so it's not available on pypi. The 6.0.1 release is almost identical, it just updates some dependencies and switches to poetry (which fixed the CI).

**Closed issues:**

- Unable to establish SSL connection to PuppetDB [\#1236](https://github.com/voxpupuli/puppetboard/issues/1236)

**Merged pull requests:**

- Bump coverage from 7.6.9 to 7.6.12 in the python group [\#1244](https://github.com/voxpupuli/puppetboard/pull/1244) ([dependabot[bot]](https://github.com/apps/dependabot))
- Release 6.0.1 [\#1242](https://github.com/voxpupuli/puppetboard/pull/1242) ([rwaffen](https://github.com/rwaffen))
- Bump the python group across 1 directory with 7 updates [\#1241](https://github.com/voxpupuli/puppetboard/pull/1241) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 12 updates [\#1239](https://github.com/voxpupuli/puppetboard/pull/1239) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump jinja2 from 3.1.4 to 3.1.5 in the pip group [\#1224](https://github.com/voxpupuli/puppetboard/pull/1224) ([dependabot[bot]](https://github.com/apps/dependabot))
- Add a test build to CI [\#1214](https://github.com/voxpupuli/puppetboard/pull/1214) ([jstraw](https://github.com/jstraw))
- Make pyproject.toml the source of version [\#1213](https://github.com/voxpupuli/puppetboard/pull/1213) ([jstraw](https://github.com/jstraw))
- Convert to pyproject.toml/poetry [\#1212](https://github.com/voxpupuli/puppetboard/pull/1212) ([jstraw](https://github.com/jstraw))
- Bump the python group across 1 directory with 4 updates [\#1210](https://github.com/voxpupuli/puppetboard/pull/1210) ([dependabot[bot]](https://github.com/apps/dependabot))
- Adding OpenShift Template [\#1070](https://github.com/voxpupuli/puppetboard/pull/1070) ([bschonec](https://github.com/bschonec))

## [v6.0.0](https://github.com/voxpupuli/puppetboard/tree/v6.0.0) (2024-11-26)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v5.4.0...v6.0.0)

**Breaking changes:**

- Drop support for python 3.8 [\#1184](https://github.com/voxpupuli/puppetboard/pull/1184) ([TheMeier](https://github.com/TheMeier))

**Implemented enhancements:**

- Add support for python 3.13 [\#1186](https://github.com/voxpupuli/puppetboard/pull/1186) ([TheMeier](https://github.com/TheMeier))
- Add official support for Python 3.12 [\#1084](https://github.com/voxpupuli/puppetboard/pull/1084) ([gdubicki](https://github.com/gdubicki))
- try to group dependabot updates together [\#1067](https://github.com/voxpupuli/puppetboard/pull/1067) ([rwaffen](https://github.com/rwaffen))

**Fixed bugs:**

- Sort kernelrelease fact [\#1139](https://github.com/voxpupuli/puppetboard/pull/1139) ([ArthurWuTW](https://github.com/ArthurWuTW))
- Align structured facts with tops of cells [\#1086](https://github.com/voxpupuli/puppetboard/pull/1086) ([yakatz](https://github.com/yakatz))
- Don't run app as root in Docker container [\#1085](https://github.com/voxpupuli/puppetboard/pull/1085) ([gdubicki](https://github.com/gdubicki))

**Merged pull requests:**

- Bump the python group across 1 directory with 4 updates [\#1201](https://github.com/voxpupuli/puppetboard/pull/1201) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.32.0.20240712 to 2.32.0.20241016 [\#1188](https://github.com/voxpupuli/puppetboard/pull/1188) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 20 updates [\#1185](https://github.com/voxpupuli/puppetboard/pull/1185) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 71.1.0.20240726 to 71.1.0.20240806 [\#1142](https://github.com/voxpupuli/puppetboard/pull/1142) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 2 updates [\#1141](https://github.com/voxpupuli/puppetboard/pull/1141) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 4 updates [\#1138](https://github.com/voxpupuli/puppetboard/pull/1138) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.32.0.20240622 to 2.32.0.20240712 [\#1132](https://github.com/voxpupuli/puppetboard/pull/1132) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 3 updates [\#1131](https://github.com/voxpupuli/puppetboard/pull/1131) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 3 updates [\#1126](https://github.com/voxpupuli/puppetboard/pull/1126) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.32.0.20240602 to 2.32.0.20240622 [\#1121](https://github.com/voxpupuli/puppetboard/pull/1121) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.5.3 to 7.5.4 in the python group [\#1120](https://github.com/voxpupuli/puppetboard/pull/1120) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump urllib3 from 2.2.1 to 2.2.2 in the python group [\#1119](https://github.com/voxpupuli/puppetboard/pull/1119) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump bandit from 1.7.8 to 1.7.9 in the python group [\#1116](https://github.com/voxpupuli/puppetboard/pull/1116) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group across 1 directory with 15 updates [\#1114](https://github.com/voxpupuli/puppetboard/pull/1114) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump gunicorn from 21.2.0 to 22.0.0 in the pip group [\#1089](https://github.com/voxpupuli/puppetboard/pull/1089) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.20240403 to 2.31.0.20240406 [\#1088](https://github.com/voxpupuli/puppetboard/pull/1088) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 69.2.0.20240317 to 69.5.0.20240415 in the python group [\#1087](https://github.com/voxpupuli/puppetboard/pull/1087) ([dependabot[bot]](https://github.com/apps/dependabot))
- Update README [\#1082](https://github.com/voxpupuli/puppetboard/pull/1082) ([gdubicki](https://github.com/gdubicki))
- Bump idna from 3.6 to 3.7 [\#1081](https://github.com/voxpupuli/puppetboard/pull/1081) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group with 3 updates [\#1080](https://github.com/voxpupuli/puppetboard/pull/1080) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group with 2 updates [\#1076](https://github.com/voxpupuli/puppetboard/pull/1076) ([dependabot[bot]](https://github.com/apps/dependabot))
- Also group major updates [\#1074](https://github.com/voxpupuli/puppetboard/pull/1074) ([rwaffen](https://github.com/rwaffen))
- Bump types-requests from 2.31.0.20240218 to 2.31.0.20240403 [\#1073](https://github.com/voxpupuli/puppetboard/pull/1073) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump the python group with 9 updates [\#1072](https://github.com/voxpupuli/puppetboard/pull/1072) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-toml from 0.10.8.7 to 0.10.8.20240310 [\#1059](https://github.com/voxpupuli/puppetboard/pull/1059) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 8.0.2 to 8.1.0 [\#1051](https://github.com/voxpupuli/puppetboard/pull/1051) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 69.1.0.20240301 to 69.1.0.20240302 [\#1050](https://github.com/voxpupuli/puppetboard/pull/1050) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v5.4.0](https://github.com/voxpupuli/puppetboard/tree/v5.4.0) (2024-03-01)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v5.3.0...v5.4.0)

**Merged pull requests:**

- Bump types-setuptools from 69.0.0.20240125 to 69.1.0.20240301 [\#1048](https://github.com/voxpupuli/puppetboard/pull/1048) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pylint from 3.0.3 to 3.1.0 [\#1043](https://github.com/voxpupuli/puppetboard/pull/1043) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.4.1 to 7.4.3 [\#1042](https://github.com/voxpupuli/puppetboard/pull/1042) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 8.0.0 to 8.0.2 [\#1041](https://github.com/voxpupuli/puppetboard/pull/1041) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump typing-extensions from 4.9.0 to 4.10.0 [\#1040](https://github.com/voxpupuli/puppetboard/pull/1040) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.20240125 to 2.31.0.20240218 [\#1036](https://github.com/voxpupuli/puppetboard/pull/1036) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump urllib3 from 2.2.0 to 2.2.1 [\#1033](https://github.com/voxpupuli/puppetboard/pull/1033) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v5.3.0](https://github.com/voxpupuli/puppetboard/tree/v5.3.0) (2024-02-07)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v5.2.0...v5.3.0)

**Implemented enhancements:**

- Add favicon to radiator [\#1023](https://github.com/voxpupuli/puppetboard/pull/1023) ([surdaft](https://github.com/surdaft))

**Merged pull requests:**

- Bump markupsafe from 2.1.3 to 2.1.5 [\#1022](https://github.com/voxpupuli/puppetboard/pull/1022) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask from 2.3.3 to 3.0.2 [\#1021](https://github.com/voxpupuli/puppetboard/pull/1021) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump certifi from 2023.11.17 to 2024.2.2 [\#1019](https://github.com/voxpupuli/puppetboard/pull/1019) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump urllib3 from 2.1.0 to 2.2.0 [\#1016](https://github.com/voxpupuli/puppetboard/pull/1016) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 7.4.4 to 8.0.0 [\#1015](https://github.com/voxpupuli/puppetboard/pull/1015) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.4.0 to 7.4.1 [\#1014](https://github.com/voxpupuli/puppetboard/pull/1014) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 69.0.0.20240115 to 69.0.0.20240125 [\#1012](https://github.com/voxpupuli/puppetboard/pull/1012) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.20240106 to 2.31.0.20240125 [\#1011](https://github.com/voxpupuli/puppetboard/pull/1011) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump bandit from 1.7.6 to 1.7.7 [\#1009](https://github.com/voxpupuli/puppetboard/pull/1009) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump beautifulsoup4 from 4.12.2 to 4.12.3 [\#1006](https://github.com/voxpupuli/puppetboard/pull/1006) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 69.0.0.0 to 69.0.0.20240115 [\#1003](https://github.com/voxpupuli/puppetboard/pull/1003) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump jinja2 from 3.1.2 to 3.1.3 [\#1002](https://github.com/voxpupuli/puppetboard/pull/1002) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump wtforms from 3.1.1 to 3.1.2 [\#1000](https://github.com/voxpupuli/puppetboard/pull/1000) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.8 to 2.31.0.20240106 [\#999](https://github.com/voxpupuli/puppetboard/pull/999) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 7.4.3 to 7.4.4 [\#997](https://github.com/voxpupuli/puppetboard/pull/997) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.3.3 to 7.4.0 [\#996](https://github.com/voxpupuli/puppetboard/pull/996) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump mypy from 1.7.1 to 1.8.0 [\#995](https://github.com/voxpupuli/puppetboard/pull/995) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v5.2.0](https://github.com/voxpupuli/puppetboard/tree/v5.2.0) (2024-01-17)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v5.1.0...v5.2.0)

**Implemented enhancements:**

- Update README for SECRET\_KEY and SSL Setup [\#985](https://github.com/voxpupuli/puppetboard/pull/985) ([tuxmea](https://github.com/tuxmea))

**Fixed bugs:**

- Facts only showing RedHat [\#961](https://github.com/voxpupuli/puppetboard/issues/961)

**Closed issues:**

- Make it More Apparent that SECRET\_KEY cannot be blank [\#978](https://github.com/voxpupuli/puppetboard/issues/978)

**Merged pull requests:**

- also push to hub.docker.com [\#1004](https://github.com/voxpupuli/puppetboard/pull/1004) ([rwaffen](https://github.com/rwaffen))
- Bump coverage from 7.3.2 to 7.3.3 [\#993](https://github.com/voxpupuli/puppetboard/pull/993) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pylint from 3.0.2 to 3.0.3 [\#992](https://github.com/voxpupuli/puppetboard/pull/992) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump bandit from 1.7.5 to 1.7.6 [\#991](https://github.com/voxpupuli/puppetboard/pull/991) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump typing-extensions from 4.8.0 to 4.9.0 [\#990](https://github.com/voxpupuli/puppetboard/pull/990) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump idna from 3.4 to 3.6 [\#987](https://github.com/voxpupuli/puppetboard/pull/987) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump certifi from 2023.7.22 to 2023.11.17 [\#986](https://github.com/voxpupuli/puppetboard/pull/986) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 68.2.0.0 to 69.0.0.0 [\#984](https://github.com/voxpupuli/puppetboard/pull/984) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump mypy from 1.6.1 to 1.7.1 [\#981](https://github.com/voxpupuli/puppetboard/pull/981) ([dependabot[bot]](https://github.com/apps/dependabot))
- README: note that `SECRET_KEY` can't be empty [\#979](https://github.com/voxpupuli/puppetboard/pull/979) ([kenyon](https://github.com/kenyon))
- Bump urllib3 from 2.0.7 to 2.1.0 [\#977](https://github.com/voxpupuli/puppetboard/pull/977) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask-apscheduler from 1.13.0 to 1.13.1 [\#974](https://github.com/voxpupuli/puppetboard/pull/974) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump wtforms from 3.1.0 to 3.1.1 [\#973](https://github.com/voxpupuli/puppetboard/pull/973) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump charset-normalizer from 3.3.1 to 3.3.2 [\#972](https://github.com/voxpupuli/puppetboard/pull/972) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 7.4.2 to 7.4.3 [\#971](https://github.com/voxpupuli/puppetboard/pull/971) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump werkzeug from 3.0.0 to 3.0.1 [\#970](https://github.com/voxpupuli/puppetboard/pull/970) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pylint from 3.0.1 to 3.0.2 [\#968](https://github.com/voxpupuli/puppetboard/pull/968) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump charset-normalizer from 3.3.0 to 3.3.1 [\#967](https://github.com/voxpupuli/puppetboard/pull/967) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest-mock from 3.11.1 to 3.12.0 [\#966](https://github.com/voxpupuli/puppetboard/pull/966) ([dependabot[bot]](https://github.com/apps/dependabot))
- Add link to C3.js documentation [\#965](https://github.com/voxpupuli/puppetboard/pull/965) ([mpesari](https://github.com/mpesari))
- Bump mypy from 1.6.0 to 1.6.1 [\#964](https://github.com/voxpupuli/puppetboard/pull/964) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump urllib3 from 2.0.6 to 2.0.7 [\#962](https://github.com/voxpupuli/puppetboard/pull/962) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump mypy from 1.5.1 to 1.6.0 [\#958](https://github.com/voxpupuli/puppetboard/pull/958) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump wtforms from 3.0.1 to 3.1.0 [\#957](https://github.com/voxpupuli/puppetboard/pull/957) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v5.1.0](https://github.com/voxpupuli/puppetboard/tree/v5.1.0) (2023-10-08)

[Full Changelog](https://github.com/voxpupuli/puppetboard/compare/v5.0.0...v5.1.0)

**Merged pull requests:**

- pypuppetdb: Update 3.1.0-\>3.2.0 [\#954](https://github.com/voxpupuli/puppetboard/pull/954) ([bastelfreak](https://github.com/bastelfreak))
- Bump python from 3.11-alpine to 3.12-alpine [\#953](https://github.com/voxpupuli/puppetboard/pull/953) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask-caching from 2.0.2 to 2.1.0 [\#952](https://github.com/voxpupuli/puppetboard/pull/952) ([dependabot[bot]](https://github.com/apps/dependabot))
- CI: Run on PRs and merges; Add dependabot for Dockerfile [\#951](https://github.com/voxpupuli/puppetboard/pull/951) ([bastelfreak](https://github.com/bastelfreak))
- Bump pytest-pylint from 0.19.0 to 0.21.0 [\#950](https://github.com/voxpupuli/puppetboard/pull/950) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pylint from 2.17.7 to 3.0.1 [\#949](https://github.com/voxpupuli/puppetboard/pull/949) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.7 to 2.31.0.8 [\#948](https://github.com/voxpupuli/puppetboard/pull/948) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.3.1 to 7.3.2 [\#947](https://github.com/voxpupuli/puppetboard/pull/947) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump urllib3 from 2.0.4 to 2.0.6 [\#945](https://github.com/voxpupuli/puppetboard/pull/945) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump werkzeug from 2.3.7 to 3.0.0 [\#944](https://github.com/voxpupuli/puppetboard/pull/944) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump charset-normalizer from 3.2.0 to 3.3.0 [\#943](https://github.com/voxpupuli/puppetboard/pull/943) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump packaging from 23.1 to 23.2 [\#941](https://github.com/voxpupuli/puppetboard/pull/941) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pylint from 2.17.5 to 2.17.7 [\#940](https://github.com/voxpupuli/puppetboard/pull/940) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask-wtf from 1.1.1 to 1.2.1 [\#939](https://github.com/voxpupuli/puppetboard/pull/939) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-requests from 2.31.0.2 to 2.31.0.7 [\#938](https://github.com/voxpupuli/puppetboard/pull/938) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump zipp from 3.16.2 to 3.17.0 [\#932](https://github.com/voxpupuli/puppetboard/pull/932) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask-apscheduler from 1.12.4 to 1.13.0 [\#931](https://github.com/voxpupuli/puppetboard/pull/931) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump typing-extensions from 4.7.1 to 4.8.0 [\#930](https://github.com/voxpupuli/puppetboard/pull/930) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 7.4.1 to 7.4.2 [\#928](https://github.com/voxpupuli/puppetboard/pull/928) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 68.1.0.1 to 68.2.0.0 [\#927](https://github.com/voxpupuli/puppetboard/pull/927) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.3.0 to 7.3.1 [\#926](https://github.com/voxpupuli/puppetboard/pull/926) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest from 7.4.0 to 7.4.1 [\#924](https://github.com/voxpupuli/puppetboard/pull/924) ([dependabot[bot]](https://github.com/apps/dependabot))
- update gha [\#923](https://github.com/voxpupuli/puppetboard/pull/923) ([rwaffen](https://github.com/rwaffen))
- Bump types-setuptools from 68.1.0.0 to 68.1.0.1 [\#922](https://github.com/voxpupuli/puppetboard/pull/922) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump flask from 2.2.5 to 2.3.3 [\#920](https://github.com/voxpupuli/puppetboard/pull/920) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump click from 8.1.6 to 8.1.7 [\#919](https://github.com/voxpupuli/puppetboard/pull/919) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump mypy from 1.5.0 to 1.5.1 [\#918](https://github.com/voxpupuli/puppetboard/pull/918) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest-randomly from 3.14.0 to 3.15.0 [\#917](https://github.com/voxpupuli/puppetboard/pull/917) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump types-setuptools from 68.0.0.3 to 68.1.0.0 [\#916](https://github.com/voxpupuli/puppetboard/pull/916) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pytest-randomly from 3.13.0 to 3.14.0 [\#915](https://github.com/voxpupuli/puppetboard/pull/915) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump werkzeug from 2.3.6 to 2.3.7 [\#914](https://github.com/voxpupuli/puppetboard/pull/914) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump coverage from 7.2.7 to 7.3.0 [\#913](https://github.com/voxpupuli/puppetboard/pull/913) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump mypy from 1.4.1 to 1.5.0 [\#911](https://github.com/voxpupuli/puppetboard/pull/911) ([dependabot[bot]](https://github.com/apps/dependabot))
- Bump pyparsing from 3.1.0 to 3.1.1 [\#910](https://github.com/voxpupuli/puppetboard/pull/910) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v5.0.0](https://github.com/voxpupuli/puppetboard/tree/v5.0.0) (2023-07-27)

* Stop setting `SECRET_KEY` value to a random string by default. This has caused issues in deployments with more than one app replica or when the app was restarted. Please set this to your own long, random string, **the same for each application replica**. Implements [#721](https://github.com/voxpupuli/puppetboard/issues/721).
* Drop support for Python 3.7 (end-of-life in June 2023). PR [#899](https://github.com/voxpupuli/puppetboard/pull/899)
* Fix broken links in Classes view. PR [#868](https://github.com/voxpupuli/puppetboard/pull/868), fixes [#816](https://github.com/voxpupuli/puppetboard/issues/816).
* Fix if fact is `None` (default for full node view). PR [#908](https://github.com/voxpupuli/puppetboard/pull/908), fixes [#907](https://github.com/voxpupuli/puppetboard/issues/907).
* Dependencies update.

Thanks to the following contributors of this release:
* [Louis Charreau](https://github.com/lcharreau)
* [Yehuda Katz](https://github.com/yakatz)

4.3.0
-----

* Add new **Classes** view. This view lists the Puppet classes that have had at least one of their resources changed (event). ([#799](https://github.com/voxpupuli/puppetboard/pull/799)).

Big thanks to [Louis Charreau](https://github.com/lcharreau) who contributed the above feature!

4.2.6
-----

* Fix auto-resize in the Radiator view in offline mode  ([#718](https://github.com/voxpupuli/puppetboard/issues/718)).

Thanks to [René Hernandez 2nd](https://github.com/REHICode) who contributed to this release!

4.2.5
-----

* **Really** fix starting the app when the SECRET_KEY is set to `bytes` instead of `str`. ([#741](https://github.com/voxpupuli/puppetboard/issues/741)).

4.2.4
-----

* Fix starting the app when the SECRET_KEY is set to `bytes` instead of `str`. ([#741](https://github.com/voxpupuli/puppetboard/issues/741)).

4.2.3
-----

* Sort 'uptime' fact values correctly again - it was fixed in v3.4.0 but got broken in v4.1.0 ([#469](https://github.com/voxpupuli/puppetboard/issues/469)).

4.2.2
-----
* Showing debug messages using a different color than the error messages in the Logs of the Report view. (PR [#725](https://github.com/voxpupuli/puppetboard/pull/725))   
* Start warning that the default SECRET_KET will not be provided starting with Puppetboard 5.x - see issue [#721](https://github.com/voxpupuli/puppetboard/issues/721) for more info. (PR [#726](https://github.com/voxpupuli/puppetboard/pull/726)) 

Thanks to the contributor of this release, [Shawn Toffel](https://github.com/shawntoffel)!

4.2.1
-----
* Fix `LOCALISE_TIMESTAMP = False` and document how it works. ([#461](https://github.com/voxpupuli/puppetboard/issues/461))

4.2.0
-----
* Confirm support for Python 3.11 (final), switch the Docker image to use that version of Python.

4.1.2
-----
* Fixed incompatibility with Python 3.7 that has occurred at least in the tests (regression introduced in 4.1.1). ([#720](https://github.com/voxpupuli/puppetboard/pull/720))

4.1.1
-----
* Fixed showing facts with graph (regression introduced in 4.1.0). ([#719](https://github.com/voxpupuli/puppetboard/issues/719))

4.1.0
-----
* Show configurable favorite environments immediately after the "All Environments" in the dropdown. ([#705](https://github.com/voxpupuli/puppetboard/pull/705))
* Automatic OS values for Linux, macOS and Windows nodes in the Inventory view. Customizable Inventory fact values using Jinja templates. PR [#712](https://github.com/voxpupuli/puppetboard/pull/712), fixes [#485](https://github.com/voxpupuli/puppetboard/issues/485).
* Big upgrade of the frontend dependencies, including migration to their maintained forks in a few cases (Semantic UI → Fomantic UI, c3.js → billboard.js). ([#708](https://github.com/voxpupuli/puppetboard/pull/708))

Very big thanks to [Melchior NOGUES](https://github.com/melck) who did most of the development for this release!

4.0.5
-----
(4.0.4 was a partially incorrect release. Please use 4.0.5 instead.)

* Fix Puppetboard not starting on PE PuppetDB. ([#711](https://github.com/voxpupuli/puppetboard/issues/711))

4.0.3
-----

* Make facts with integer values which are strings internally findable. ([#706](https://github.com/voxpupuli/puppetboard/issues/706))

Thanks to [Stephen Ryan](https://github.com/ryaner) who contributed to this release!

4.0.2
-----

* Make the app work when installed from the git repo, f.e. using the [puppet-puppetboard module](https://github.com/voxpupuli/puppet-puppetboard). ([#704](https://github.com/voxpupuli/puppetboard/issues/704)).

4.0.1
-----

* Fix the Docker image - make the app start again. ([#701](https://github.com/voxpupuli/puppetboard/issues/701)).
* Remove border-radius from the top menu to make it appear more clearly anchored to the page. ([#699](https://github.com/voxpupuli/puppetboard/pull/699))

Thanks to [Marcel Deglau](https://github.com/promarcel) who contributed to this release!

4.0.0
-----

This is mostly a maintenance release.

The major version is bumped because of:
* dropped support for PuppetDBs < 5.2.0 (Puppet 4 has reached its end-of-life in October 2018),
* dropped support for Python 3.6 (end-of-life in December 2021).

There might be some performance improvements thanks to the upgrade of the core dependencies - Flask, Jinja2, Werkzeug etc.

Additional improvements:
* Set custom user-agent header that will make troubleshooting easier.

3.6.1
-----

* Stop modifying the query response for showing as JSON (fixes [#695](https://github.com/voxpupuli/puppetboard/issues/695), PR [#696](https://github.com/voxpupuli/puppetboard/pull/696)).

3.6.0
-----

* Show user-friendly error message when there's a problem with connecting to the PuppetDB and just zeros instead of HTTP 404 when the PuppetDB is just yet empty ([PR #692](https://github.com/voxpupuli/puppetboard/pull/692), 
* Add a healthcheck to the Docker image ([PR #690](https://github.com/voxpupuli/puppetboard/pull/690)),
* Fix Failures view when there are no logs ([PR #693](https://github.com/voxpupuli/puppetboard/pull/693)).

Thanks to the following contributors of this release: [@ArthurWuTW](https://github.com/ArthurWuTW), [@jcpunk](https://github.com/jcpunk), [@carlosduelo](https://github.com/carlosduelo).

3.5.1
-----

* Fixed friendly error message toggle (when there is no env in the URL) ([#688](https://github.com/voxpupuli/puppetboard/issues/688)).

3.5.0
-----

* **Report** view improvements:
  * show Logs before Events as they are more useful,
  * show different, arguably more useful columns in Logs by default,
  * allow showing messages in a "friendly" mode (like in Failures view),
  * make Logs and Events filterable,
  * don't force column sizes for a better, automatic content layout,
  * use fixed-width font where it makes more sense,
* Fix mixed up normal and OFFLINE_MODE for Query view.

3.4.2
-----

* Fix auto-resize in radiator view,
* Fix Query tab cannot be disabled on Docker
* Removed unused import in setup.py,

Thanks to the following contributors of this release: [@vilhelmprytz](https://github.com/vilhelmprytz), [@ldumont](https://github.com/ldumont), [@allan-reynolds](https://github.com/allan-reynolds).

3.4.1
-----

* Fixed broken PyPI package ([#677](https://github.com/voxpupuli/puppetboard/issues/677)).
* Made the ToC links work when the README is displayed as the description in PyPI.

Thanks to the following contributors of this release: [@Rewerson](https://github.com/Rewerson), [@vchepkov](https://github.com/vchepkov).

3.4.0
-----

* **Query** view improvements:
  * Make the result clickable if a certname is in it ([#652](https://github.com/voxpupuli/puppetboard/pull/652)).
  * UX improvements: show the number of results, show a user-friendly error in case of a PQL syntax error, show a warning on empty result, use fixed-width font for matching the query with the possible error message, remove useless 'Cancel' button. ([#653](https://github.com/voxpupuli/puppetboard/pull/653)).
  * Add 'Download as CSV' and 'Download as XLSX' to the results ([#654](https://github.com/voxpupuli/puppetboard/pull/654)).
  * Make the result shareable using URL ([#657](https://github.com/voxpupuli/puppetboard/pull/657)).
* New **Failures** view for showing the first error/failed resource for all nodes with a failed puppet run. It can show both "friendly" and raw error messages ([#662](https://github.com/voxpupuli/puppetboard/pull/662)).
* Sort 'uptime' fact values correctly ([#591](https://github.com/voxpupuli/puppetboard/pull/591)).
* Visual tweaks ([#667](https://github.com/voxpupuli/puppetboard/pull/667)).
* Improvements for running with Docker:
  * Configurable binding host in Dockerfile ([#660](https://github.com/voxpupuli/puppetboard/pull/660)).
  * Allow passing PuppetDB certificates via environment variables when using Docker, in base64 encoding or not ([#671](https://github.com/voxpupuli/puppetboard/pull/671)).
  * Add Puppet code for running Puppetboard using Docker into the README ([#672](https://github.com/voxpupuli/puppetboard/pull/672)).
* Add missing fonts and icons to the PyPI package ([#666](https://github.com/voxpupuli/puppetboard/pull/666)).
* Refactoring: split views into separate files ([#665](https://github.com/voxpupuli/puppetboard/pull/665)).
* Update many dependencies.

✨ Thanks to the following contributors of this release: [@djluo](https://github.com/djluo), [@GermanG](https://github.com/GermanG), [@jgrammen-agilitypr](https://github.com/jgrammen-agilitypr), [@SeanHood](https://github.com/SeanHood), [@tuxmea](https://github.com/tuxmea), [@qhess34](https://github.com/qhess34)! 🌟

3.3.0
-----

* **Show structured facts as pretty-formatted, syntax-highlighted JSON.** Works on Node view and Facts view. Colors meaning are as follows: orange - number, blue - boolean, green - dict's key name. Implements [#83](https://github.com/voxpupuli/puppetboard/issues/83).
* Fix getting nodes with non-string fact values ([#612](https://github.com/voxpupuli/puppetboard/issues/612)).
* Fix missing trailing 'u' character in facts with hashes ([#567](https://github.com/voxpupuli/puppetboard/issues/567)).
* Add favicon ([#650](https://github.com/voxpupuli/puppetboard/pull/650))

3.2.0
-----

* Add from/till filter for reports (issue [#625](https://github.com/voxpupuli/puppetboard/issues/625), PR [#625](https://github.com/voxpupuli/puppetboard/pull/638))
* Remove tabs for disabled features (issue [#627](https://github.com/voxpupuli/puppetboard/issues/627), PR [#636](https://github.com/voxpupuli/puppetboard/pull/636))
* Add support for FreeBSD ([#628](https://github.com/voxpupuli/puppetboard/pull/628))
* Add support for Python 3.10 ([#637](https://github.com/voxpupuli/puppetboard/pull/637))

Thanks to [@smortex](https://github.com/smortex) and [@sebastianrakel](https://github.com/sebastianrakel) for their contributions!

3.1.0
-----

* Improve facts columns balancing (#618)
* Allow to toggle checkboxes by clicking their label (#617)
* Add support for Python 3.9 (#619)
* pypuppetdb: raise version requirement `>=2.4.0.rc1` because
  we need it for Python 3.9 support

3.0.0
-----

This is a bugfix and maintenance release. The major version is bumped 
because of the Python 3.5 support drop.
 
Features:

* Change the default sort order of facts table to a-z,
  instead of z-a (#572)
* Revamp the README (#601)

Bugfixes:

* Fix noop class in _macros.html (#588)
* Fix listing nodes with boolean fact values (#583)
* Fix auto-resize in radiator view (#605)
* Fix issue with no render when facts are empty (#607)

Other:

* Drop Python 3.5 support (#593)
* Update jQuery to 3.5.1 (#592)
* Manage any other exception for get_or_abort (#606)
* Improve getting resources from CDN (#609)  
* Migrate from Travis to GitHub Actions (#604)

2.2.0
-----

* Fix default table sort (#444)
* Use a select for endpoint select in query (#575)
* Surround multiline messages with <pre> in reports (#576)
* Fix CI builds by requiring pytest >= 4.6 (#577)
* Add noop column in overview and nodes (#584)
* Add title to events labels in overview and nodes (#585)

2.1.2
----

* Puppet DB 5.2.13 requires v2 metrics

2.1.1
-----

* Added support for new metrics API `v2` on PuppetDB >= `5.3.11` and < `6.0.0` (#558)
* Added Python 3.5 back into test matrix (#559)
* Fixed bug in `dailyreport.js` that caused it not to render when served under a non-default virtual host (#557)

2.1.0
-----

* Fixed Puppetboard's usage for the new metrics v2 API both on the home page for computing the average resources/node and the `Metrics` listing page. This change now supports the changes in PuppetDB >= 6.9.1 (https://puppet.com/security/cve/CVE-2020-7943/)
* Added backwards compatability support for both the metric `v1` and `v2` endpoints
  depending on the version of the server. Any PuppetDB >= `6.9.1` will be queried with
  the `v2` endpoint automatically (because `v1` is disabled from here forward). Any
  PuppetDB <= `6.9.0` will use `v1`.
* pypuppetdb: raise version requirement `>=2.1.0` because changes were needed in this library to support the metrics v2 fixes.
* app.py: Added python2 backwards compatability fix for importing `urllib`.

2.0.0
----

* Dockerfile: Switch to python:3.7-alpine image
* pypuppetdb: raise version requirement `>=1.2.0` to `>=2.0.0`
* Drop support for python2.7 and python3.5 & Add python3.8 to buildmatrix
* Upgrade of tests requirements + resolving current deprecation warnings
* Ignore facts environment for compatibility and performance
* Adding mypy + Cleanup + CommonMark upgrade to 0.9.1
* Update docker and fix coveralls not running.
* Cast inventory data toString

1.1.0
-----

* Move to Python 3.6 for Docker
* Fix problem loading daily chart on node page
* fix gunicorn parameter and allow to define workers in docker
* Add feature for better performance in big Puppet envs
* bundle requirements.txt for tests and docker

1.0.0
-----

* CI enhancements
* Allow to configure which PuppetDB endpoints are allowed
* Update c3 to 4.22
* Add basic health check endpoint
* Allow to force the PuppetDB connection protocol
* Update jquery-tablesort to 0.0.11
* Fix bug breaking date/time sort
* Fix formatvalue for list of dicts
* Modify date sort to handle failed
* Include template files for altering Semantic css and Google fonts
* Make 320px the max width for columns
* If query is None don't perform add on it
* Query using producer\_timestamp index vs. start\_time
* Add missing components for building source packages
* Add support for URL prefixes to Docker image

0.3.0
-----

* Core UI Rework
* Update to pypuppetdb 0.3.3
* Fix sorty on data for index
* Update debian documentation
* Offline mode fix
* Fix fact attribute error on paths
* Enhanced testing
* Radiator CSS uses same coloring
* Markdown in config version
* Update Flask
* Cleanup requirements.txt
* Update package maintainer for OpenBSD

0.2.1
-----

* Daily Charts
* Fixed missing javascript files on radiator view.
* TravisCI and Coveralls integration.
* Fixed app crash in catalog view.
* Upgrade pypuppetdb to 0.3.2
* Enhanced queries for Node and Report (\#271)
* Optimize Inventory Code.
* Use certname instead of hostname to identify nodes when applicable.
* Add environment filter for facts.
* Update cs.js to 0.4.11
* Fix radiator column alignment
* Security checks with bandit
* Dockerfile now uses gunicorn and environment variables for configuration.
* Handle division by zero errors.
* Implement new Jquery Datatables.
* JSON output for radiator. \* Move javascript to head tag.
* Optimize reports and node page queries.
* Fix all environments for PuppetDB 3.2
* Fact graph chart now configurable.
* Support for Flask 0.12 and Jinja2 2.9
* Fix misreporting noops as changes.

0.2.0
-----

* Full support for PuppetDB 4.x
* Updating Semantic UI to 2.1.8
* Updating Flask-WTF requirements to 0.12
* Updating WTForms to 2.x
* Restored CSRF protection on the Query Tab form
* Updating Pypuppetdb requirement to 0.3.x
* New configuration option OVERVIEW\_FILTER allows users to add custom PuppetDB query clauses to include/exclude nodes displayed on the index page
* Adding Radiator view similar to what is available in Puppet Dashboard
* Adding a drop-down list in the Reports tab to configure the number of reports displayed
* Removing unneeded report\_latest() endpoint. This endpoint was deprecated with the addition of the latest\_report\_hash field in the Nodes PuppetDB endpoint
* Enhancing Report pagination
* Using the OOP Query Builder available in Pypuppetdb 0.3.x
* Allowing PQL queries in the Query Tab
* Fixing double url-quoting bug on Metric endpodint calls
* Adding a Boolean field to the Query form to prettyprint responses from PuppetDB
* Fixing corner-case where empty environments would trigger a ZeroDivisionError due to the Number of Nodes divided by the Number of Resources calculation
* Adding additional logging in utils.py

0.1.2
-----
* Add configuration option to set the default environment with new configuration option DEFAULT\_ENVIRONMENT, defaults to 'production'.
* Loading all available environments with every page load.
* Adding an "All Environments" item to the Environments dropdown to remove all environment filters on PuppetDB data.
* Updating README.rst to update links and describe new configuration options.
* Fixing Query form submission problem by disabling CSRF protection. Needs to be re-implemented.

\* Updating the pypuppetdb requirement to \>= 0.2.1, using information  
available in PuppetDB 3.2 and higher

*\* latest\_report\_hash and latest\_report\_status fields from the Nodes endpoint, this effectively deprecates the report\_latest() function*\* code\_id from the Catalogs endpoint (current unused) \* Adding a automatic refresh on the overview page to reload the page every X number of seconds, defaults to 30. This is configurable with the configuration option REFRESH\_RATE \* Fixing the table alignment in the catalog\_compare() page by switching to fixed tables from basic tables. \* Using colors similar to Puppet Dashboard and Foreman for the status counts sections

0.1.1
-----

* Fix bug where the reports template was not generating the report links with the right environment

0.1.0
-----

* Requires pypuppetdb \>= 0.2.0
* Drop support for PuppetDB 2 and earlier
* Full support for PuppetDB 3.x
* The first directory location is now a Puppet environment which is filtered on all supported queries. Users can browse different environments with a select field in the top NavBar
* Using limit, order\_by and offset parameters adding pagaination on the Reports page (available in the NavBar). Functionality is available to pages that accept a page attribute.
* The report page now directly queries pypuppetdb to match the report\_id value with the report hash or configuration\_version fields.
* Catching and aborting with a 404 if the report and report\_latest function queries do not return a generator object.
* Adding a Catalogs page (similar to the Nodes page) with a form to compare one node's catalog information with that of another node.
* Updating the Query Endpoints for the Query page.
* Adding to `templates/_macros.html` status\_counts that shows node/report status information, like what is avaiable on the index and nodes pages, available to the reports pages and tables also.
* Showing report logs and metrics in the report page.
* Removing `limit_reports` from `utils.py` because this helper function has been replaced by the limit PuppetDB paging function.

**Known Issues**

* fact\_value pages rendered from JSON valued facts return no results. A more sophisticated API is required to make use of JSON valued facts (through the factsets, fact-paths and/or fact-contents endpoints for example)

0.0.5
-----

* Now requires WTForms versions less than 2.0
* Adding a Flask development server in `dev.py`.
* Adding CSRF protection VIA the flask\_wtf CsrfProtect object.
* Allowing users to configure the report limit on pages where reports are listed with the LIMIT\_REPORTS configuration option.
* Adding an inventory page to users to be able to see all available nodes and a configure lists of facts to display VIA the INVENTORY\_FACTS configuration option.
* Adding a page to view a node's catalog information if enabled, disabled by default. Can be changed with the ENABLE\_CATALOG configuration attribute.
* New configuration option GRAPH\_FACTS allows the user to choose which graphs will generate pie on the fact pages.
* Replacing Chart.js with c3.js and d3.js.
* Adding Semantic UI 0.16.1 and removing unused bootstrap styles.
* Adding an OFFLINE\_MODE configuration option to load local assets or from a CDN service. This is useful in environments without internet access.

0.0.4
-----

* Fix the sorting of the different tables containing facts.
* Fix the license in our `setup.py`. The license shouldn't be longer than 200 characters. We were including the full license tripping up tools like bdist\_rpm.

0.0.3
-----

This release introduces a few big changes. The most obvious one is the revamped
Overview page which has received significant love. Most of the work was done by
Julius Härtl. The Nodes tab has been given a slight face-lift too.

Other changes:

* This release depends on the new pypuppetdb 0.1.0. Because of this the SSL configuration options have been changed:
  * `PUPPETDB_SSL` is gone and replaced by `PUPPETDB_SSL_VERIFY` which now defaults to `True`. This only affects connections to PuppetDB that happen over SSL.
  * SSL is automatically enabled if both `PUPPETDB_CERT` and `PUPPETDB_KEY` are provided.
* Display of deeply nested metrics and query results have been fixed.
* Average resources per node metric is now displayed as a natural number.
* A link back to the node has been added to the reports.
* A few issues with reports have been fixed.
* A new setting called `UNRESPONSIVE_HOURS` has been added which denotes the amount of hours after which Puppetboard will display the node as unreported if it hasn't checked in. We default to `2` hours.
* The event message can now be viewed by clicking on the event.

Puppetboard is now neatly packaged up and available on PyPI. This should
significantly help reduce the convoluted installation instructions people had
to follow.

Updated installation instructions have been added on how to install from PyPI
and how to configure your HTTPD.

0.0.2
-----

In this release we've introduced a few new things. First of all we now require pypuppetdb version 0.0.4 or later which includes support for the v3 API introduced with PuppetDB 1.5.

Because of changes in PuppetDB 1.5 and therefor in pypuppetdb users of the v2 API, regardless of the PuppetDB version, will no longer be able to view reports or events.

In light of this the following settings have been removed:

* `PUPPETDB_EXPERIMENTAL`

Two new settings have been added:

* `PUPPETDB_API`: an integer, defaulting to `3`, representing the API version we want to use.
* `ENABLE_QUERY`: a boolean, defaulting to `True`, on wether or not to be able to use the Query tab.

We've also added a few new features:

* Thanks to some work done during PuppetConf together with Nick Lewis (from Puppet Labs) we now expose all of PuppetDB's metrics in the Metrics tab. The formatting isn't exactly pretty but it's a start.
* Spencer Krum added the graphing capabilities to the Facts tab.
* Daniel Lawrence added a feature so that facts on the node view are clickable and take you to the complete overview of that fact for your infrastructure and made the nodes in the complete facts list clickable so you can jump to a node.
* Klavs Klavsen contributed some documentation on how to run Puppetboard with Passenger.

0.0.1
-----

Initial release.



\* *This Changelog was automatically generated by [github_changelog_generator](https://github.com/github-changelog-generator/github-changelog-generator)*
