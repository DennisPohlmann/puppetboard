/**
 * Column types for all DataTables, so that numbers inside a text sort by value: 6.4 before 6.12, node2 before node10.
 * DataTables picks the type per column from its values and asks the type registered last first; plain numbers keep
 * its own types.
 */
(function () {
  const text = value => value === null || value === undefined ? '' : DataTable.util.stripHtml(String(value)).trim()

  // a column has the type if every value parses, empty ones aside; parse returns the sort key, null if it does not fit
  function register(name, parse, empty) {
    DataTable.type(name, {
      detect: {
        oneOf: value => text(value) !== '',
        allOf: value => text(value) === '' || parse(text(value)) !== null
      },
      order: { pre: value => parse(text(value)) ?? empty },
      search: DataTable.type('html').search
    })
  }

  // without ignorePunctuation: with it "6.12.0" may compare as one number, 6120
  const collator = new Intl.Collator(undefined, { numeric: true })
  DataTable.type('natural', {
    detect: {
      // whole numbers and percentages are left to DataTables, a version like "8.10" is not a decimal number
      oneOf: value => typeof value !== 'number' && !/^(-?\d+|-?[\d.]+\s*%)?$/.test(text(value)),
      allOf: () => true
    },
    order: { pre: text, asc: collator.compare, desc: (a, b) => collator.compare(b, a) },
    search: DataTable.type('html').search
  })

  // "9 days", "8:03 hours", "2 weeks 3 days" in seconds
  const seconds = { microsecond: 1e-6, millisecond: 1e-3, second: 1, minute: 60, hour: 3600, day: 86400,
    week: 604800, month: 2592000, year: 31536000, decade: 315360000 }
  const duration = /\b(\d+)(?::(\d+))?\s*(microsecond|millisecond|second|minute|hour|day|week|month|year|decade)s?\s*/gi
  register('natural-time-delta', function (value) {
    if (!value || value.replace(duration, '') !== '') return null
    return [...value.matchAll(duration)].reduce((sum, [, count, sixtieths, unit]) =>
      sum + (Number(count) + Number(sixtieths || 0) / 60) * seconds[unit.toLowerCase()], 0)
  }, -1)

  // "512 MiB", "1.5 GB", "0 bytes" in bytes
  register('natural-size', function (value) {
    const match = value.match(/^(\d+(?:\.\d+)?)\s*(?:([kmgtpe])i?b|b|bytes?)$/i)
    return match && match[1] * 1024 ** ' kmgtpe'.indexOf((match[2] || ' ').toLowerCase())
  }, -1)

  // IPv4 before IPv6, each part padded; the browser's URL parser checks an IPv6 address and writes it in one form
  register('natural-ip', function (value) {
    if (/^\d{1,3}(\.\d{1,3}){3}$/.test(value)) return '4 ' + value.split('.').map(part => part.padStart(3, '0')).join('.')
    const [address, suffix] = value.split(/(?=[%/])/)
    let host
    try { host = new URL(`http://[${address}]`).hostname.slice(1, -1) } catch { return null }
    const [head, tail] = host.split('::').map(half => half.split(':').filter(Boolean))
    const zeros = tail ? Array(8 - head.length - tail.length).fill('0') : []
    return '6 ' + [...head, ...zeros, ...(tail || [])].map(part => part.padStart(4, '0')).join(':') + (suffix || '')
  }, '')
})()
