function resizeMe() {
  // the bar on top keeps its own size, the menu floats over it; the rows share the rest
  var preferredHeight = 944;
  var displayHeight = $(window).height() - $(".radiator_bar").outerHeight() - $(".radiator_progress").outerHeight();
  var percentageHeight = displayHeight / preferredHeight;

  // room for the share on the right of each row
  var preferredWidth = 1300;
  var displayWidth = $(window).width();
  var percentageWidth = displayWidth / preferredWidth;

  var newFontSize;
  if (percentageHeight < percentageWidth) {
    newFontSize = Math.floor("960" * percentageHeight) - 30;
  } else {
    newFontSize = Math.floor("960" * percentageWidth) - 30;
  }
  $("body").css("font-size", newFontSize + "%")
}

// the menu slides away on the first visit only: an automatic reload (the last load of this tab was less
// than one refresh period ago, plus some slack) starts with it gone
function radiatorMenuIntro(now, lastLoad, refresh) {
  return !(refresh > 0 && lastLoad > 0 && now - lastLoad < (refresh + 10) * 1000);
}

(function () {
  var root = document.documentElement, key = "radiator-loaded", last = 0;
  var refresh = parseInt((document.querySelector('meta[http-equiv="refresh"]') || {}).content, 10) || 0;
  try { last = parseInt(sessionStorage.getItem(key), 10) || 0; sessionStorage.setItem(key, Date.now()); } catch (e) {}
  if (!radiatorMenuIntro(Date.now(), last, refresh)) {
    root.classList.add("radiator-menu-away");
  } else {
    root.classList.add("radiator-menu-intro");
    setTimeout(function () { root.classList.add("radiator-menu-away"); }, 1500);
    // after the slow slide, the menu comes and goes quickly
    setTimeout(function () { root.classList.remove("radiator-menu-intro"); }, 3000);
  }
})();

// clock text and whole seconds to the next reload (never below 0)
function radiatorTick(now, loadedAt, refresh) {
  var pad = function (n) { return String(n).padStart(2, "0"); };
  return {
    clock: pad(now.getHours()) + ":" + pad(now.getMinutes()),
    left: Math.max(0, refresh - Math.floor((now - loadedAt) / 1000)),
  };
}

$(document).ready(function() {
    $(window).on('resize', resizeMe).trigger('resize');
    var loadedAt = new Date();
    var refresh = parseInt($(".radiator_bar").data("refresh"), 10) || 0;
    var tick = function () {
      var state = radiatorTick(new Date(), loadedAt, refresh);
      $("#radiator-clock").text(state.clock);
      $("#radiator-left").text(state.left);
    };
    tick();
    setInterval(tick, 1000);
})
