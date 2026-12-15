function resizeMe() {
  // menu and bar on top keep their own size; the rows share the rest
  var preferredHeight = 944;
  var displayHeight = $(window).height() - $("#main-menu").outerHeight() - $(".radiator_bar").outerHeight() - $(".radiator_progress").outerHeight();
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
