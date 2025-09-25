/* Alert Auto-hide and Dashboard Scripts */

// Auto-hide alerts after 5 seconds
document.addEventListener("DOMContentLoaded", function () {
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach(function (alert) {
    setTimeout(function () {
      alert.style.opacity = "0";
      alert.style.transition = "opacity 0.5s";
      setTimeout(function () {
        alert.remove();
      }, 500);
    }, 5000);

    // Click to dismiss
    alert.addEventListener("click", function () {
      this.style.opacity = "0";
      this.style.transition = "opacity 0.3s";
      setTimeout(() => this.remove(), 300);
    });
  });
});

// Dashboard refresh function
function refreshDashboard() {
  location.reload();
}

// Error page redirect after timeout
function redirectToLogin() {
  setTimeout(function () {
    window.location.href = "/login/";
  }, 5000);
}
