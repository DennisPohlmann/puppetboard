jQuery(function($) {
  $(document).scroll(function() {
    if ( $(window).scrollTop() > 100 ) {
      $('#scroll-btn-top').addClass('show');
    } else {
      $('#scroll-btn-top').removeClass('show');
    }
  });

  // the browser scrolls on the compositor; reduced motion jumps straight up
  $('#scroll-btn-top').click(function() {
    window.scrollTo({ top: 0, behavior: scrollBehavior() });
  });
});
