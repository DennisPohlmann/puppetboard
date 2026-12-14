// Scalar API reference for /api/v1/docs: read-only, nothing loaded from outside.
// No #api-reference or data-spec* markup: standalone.js would mount a second copy with defaults.
// The document is handed over as content instead of by address: with an address on a public host name Scalar offers
// "Open in ChatGPT/Claude/..." links that pass the address of this Puppetboard to those services.
(function () {
  var stored = localStorage.getItem('theme');
  var dark = stored ? stored === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  var el = document.getElementById('api-docs');
  fetch(el.dataset.openapi, { credentials: 'same-origin' })
    .then(function (r) {
      if (!r.ok) { throw new Error('openapi.json: HTTP ' + r.status); }
      return r.json();
    })
    .then(function (doc) {
      Scalar.createApiReference(el, {
        content: doc,
        forceDarkModeState: dark ? 'dark' : 'light',
        hideDarkModeToggle: true,
        hideClientButton: true,
        hideTestRequestButton: true,
        withDefaultFonts: false,
        telemetry: false,
        showDeveloperTools: 'never',
        agent: { disabled: true },
        mcp: { disabled: true },
        documentDownloadType: 'json'
      });
    })
    .catch(function (e) { el.textContent = 'The API description could not be loaded: ' + e.message; });
})();
