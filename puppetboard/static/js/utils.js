/**
 * Simple debounce function
 */
debounce = function(cb, delay = 250) {
  let timeout

  return (...args) => {
    clearTimeout(timeout)
    timeout = setTimeout(() => {
      cb(...args)
    }, delay)
  }
}

/**
 * Date helpers (replace Moment.js). parseDate takes an ISO 8601 string and
 * returns a Date, or null if it is not a valid ISO date.
 */
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
const ISO_DATE = /^(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}(?::\d{2})?)(\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$/i

parseDate = function (text) {
  // only ISO 8601 like Moment did; Date() alone would also take free text
  let m = String(text).trim().match(ISO_DATE)
  if (!m) return null
  let [, day, time = "00:00", frac = "", zone = ""] = m
  // Date() wants at most milliseconds and "+hh:mm"; no zone means local time (as in Moment)
  zone = zone.toUpperCase().replace(/^([+-]\d{2})(\d{2})$/, "$1:$2")
  let d = new Date(day + "T" + time + frac.slice(0, 4) + zone)
  return isNaN(d) ? null : d
}

// [year, month 0-11, day, hours, minutes, seconds], local time or UTC
function dateParts(d, utc) {
  return utc
    ? [d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), d.getUTCHours(), d.getUTCMinutes(), d.getUTCSeconds()]
    : [d.getFullYear(), d.getMonth(), d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()]
}
const pad2 = n => String(n).padStart(2, "0")

// "HH:mm:ss", "HH:mm" or "HH", local time or UTC
formatTime = function (d, parts = 3, utc = false) {
  return dateParts(d, utc).slice(3, 3 + parts).map(pad2).join(":")
}

// "YYYY-MM-DD" in local time
formatDay = function (d) {
  let [y, mo, day] = dateParts(d, false)
  return y + "-" + pad2(mo + 1) + "-" + pad2(day)
}

// value of a datetime-local field ("2026-12-15T08:30", local time or UTC) as UTC ISO time,
// null when empty; the upper end of a range takes the whole minute
filterTime = function (value, utc = false, endOfMinute = false) {
  const d = new Date(value ? value + (utc ? "Z" : "") : NaN)
  if (isNaN(d)) return null
  if (endOfMinute) d.setUTCSeconds(59, 999)
  return d.toISOString()
}

// "MMM DD YYYY - HH:mm:ss", local time or UTC
formatDatetime = function (d, utc = false) {
  let [y, mo, day] = dateParts(d, utc)
  return MONTHS[mo] + " " + pad2(day) + " " + y + " - " + formatTime(d, 3, utc)
}

/**
 * Transform date string with tz to shorter string.
 * If localisation enabled in config,  date is timezoned with browser
 * If localisation disabled in config, date is UTC
 */
$.fn.transformDatetime = function () {
  this.each(function () {
    let $el = $(this)
    let dt = parseDate($el.text())

    if (!dt) return

    $el.text(formatDatetime(dt, !$el.data("localise")))
  })
  return this
}


/**
 * Enable filtering on fact list
 *
 * If text is entered as input, it will use that text to create a regexp
 * that will match each fact name.
 * If a match is found, make sure the fact name is visible.
 * If no match is found, make sure the fact name is hidden.
 * Then, we display all segments and hide all those that do not have
 * at least a visible fact name.
 */
$.fn.factList = function () {
  this.each(function() {
    const $el = $(this)
    const $input = $el.find("input[name=filter]")
    const $segments = $el.find(".segment")
    const $facts = $el.find(".segment li")

    $input.on("input", debounce(function (e) {
      const text = $input.val()

      if (!text) {
        $segments.show()
        $facts.show()
        return
      }

      const pattern = new RegExp(text, "i")

      $facts.each(function () {
        const $fact = $(this)

        if (pattern.test($fact.text())) {
          $fact.show()
        } else {
          $fact.hide()
        }
      })
      $segments.show()
      $segments.not(':has(li:visible)').hide()
    }, 250))
  })

  return this
}

// "latest: max 28 s, average 12.2 s, min 2.9 s" from the newest row that has values of this metric
function latestRunTimes(rows, metric) {
  for (let i = rows.length - 1; i >= 0; i--) {
    const value = rows[i][metric]
    if (value && value.max !== null && value.max !== undefined) {
      return "latest: max " + value.max + " s, average " + value.avg + " s, min " + value.min + " s"
    }
  }
  return ""
}

// motion: off when the system asks for reduced motion
function reducedMotion() {
  return typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches
}

// window.scrollTo behaviour: smooth, or an instant jump with reduced motion
function scrollBehavior() {
  return reducedMotion() ? "auto" : "smooth"
}

// billboard.js transition length in ms
// 3 to 5 round grid values from 0 to at least max (0, 20k, 40k, 60k), so the grid stays quiet
function niceTicks(max) {
  if (!(max > 0)) return [0, 1]
  const e = Math.pow(10, Math.floor(Math.log10(max / 3)))
  const step = [1, 2, 5, 10].map(function (m) { return m * e }).find(function (s) { return max / s <= 4 })
  const ticks = [0]
  while (ticks[ticks.length - 1] < max) ticks.push(Number((ticks[ticks.length - 1] + step).toPrecision(12)))
  return ticks
}

// 1200 as 1.2k, 40000 as 40k
function shortCount(value) {
  return value >= 1000 ? Number((value / 1000).toPrecision(3)) + "k" : value
}

// powers of ten from below the smallest to above the largest positive value, for a log axis
function logTicks(values) {
  const positive = values.filter(function (v) { return typeof v === "number" && v > 0 })
  if (!positive.length) return [1, 10, 100]
  const lo = Math.floor(Math.log10(Math.min.apply(null, positive)))
  const hi = Math.max(lo + 1, Math.ceil(Math.log10(Math.max.apply(null, positive))))
  const ticks = []
  for (let e = lo; e <= hi; e++) ticks.push(Number(Math.pow(10, e).toPrecision(1)))
  return ticks
}

// run time columns for a log axis: max, average and min as lines; each line's colour fills down to the next line
// (max to average, average to min), min fills down to the axis.
// A missing or zero time has no place on a log axis and leaves a gap
function runTimeColumns(rows, metric) {
  const val = function (v) { return typeof v === "number" && v > 0 ? v : null }
  const band = function (high, low) { return high !== null && low !== null ? [high, low, low] : null }
  const cols = {day: [], maxBand: [], avgBand: [], max: [], avg: [], min: []}
  rows.forEach(function (row) {
    const m = row[metric] || {}
    const max = val(m.max), avg = val(m.avg), min = val(m.min)
    cols.day.push(row.day)
    cols.max.push(max)
    cols.avg.push(avg)
    cols.min.push(min)
    cols.maxBand.push(band(max, avg))
    cols.avgBand.push(band(avg, min))
  })
  return ["day", "maxBand", "avgBand", "max", "avg", "min"].map(function (k) { return [k].concat(cols[k]) })
}

// a legend entry of the run time chart also shows, hides and highlights the band its line closes at the top
// (Max: max to average, Average: average to min) and its floor; Min is an area of its own
function runTimeLegendTargets(id) {
  return id === "max" || id === "avg" ? [id, id + "Band", id + "Floor"] : [id]
}

// Max and Average filled down to the axis floor, shown only while their legend entry is hovered,
// so they light up down to the axis like Min does
function runTimeFloors(columns, floor) {
  return [["maxFloor", 3], ["avgFloor", 4]].map(function (f) {
    return [f[0]].concat(columns[f[1]].slice(1).map(function (v) { return v === null ? null : [v, floor, floor] }))
  })
}

// billboard.js takes touch OR mouse: on laptops with a touchscreen it picks touch and the mouse never shows a tooltip.
// Mouse only works everywhere, phones send a tap as mouse events
const chartDefaults = {interaction: {inputType: {mouse: true, touch: false}}}
if (typeof bb !== "undefined") bb.defaults(chartDefaults)

function chartDuration() {
  return reducedMotion() ? 0 : 400
}

// value shown at progress 0..1 while a number counts up (ease-out cubic)
function countValue(to, progress) {
  const k = Math.min(Math.max(progress, 0), 1)
  return Math.round(to * (1 - Math.pow(1 - k, 3)))
}

// numbers with data-count count up from 0 in 500 ms, so the real value shows quickly; anything not a whole number stays as it is
$.fn.countUp = function () {
  if (reducedMotion()) return this
  this.each(function () {
    const el = this
    const text = el.textContent
    const to = Number(el.dataset.count)
    if (!Number.isInteger(to) || to <= 0) return
    const start = performance.now()
    const step = function (now) {
      const k = (now - start) / 500
      el.textContent = k >= 1 ? text : String(countValue(to, k))
      if (k < 1) requestAnimationFrame(step)
    }
    requestAnimationFrame(step)
  })
  return this
}

/**
 * Table paging in the URL: ?page=N (from 1) and ?length=M, so a table page can be linked
 * and Back/Forward walks through the pages. Values that make no sense fall back to page 1
 * and the default length.
 */
function tablePageFromUrl(search, lengths, defaultLength) {
  const params = new URLSearchParams(search)
  let length = Number(params.get("length"))
  if (!lengths.includes(length)) length = defaultLength
  let page = Number(params.get("page"))
  if (!Number.isInteger(page) || page < 1) page = 1
  return {page: page - 1, length: length}
}

// href with page (from 0) and length set; page 1 and the default length stay out of the URL
function tablePageUrl(href, page, length, defaultLength) {
  const url = new URL(href)
  if (page > 0) url.searchParams.set("page", page + 1)
  else url.searchParams.delete("page")
  if (length !== defaultLength) url.searchParams.set("length", length)
  else url.searchParams.delete("length")
  return url.href
}

// page (from 0) typed into the jump box, kept between the first and the last page
function tableJumpTarget(text, pages) {
  const page = Math.round(Number(text))
  if (!Number.isFinite(page) || pages < 1) return 0
  return Math.min(Math.max(page, 1), pages) - 1
}

// keeps a paged DataTable and the URL in step: each page change is a history entry, Back/Forward redraws
function tableUrlSync(table, lengths, defaultLength) {
  if (table.init().paging === false) return
  // the first draw and the fix of a page past the end change the entry in place, the rest add one
  let replace = true
  // a length fitted to the page (tableFitBox) stays out of the URL like the default one
  const def = () => table.settings()[0].fitLength || defaultLength
  table.on("draw.dt", function () {
    const info = table.page.info()
    // a linked page past the end (fewer rows by now) goes to the last page, or the first if nothing came back
    if (info.page > 0 && info.page >= info.pages) {
      replace = true
      table.page("last").draw("page")
      return
    }
    const href = tablePageUrl(location.href, info.page, info.length, def())
    if (href !== location.href) history[replace ? "replaceState" : "pushState"](null, "", href)
    replace = false
  })
  window.addEventListener("popstate", function () {
    const state = tablePageFromUrl(location.search, lengths, def())
    const info = table.page.info()
    if (state.length !== info.length) table.page.len(state.length)
    if (state.length !== info.length || state.page !== info.page) table.page(state.page).draw("page")
  })
}

// page length that ends a box where the box beside it ends: the shown rows plus (gap > 0) or minus
// (gap < 0) as many rows as the gap holds; at least 1, at most all rows; all rows shown with room left: as it is
function tableFitLength(shown, rowHeight, gap, total, length) {
  if (shown < length && gap >= 0) return length
  return Math.max(1, Math.min(total, shown + Math.floor(gap / rowHeight)))
}

// as many rows as fit, so the table's box ends where the target box beside it ends (node page:
// Reports next to Graphs); the part of a row left over grows the box. Not when the boxes are stacked
// (phone), not with ?length= in the URL, not once a length is picked; again when the target resizes
function tableFitBox(table, target) {
  const box = table.table().node().closest("section")
  const settings = table.settings()[0]
  box.classList.add("fit-box")
  let auto = !new URLSearchParams(location.search).has("length")
  let tries = 0
  $(table.table().container()).on("change", ".dt-length select", function () { auto = false; box.style.minHeight = "" })
  function fit() {
    box.style.minHeight = ""
    const rows = table.rows({page: "current"}).nodes().toArray()
    const b = box.getBoundingClientRect()
    const t = target.getBoundingClientRect()
    if (!auto || b.right > t.left) return
    const rowHeight = rows.reduce((sum, r) => sum + r.getBoundingClientRect().height, 0) / rows.length
    const length = rows.length ? tableFitLength(rows.length, rowHeight, t.bottom - b.bottom, table.page.info().recordsDisplay, table.page.len()) : table.page.len()
    // rows of other heights on the next draw: measured again, a few times at most
    if (length !== table.page.len() && tries++ < 3) {
      settings.fitLength = length
      table.page.len(length).draw("page")
      return
    }
    tries = 0
    if (b.bottom < t.bottom) box.style.minHeight = (t.bottom - b.top) + "px"
  }
  // after the draw: the pager and the date format are only done then
  table.one("draw.dt", () => setTimeout(fit))
  table.on("draw.dt", function () { if (tries) setTimeout(fit) })
  new ResizeObserver(fit).observe(target)
}

// layout item for DataTables: "Page [n] of N" next to the pager, Enter or Go jumps there
function tablePageJump(settings) {
  const table = new DataTable.Api(settings)
  // DataTables needs a node for every layout entry: null breaks the whole table (the node page's facts)
  if (table.init().paging === false) return document.createElement("span")
  const form = $('<form class="dt-page-jump ui form" autocomplete="off" novalidate>' +
    '<label>Page <input type="number" min="1" inputmode="numeric" aria-label="Page number"></label>' +
    '<span class="dt-page-total"></span> <button type="submit" class="ui button">Go</button></form>')
  const input = form.find("input")
  form.on("submit", function (e) {
    e.preventDefault()
    const page = tableJumpTarget(input.val(), table.page.info().pages)
    if (page !== table.page.info().page) table.page(page).draw("page")
    else input.val(page + 1)
  })
  table.on("draw.dt", function () {
    const info = table.page.info()
    // one page: no pager and no jump box, there is nowhere to go
    form.toggle(info.pages > 1)
    $(table.table().container()).find(".dt-paging").toggle(info.pages > 1)
    input.val(info.page + 1).attr("max", info.pages)
    form.find(".dt-page-total").text("of " + info.pages.toLocaleString("en"))
  })
  return form[0]
}

// loading feedback: skeleton rows in tables, a bar on top of the page, dimmed forms; never longer than this
const PENDING_MAX_MS = 10000

// skeleton rows while a table loads: one grey bar per cell, the widths come from the CSS
function skeletonRows(rows, cols) {
  return ('<tr class="skeleton" aria-hidden="true">' + '<td><span class="skel-line"></span></td>'.repeat(cols) + "</tr>").repeat(rows)
}

// does this click load another page in this tab? (not a new tab, a download, an anchor or another site)
function navigatesHere(a, e, here) {
  const href = a.getAttribute("href") || ""
  return !e.isDefaultPrevented() && e.button === 0 && !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) &&
    href !== "" && href.charAt(0) !== "#" && (!a.target || a.target === "_self") && !a.hasAttribute("download") &&
    a.origin === here.origin && !(a.pathname === here.pathname && a.search === here.search && a.hash)
}

// the bar on top of the page (CSS: html[data-loading])
let pendingTimer
function showPending() {
  clearTimeout(pendingTimer)
  document.documentElement.setAttribute("data-loading", "")
  pendingTimer = setTimeout(hidePending, PENDING_MAX_MS)
}

function hidePending() {
  clearTimeout(pendingTimer)
  document.documentElement.removeAttribute("data-loading")
}

function markBusy(el) {
  el.setAttribute("aria-busy", "true")
  setTimeout(function () { el.removeAttribute("aria-busy") }, PENDING_MAX_MS)
}

$(document).on("click", "a[href]", function (e) {
  if (navigatesHere(this, e, window.location)) showPending()
})
$(document).on("submit", "form", function (e) {
  if (!e.isDefaultPrevented()) markBusy(this)
})

// the table's search and buttons (their divs: the search input has the class too), and the box's own .header-tool controls, move into the box header, right of the title
// (a page may name another box and other controls: /reports puts its page size into the Filter box)
function toolsIntoHeader(container, box, controls) {
  box = box || (container && container.closest("section.panel"))
  const header = box && box.querySelector(":scope > .panel-header")
  if (!container || !header || header.querySelector(".panel-tools")) return
  const tools = [...box.querySelectorAll(":scope > .header-tool"), ...container.querySelectorAll(controls || "div.dt-buttons, div.dt-search")]
  if (!tools.length) return
  const title = document.createElement("span")
  title.className = "panel-title"
  title.append(...header.childNodes)
  const bar = document.createElement("span")
  bar.className = "panel-tools"
  bar.append(...tools)
  header.append(title, bar)
  return bar
}

// the moves run before the first load (preInit), so the controls are in place while a slow PuppetDB answers;
// DataTables' Fomantic styling (on init) only looks inside the table, so the moved controls get it here
function styleMovedTools(bar) {
  if (!bar) return
  $(bar).find("div.dt-length select").dropdown()
  $(bar).find("div.dt-search.ui.input").removeClass("input").addClass("form")
  $(bar).find("div.dt-search input").wrap('<span class="ui input"></span>')
}

$(document).on("preInit.dt", function (e) {
  styleMovedTools(toolsIntoHeader(e.target.closest(".dt-container")))
})

$(document).ready(function () {
  // Back from the next page shows this one from the cache, still loading
  $(window).on("pageshow", function () {
    hidePending()
    $("form[aria-busy], .ui.dropdown[aria-busy]").removeAttr("aria-busy")
  })
  $("[data-localise]").transformDatetime()
  // cards slide in one after the other
  $(".ui.segment").each(function (i) { this.style.setProperty("--i", i) })
  $("[data-count]").countUp()
  // run strip: the time of each run goes into its tooltip
  $("[data-localise-title]").each(function () {
    const dt = parseDate(String($(this).data("localise-title")))
    if (dt) this.title += ", " + formatDatetime(dt, !$(this).data("localise"))
  })

  let dataTable = $("#main-table").DataTable()
  $("#main-table-search").on("input", function () {
    dataTable.search(this.value).draw()
  })

  $('#fact-list').factList()
})
