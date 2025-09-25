// JavaScript untuk mengontrol dropdown export Excel
document.addEventListener('DOMContentLoaded', function() {
    // Mendapatkan elemen dropdown button dan konten
    const exportDropdownBtn = document.getElementById('exportDropdownBtn');
    const exportDropdownContent = document.getElementById('exportDropdownContent');
    
    // Jika elemen ditemukan, tambahkan event listener
    if (exportDropdownBtn && exportDropdownContent) {
        // Toggle dropdown saat tombol diklik
        exportDropdownBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            exportDropdownContent.classList.toggle('show');
        });
        
        // Menutup dropdown saat mengklik di luar
        document.addEventListener('click', function(e) {
            if (!exportDropdownBtn.contains(e.target)) {
                if (exportDropdownContent.classList.contains('show')) {
                    exportDropdownContent.classList.remove('show');
                }
            }
        });
    }
});
