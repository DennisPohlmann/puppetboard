jQuery(function ($) {
  const charts = $(".run-times-chart");
  if (!charts.length) {
    return;
  }

  // one range switch for all overview charts, the one above the daily chart
  const rangeButtons = $(".daily-reports-chart-range-toggle button");
  const rangeStorageKey = "dailyReportsChartRange";
  let range = localStorage.getItem(rangeStorageKey) || "days";
  let url = "run_times_chart.json?";
  const certname = charts.data("certname");
  if (certname) {
    // the node page sits at <env>/node/<certname>, the JSON one level up
    url = window.location.href.replace(/\/node\/[^/]+$/, "") +
      "/run_times_chart.json?certname=" + encodeURIComponent(certname) + "&";
  }

  function getColors() {
    var style = getComputedStyle(document.documentElement);
    return {
      min: style.getPropertyValue('--color-unchanged').trim() || "#89A54E",
      avg: style.getPropertyValue('--color-changed').trim() || "#4572A7",
      max: style.getPropertyValue('--color-noop').trim() || "#DB843D",
    };
  }

  function render(element, rows) {
    const metric = $(element).data("metric");
    const columns = runTimeColumns(rows, metric);
    // a log axis keeps Max, Average and Min apart even when one slow run is 50 times the average
    const ticks = logTicks([].concat(columns[3].slice(1), columns[5].slice(1)));
    const colors = getColors();
    $(element).prev(".run-times-latest").text(latestRunTimes(rows, metric));
    bb.generate({
      bindto: element,
      data: {
        x: "day",
        columns: columns.concat(runTimeFloors(columns, ticks[0])),
        types: {maxFloor: "area-line-range", avgFloor: "area-line-range", maxBand: "area-line-range", avgBand: "area-line-range", max: "line", avg: "line", min: "area"},
        names: {maxBand: "Max to average", avgBand: "Average to min", max: "Max", avg: "Average", min: "Min"},
        colors: {maxFloor: colors.max, avgFloor: colors.avg, maxBand: colors.max, avgBand: colors.avg, max: colors.max, avg: colors.avg, min: colors.min},
      },
      size: {height: 150},
      line: {connectNull: false},
      legend: {show: true, hide: ["maxBand", "avgBand", "maxFloor", "avgFloor"], item: {
        onclick: function (id) {
          // without this Max and Average hide only their line, and the band below still covers the chart
          this.toggle(runTimeLegendTargets(id));
        },
        onover: function (id) {
          this.focus(runTimeLegendTargets(id));
        },
        onout: function () {
          this.revert();
        },
      }},
      axis: {
        // MM-DD keeps the labels on one line on phones; hours are UTC, shown in local time
        // hours as "HH" stay flat down to about 20px each
        x: {type: "category", tick: {format: function (index, label) {
          return range === "today" ? formatTime(new Date(label), 1) : label.slice(5);
        }, culling: false, rotate: range === "today" && $(element).width() < 24 * 20 ? -90 : 0, multiline: false}},
        y: {
          type: "log",
          min: ticks[0],
          max: ticks[ticks.length - 1],
          padding: {top: 0, bottom: 0},
          tick: {values: ticks},
          label: {text: "Seconds", position: "outer-middle"},
        },
      },
      grid: {y: {show: true}},
      tooltip: {
        // the bands repeat the three lines: show only Max, Average and Min, as before 9.7.0
        contents: function (d, title, value, color) {
          return this.internal.getTooltipContent(d.filter(function (row) { return !/(Band|Floor)$/.test(row.id) }), title, value, color);
        },
        format: {
          value: function (value) {
            return value + " s";
          },
        },
      },
      transition: {duration: chartDuration()},
      onrendered: function () {
        // the bands are surfaces only: their own lines and points would cover the Average and Min lines
        this.$.chart.selectAll(".bb-target-maxBand .bb-line, .bb-target-maxBand .bb-circle, .bb-target-avgBand .bb-line, .bb-target-avgBand .bb-circle, .bb-target-maxFloor .bb-line, .bb-target-maxFloor .bb-circle, .bb-target-avgFloor .bb-line, .bb-target-avgFloor .bb-circle").style("display", "none");
      },
    });
  }

  function load() {
    $.getJSON(url + "range=" + range, function (data) {
      charts.each(function () {
        render(this, data.result);
      });
    });
  }

  rangeButtons.on("click", function () {
    range = $(this).data("range-value");
    load();
  });

  load();
});
