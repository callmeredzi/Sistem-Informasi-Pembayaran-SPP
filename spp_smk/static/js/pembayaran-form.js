// Pembayaran Form JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Set tanggal hari ini secara otomatis
    const today = new Date().toISOString().split('T')[0];
    const tanggalBayarElement = document.getElementById('tanggal_bayar');
    if (tanggalBayarElement) {
        tanggalBayarElement.value = today;
    }
    
    // Set tahun current sebagai default
    const currentYear = new Date().getFullYear();
    const tahunElement = document.getElementById('tahun');
    if (tahunElement) {
        tahunElement.value = currentYear;
    }
    
    // Handle metode pembayaran change
    const metodePembayaranElement = document.getElementById('metode_pembayaran');
    if (metodePembayaranElement) {
        metodePembayaranElement.addEventListener('change', function(e) {
            const buktiTransferGroup = document.getElementById('bukti_transfer_group');
            const buktiTransferInput = document.getElementById('bukti_transfer');
            
            if (e.target.value === 'transfer') {
                buktiTransferGroup.style.display = 'block';
                buktiTransferInput.required = true;
            } else {
                buktiTransferGroup.style.display = 'none';
                buktiTransferInput.required = false;
                buktiTransferInput.value = ''; // Clear file input
            }
        });
    }
    
    // Handle status pembayaran change
    const statusElement = document.getElementById('status');
    if (statusElement) {
        statusElement.addEventListener('change', function(e) {
            if (e.target.value === 'belum_lunas') {
                // Konfirmasi kepada user
                const isConfirmed = confirm('Status "Belum Lunas" digunakan untuk mencatat pembayaran yang belum dibayarkan. Lanjutkan?');
                if (!isConfirmed) {
                    e.target.value = 'lunas';
                }
            }
        });
    }
    
    // Format number input when user finishes typing (onblur)
    const jumlahElement = document.getElementById('jumlah');
    if (jumlahElement) {
        // Format pada saat blur (saat user selesai input)
        jumlahElement.addEventListener('blur', function(e) {
            let value = e.target.value.replace(/[^\d]/g, '');
            if (value) {
                // Format dengan Rp dan pemisah ribuan
                e.target.value = 'Rp ' + new Intl.NumberFormat('id-ID').format(value);
            }
        });
        
        // Remove formatting when user starts typing (onfocus)
        jumlahElement.addEventListener('focus', function(e) {
            // Hapus semua kecuali angka
            let value = e.target.value.replace(/[^\d]/g, '');
            e.target.value = value;
        });
        
        // Validasi input hanya angka
        jumlahElement.addEventListener('keypress', function(e) {
            const charCode = e.which ? e.which : e.keyCode;
            // Tolak jika bukan angka (kode 48-57 adalah angka 0-9)
            if (charCode < 48 || charCode > 57) {
                e.preventDefault();
                return false;
            }
            return true;
        });
    }
    
    // Remove formatting before submit
    const formElement = document.querySelector('form');
    if (formElement) {
        formElement.addEventListener('submit', function(e) {
            const jumlahInput = document.getElementById('jumlah');
            if (jumlahInput) {
                // Hapus semua format dan konversi ke angka murni
                jumlahInput.value = jumlahInput.value.replace(/[^\d]/g, '');
                
                // Validasi nilai maksimum (jika diperlukan)
                const maxValue = Number.MAX_SAFE_INTEGER; // Maksimum yang dapat ditangani JavaScript dengan aman
                const currentValue = parseInt(jumlahInput.value, 10);
                
                if (currentValue > maxValue) {
                    alert(`Jumlah pembayaran terlalu besar. Maksimum: ${maxValue.toLocaleString('id-ID')}`);
                    e.preventDefault();
                    return false;
                }
            }
        });
    }
    
    // Add event listeners for bukti buttons in sidebar
    document.addEventListener('click', function(event) {
        if (event.target.classList.contains('btn-bukti')) {
            console.log('Bukti button clicked!');
            
            const imageUrl = event.target.getAttribute('data-image-url');
            const namaSiswa = event.target.getAttribute('data-nama-siswa');
            const periode = event.target.getAttribute('data-periode');
            
            console.log('Data from button:', { imageUrl, namaSiswa, periode });
            
            if (imageUrl && namaSiswa && periode) {
                showBuktiModal(imageUrl, namaSiswa, periode);
            } else {
                console.error('Missing data attributes:', { imageUrl, namaSiswa, periode });
            }
        }
    });
});

// Show Bukti Transfer Modal
function showBuktiModal(imageUrl, namaSiswa, periode) {
    console.log('=== SHOW BUKTI MODAL CALLED ===');
    console.log('Parameters:', { imageUrl, namaSiswa, periode });
    
    try {
        // Check if elements exist
        const buktiTitle = document.getElementById('buktiTitle');
        const buktiImage = document.getElementById('buktiImage');
        const buktiDetails = document.getElementById('buktiDetails');
        const downloadBukti = document.getElementById('downloadBukti');
        const buktiModal = document.getElementById('buktiModal');
        
        console.log('Elements found:', {
            buktiTitle: !!buktiTitle,
            buktiImage: !!buktiImage,
            buktiDetails: !!buktiDetails,
            downloadBukti: !!downloadBukti,
            buktiModal: !!buktiModal
        });
        
        if (!buktiModal) {
            console.error('buktiModal element not found!');
            return;
        }
        
        // Set modal content
        if (buktiTitle) buktiTitle.textContent = `🖼️ Bukti Transfer - ${namaSiswa}`;
        if (buktiImage) buktiImage.src = imageUrl;
        if (buktiDetails) buktiDetails.textContent = `Bukti transfer pembayaran SPP ${namaSiswa} untuk periode ${periode}`;
        if (downloadBukti) downloadBukti.href = imageUrl;
        
        // Show modal
        buktiModal.style.display = 'block';
        console.log('Modal should be visible now');
        
    } catch (error) {
        console.error('Error in showBuktiModal:', error);
    }
}

// Close Bukti Modal Function
function closeBuktiModal() {
    const buktiModal = document.getElementById('buktiModal');
    if (buktiModal) {
        buktiModal.style.display = 'none';
    }
}
