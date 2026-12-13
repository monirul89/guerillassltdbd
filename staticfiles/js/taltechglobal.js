

$(".mobile-menu").click(function() {
    //console.log('MMMMMMS');
    $(".nav-menu").slideToggle("slow");
});

// For alert
// setTimeout(function() {
//     const alertBox = document.querySelector('.alert');
//     if (alertBox) {
//       alertBox.remove(); 
//     }
// }, 4000); 

setTimeout(function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        alert.style.transition = 'opacity 0.5s ease';
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 500); // Optional: fully remove from DOM
    });
}, 4000); // 4 seconds delay