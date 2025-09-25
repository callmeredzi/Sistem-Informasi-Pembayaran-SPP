/**
 * SISTEM INFORMASI PEMBAYARAN SPP
 * SMK Ma'arif NU 1 Kemranjen
 * JavaScript Functions
 */

document.addEventListener("DOMContentLoaded", function () {
  // Initialize all functions
  initConfirmDialogs();
  initPasswordToggle();
  initFormValidation();
  initTableFeatures();
  initDashboardStats();
  initLoginForm();
});

/**
 * Initialize login form dengan loading state dan validasi
 */
function initLoginForm() {
  const loginForm = document.getElementById('loginForm');
  if (loginForm) {
    loginForm.addEventListener('submit', function(e) {
      const submitBtn = this.querySelector('button[type="submit"]');
      const username = this.querySelector('#username').value.trim();
      const password = this.querySelector('#password').value.trim();
      
      // Validasi basic
      if (!username || !password) {
        e.preventDefault();
        showAlert('Mohon lengkapi username dan password!', 'error');
        return;
      }
      
      // Tampilkan loading state
      if (submitBtn) {
        submitBtn.classList.add('loading');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '⏳ Memproses...';
      }
    });
  }
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info') {
  // Buat elemen alert
  const alert = document.createElement('div');
  alert.className = `alert alert-${type}`;
  alert.innerHTML = message;
  alert.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 10000;
    padding: 15px 20px;
    border-radius: 8px;
    color: white;
    font-weight: 500;
    animation: slideIn 0.3s ease;
    max-width: 300px;
  `;
  
  // Set background color berdasarkan type
  switch(type) {
    case 'error':
      alert.style.backgroundColor = '#e74c3c';
      break;
    case 'success':
      alert.style.backgroundColor = '#27ae60';
      break;
    default:
      alert.style.backgroundColor = '#3498db';
  }
  
  // Tambahkan ke body
  document.body.appendChild(alert);
  
  // Hapus setelah 3 detik
  setTimeout(() => {
    alert.style.animation = 'slideOut 0.3s ease';
    setTimeout(() => {
      if (alert.parentNode) {
        alert.parentNode.removeChild(alert);
      }
    }, 300);
  }, 3000);
}

/**
 * Konfirmasi dialog untuk aksi hapus
 */
function initConfirmDialogs() {
  // Konfirmasi hapus
  const deleteButtons = document.querySelectorAll(
    '.btn-danger[href*="hapus"], .delete-btn'
  );
  deleteButtons.forEach((button) => {
    button.addEventListener("click", function (e) {
      if (
        !confirm(
          "Yakin ingin menghapus data ini?\n\nData yang sudah dihapus tidak dapat dikembalikan."
        )
      ) {
        e.preventDefault();
        return false;
      }
    });
  });

  // Konfirmasi logout
  const logoutButtons = document.querySelectorAll(".logout-btn");
  logoutButtons.forEach((button) => {
    button.addEventListener("click", function (e) {
      if (!confirm("Yakin ingin keluar dari sistem?")) {
        e.preventDefault();
        return false;
      }
    });
  });
}

/**
 * Toggle password visibility
 */
function initPasswordToggle() {
  const passwordToggles = document.querySelectorAll(".show-password");
  passwordToggles.forEach((toggle) => {
    toggle.addEventListener("click", function () {
      const passwordInput = this.parentElement.querySelector(
        'input[type="password"], input[type="text"]'
      );

      if (passwordInput.type === "password") {
        passwordInput.type = "text";
        this.innerHTML = "🙈 Sembunyikan";
      } else {
        passwordInput.type = "password";
        this.innerHTML = "👁️ Tampilkan";
      }
    });
  });
}

/**
 * Form validation
 */
function initFormValidation() {
  const forms = document.querySelectorAll("form");
  forms.forEach((form) => {
    form.addEventListener("submit", function (e) {
      let isValid = true;
      const errors = [];

      // Validate required fields
      const requiredFields = form.querySelectorAll("[required]");
      requiredFields.forEach((field) => {
        if (!field.value.trim()) {
          isValid = false;
          field.classList.add("error-field");
          errors.push(`${getFieldLabel(field)} harus diisi`);
        } else {
          field.classList.remove("error-field");
        }
      });

      // Validate NIS (jika ada)
      const nisField = form.querySelector('#id_nis, input[name="nis"]');
      if (nisField && nisField.value.trim().length < 5) {
        isValid = false;
        nisField.classList.add("error-field");
        errors.push("NIS harus minimal 5 karakter");
      }

      // Validate nominal (jika ada)
      const nominalField = form.querySelector(
        '#id_nominal, input[name="nominal"]'
      );
      if (
        nominalField &&
        (isNaN(nominalField.value) || parseInt(nominalField.value) <= 0)
      ) {
        isValid = false;
        nominalField.classList.add("error-field");
        errors.push("Nominal harus berupa angka dan lebih dari 0");
      }

      // Show errors
      if (!isValid) {
        e.preventDefault();
        showAlert("error", "Terdapat kesalahan:\n" + errors.join("\n"));
        return false;
      }

      // Show loading state
      showLoadingState(form);
    });
  });
}

/**
 * Table features
 */
function initTableFeatures() {
  // Auto format numbers
  const nominalCells = document.querySelectorAll(".nominal, .currency");
  nominalCells.forEach((cell) => {
    if (cell.textContent.match(/^\d+$/)) {
      const number = parseInt(cell.textContent);
      cell.textContent = "Rp " + number.toLocaleString("id-ID");
    }
  });

  // Table row hover effects
  const tables = document.querySelectorAll("table");
  tables.forEach((table) => {
    const rows = table.querySelectorAll("tbody tr");
    rows.forEach((row) => {
      row.addEventListener("mouseenter", function () {
        this.style.backgroundColor = "#f8f9fa";
      });
      row.addEventListener("mouseleave", function () {
        this.style.backgroundColor = "";
      });
    });
  });
}

/**
 * Dashboard statistics animation
 */
function initDashboardStats() {
  const statNumbers = document.querySelectorAll(".stat-number");
  statNumbers.forEach((stat) => {
    const finalValue = parseInt(stat.textContent) || 0;
    animateNumber(stat, 0, finalValue, 2000);
  });
}

/**
 * Animate number counter
 */
function animateNumber(element, start, end, duration) {
  const startTime = performance.now();

  function updateNumber(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const current = Math.floor(progress * (end - start) + start);

    element.textContent = current.toLocaleString("id-ID");

    if (progress < 1) {
      requestAnimationFrame(updateNumber);
    }
  }

  requestAnimationFrame(updateNumber);
}

/**
 * Get field label for validation
 */
function getFieldLabel(field) {
  const label = field.parentElement.querySelector("label");
  if (label) {
    return label.textContent.replace(":", "");
  }
  return field.name || field.id || "Field";
}

/**
 * Show alert message
 */
function showAlert(type, message) {
  // Remove existing alerts
  const existingAlerts = document.querySelectorAll(".js-alert");
  existingAlerts.forEach((alert) => alert.remove());

  // Create new alert
  const alert = document.createElement("div");
  alert.className = `alert alert-${type} js-alert`;
  alert.style.position = "fixed";
  alert.style.top = "20px";
  alert.style.left = "50%";
  alert.style.transform = "translateX(-50%)";
  alert.style.zIndex = "9999";
  alert.style.maxWidth = "500px";
  alert.style.width = "90%";
  alert.textContent = message;

  document.body.appendChild(alert);

  // Auto remove after 5 seconds
  setTimeout(() => {
    alert.remove();
  }, 5000);

  // Click to remove
  alert.addEventListener("click", () => {
    alert.remove();
  });
}

/**
 * Show loading state
 */
function showLoadingState(form) {
  const submitButton = form.querySelector(
    'button[type="submit"], input[type="submit"]'
  );
  if (submitButton) {
    submitButton.disabled = true;
    submitButton.innerHTML = "⏳ Memproses...";
    submitButton.classList.add("loading");
  }
}

/**
 * Print function for bukti pembayaran
 */
function printBukti() {
  window.print();
}

/**
 * Format currency input
 */
function formatCurrency(input) {
  let value = input.value.replace(/[^\d]/g, "");
  if (value) {
    value = parseInt(value).toLocaleString("id-ID");
    input.value = value;
  }
}

/**
 * Auto resize textarea
 */
function autoResizeTextarea(textarea) {
  textarea.style.height = "auto";
  textarea.style.height = textarea.scrollHeight + "px";
}

/**
 * Search table functionality
 */
function searchTable(searchInput, tableId) {
  const table = document.getElementById(tableId);
  const rows = table.querySelectorAll("tbody tr");
  const searchTerm = searchInput.value.toLowerCase();

  rows.forEach((row) => {
    const text = row.textContent.toLowerCase();
    if (text.includes(searchTerm)) {
      row.style.display = "";
    } else {
      row.style.display = "none";
    }
  });
}

/**
 * Export table to CSV
 */
function exportTableToCSV(tableId, filename) {
  const table = document.getElementById(tableId);
  const rows = table.querySelectorAll("tr");
  let csv = [];

  for (let i = 0; i < rows.length; i++) {
    const row = rows[i];
    const cols = row.querySelectorAll("td, th");
    let csvRow = [];

    for (let j = 0; j < cols.length - 1; j++) {
      // Skip action column
      csvRow.push('"' + cols[j].textContent.trim() + '"');
    }
    csv.push(csvRow.join(","));
  }

  downloadCSV(csv.join("\n"), filename);
}

/**
 * Download CSV file
 */
function downloadCSV(csv, filename) {
  const csvFile = new Blob([csv], { type: "text/csv" });
  const downloadLink = document.createElement("a");
  downloadLink.download = filename + ".csv";
  downloadLink.href = window.URL.createObjectURL(csvFile);
  downloadLink.style.display = "none";
  document.body.appendChild(downloadLink);
  downloadLink.click();
  document.body.removeChild(downloadLink);
}

/**
 * Utility functions
 */
const Utils = {
  // Format date to Indonesian format
  formatDate: function (date) {
    const months = [
      "Januari",
      "Februari",
      "Maret",
      "April",
      "Mei",
      "Juni",
      "Juli",
      "Agustus",
      "September",
      "Oktober",
      "November",
      "Desember",
    ];
    const d = new Date(date);
    return d.getDate() + " " + months[d.getMonth()] + " " + d.getFullYear();
  },

  // Format currency
  formatCurrency: function (amount) {
    return "Rp " + parseInt(amount).toLocaleString("id-ID");
  },

  // Validate Indonesian phone number
  validatePhone: function (phone) {
    const regex = /^(\+62|62|0)8[1-9][0-9]{6,9}$/;
    return regex.test(phone);
  },

  // Generate random ID
  generateId: function () {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
  },
};

// Global functions for inline usage
window.confirmDelete = function () {
  return confirm(
    "Yakin ingin menghapus data ini?\n\nData yang sudah dihapus tidak dapat dikembalikan."
  );
};

window.printPage = function () {
  window.print();
};

window.goBack = function () {
  history.back();
};

// Console info
console.log("🎓 Sistem Informasi Pembayaran SPP - SMK Ma'arif NU 1 Kemranjen");
console.log("📅 Loaded at:", new Date().toLocaleString("id-ID"));
console.log("🔧 JavaScript initialized successfully");
