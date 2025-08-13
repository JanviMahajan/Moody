$(document).ready(function() {
    // Auto-scroll chat to bottom
    function scrollChatToBottom() {
        const chatMessages = $('.chat-messages');
        if (chatMessages.length) {
            chatMessages.scrollTop(chatMessages[0].scrollHeight);
        }
    }
    
    scrollChatToBottom();
    
    // Mood selector visual feedback
    $('.mood-option input').change(function() {
        $('.mood-label').removeClass('selected');
        $(this).next('.mood-label').addClass('selected');
    });
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Form validation feedback
    $('form').on('submit', function() {
        $(this).find('button[type="submit"]').prop('disabled', true).html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Saving...');
    });
    
    // Smooth scrolling for anchor links
    $('a[href^="#"]').on('click', function(event) {
        const target = $(this.getAttribute('href'));
        if (target.length) {
            event.preventDefault();
            $('html, body').stop().animate({
                scrollTop: target.offset().top
            }, 1000);
        }
    });
    
    // Add animation classes when elements come into view
    const animateElements = $('.animate__animated');
    const windowHeight = $(window).height();
    
    function checkIfInView() {
        const scrollTop = $(window).scrollTop();
        
        animateElements.each(function() {
            const element = $(this);
            const elementTop = element.offset().top;
            
            if (elementTop < scrollTop + windowHeight - 100) {
                element.addClass('animate__fadeIn');
            }
        });
    }
    
    $(window).on('scroll', checkIfInView);
    checkIfInView();
});