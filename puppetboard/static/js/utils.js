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

$(document).ready(function () {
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
