$(document).ready(function() {
    
    // Smooth scroll for anchor links
    $('a[href^="#"]').on('click', function(event) {
        var target = $(this.getAttribute('href'));
        if( target.length ) {
            event.preventDefault();
            $('html, body').stop().animate({
                scrollTop: target.offset().top - 80
            }, 500);
        }
    });

    // Auto-dismiss Flash Messages after 5 seconds
    setTimeout(function() {
        $('.alert').alert('close');
    }, 5000);

    // Navbar Scrolled State
    $(window).scroll(function() {
        if ($(this).scrollTop() > 50) {
            $('.crowdsolve-nav').addClass('shadow').css('background', 'rgba(255,255,255,0.95)');
        } else {
            $('.crowdsolve-nav').removeClass('shadow').css('background', 'rgba(255,255,255,0.7)');
        }
    });

    // Handle Upvoting via AJAX
    $('.vote-btn').click(function(e) {
        e.preventDefault();
        var btn = $(this);
        var issueId = btn.data('id');
        
        $.ajax({
            url: '/vote/' + issueId,
            type: 'POST',
            success: function(response) {
                if(response.success) {
                    // Update vote count text dynamically
                    $('#vote-count-' + issueId).text(response.new_votes);
                    
                    // Add animation and styling to show voted state
                    btn.addClass('voted').addClass('animate__animated animate__heartBeat');
                    btn.find('i').removeClass('text-secondary').addClass('text-white');
                    
                    // Cleanup animation class after it completes
                    setTimeout(function() {
                        btn.removeClass('animate__animated animate__heartBeat');
                    }, 1000);
                }
            },
            error: function(xhr) {
                var res = {};
                try {
                    res = JSON.parse(xhr.responseText);
                } catch (e) {
                    res.error = "An unexpected error occurred.";
                }
                // Create a temporary toast/alert to show the error
                var alertHtml = `
                    <div class="position-fixed bottom-0 end-0 p-3" style="z-index: 1050">
                        <div class="toast align-items-center text-white bg-danger border-0 show" role="alert" aria-live="assertive" aria-atomic="true">
                            <div class="d-flex">
                                <div class="toast-body">
                                    <i class="fa-solid fa-circle-exclamation me-2"></i> ${res.error || 'You need to be logged in to vote.'}
                                </div>
                                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                            </div>
                        </div>
                    </div>
                `;
                $('body').append(alertHtml);
                
                // Remove toast after 3 seconds
                setTimeout(function() {
                    $('.toast').fadeOut(300, function() { $(this).remove(); });
                }, 3000);
            }
        });
    });

    // Form Validation logic
    $('form.needs-validation').on('submit', function(event) {
        if (!this.checkValidity()) {
            event.preventDefault();
            event.stopPropagation();
        }
        $(this).addClass('was-validated');
    });

    // Animating number counters in stats section (if available)
    if ($('.counter').length) {
        $('.counter').each(function () {
            var $this = $(this),
                countTo = $this.text();
            
            $({ countNum: 0 }).animate({
                countNum: countTo
            },
            {
                duration: 2000,
                easing: 'swing',
                step: function() {
                    $this.text(Math.floor(this.countNum));
                },
                complete: function() {
                    $this.text(this.countNum);
                }
            });  
        });
    }
});
