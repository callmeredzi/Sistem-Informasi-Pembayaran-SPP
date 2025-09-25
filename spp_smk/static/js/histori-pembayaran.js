// Histori Pembayaran JavaScript - Simple Version
document.addEventListener('DOMContentLoaded', function() {
    console.log('Histori Pembayaran JS loaded - Simple Version');
    
    // Add event listeners for bukti buttons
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

// Function to add event listener for edit metode dropdown (global scope)
function addEditMetodeListener() {
    console.log('=== addEditMetodeListener called ===');
    const editMetodeElement = document.getElementById('editMetode');
    
    console.log('editMetode element found:', !!editMetodeElement);
    if (editMetodeElement) {
        console.log('Current value:', editMetodeElement.value);
        console.log('Available options:', Array.from(editMetodeElement.options).map(opt => ({value: opt.value, text: opt.text})));
        
        // Remove existing listener to prevent duplicates
        editMetodeElement.removeEventListener('change', toggleEditBuktiTransfer);
        
        // Add fresh listener
        editMetodeElement.addEventListener('change', function(e) {
            console.log('=== METODE CHANGED ===');
            console.log('New value:', e.target.value);
            console.log('Calling toggleEditBuktiTransfer...');
            toggleEditBuktiTransfer();
        });
        
        console.log('✅ Edit metode listener added successfully');
    } else {
        console.warn('❌ editMetode element not found when trying to add listener');
    }
}

// Toggle Edit Bukti Transfer Field (sama seperti form tambah pembayaran)
function toggleEditBuktiTransfer() {
    console.log('=== toggleEditBuktiTransfer called ===');
    
    const editMetodeElement = document.getElementById('editMetode');
    const buktiTransferGroup = document.getElementById('edit_bukti_transfer_group');
    const buktiTransferInput = document.getElementById('editBuktiTransfer');
    
    console.log('Elements found:', {
        editMetode: !!editMetodeElement,
        editMetodeValue: editMetodeElement ? editMetodeElement.value : 'not found',
        buktiGroup: !!buktiTransferGroup,
        buktiInput: !!buktiTransferInput
    });
    
    if (!editMetodeElement || !buktiTransferGroup || !buktiTransferInput) {
        console.error('Elements not found for bukti transfer toggle');
        return;
    }
    
    const metodeValue = editMetodeElement.value;
    console.log('Current metode value:', metodeValue);
    console.log('Checking if metode === "transfer":', metodeValue === 'transfer');
    console.log('Value type:', typeof metodeValue);
    console.log('Value length:', metodeValue.length);
    
    if (metodeValue === 'transfer') {
        console.log('✅ Showing bukti transfer field');
        buktiTransferGroup.style.display = 'block';
        buktiTransferInput.required = true;
    } else {
        console.log('❌ Hiding bukti transfer field (metode is:', metodeValue, ')');
        buktiTransferGroup.style.display = 'none';
        buktiTransferInput.required = false;
        buktiTransferInput.value = ''; // Clear file selection seperti form asli
    }
    
    console.log('Final display style:', buktiTransferGroup.style.display);
    console.log('=== toggleEditBuktiTransfer END ===');
}

// Test function untuk debugging - bisa dipanggil dari console
window.testToggle = function() {
    console.log('=== MANUAL TEST ===');
    const editMetode = document.getElementById('editMetode');
    if (editMetode) {
        console.log('Setting editMetode to transfer...');
        editMetode.value = 'transfer';
        toggleEditBuktiTransfer();
    }
}

// Simple JavaScript seperti di pembayaran-form.js
document.addEventListener('DOMContentLoaded', function() {
    // Handle metode pembayaran change untuk edit form (sama persis seperti form pembayaran)
    const editMetodePembayaranElement = document.getElementById('edit_metode_pembayaran');
    if (editMetodePembayaranElement) {
        editMetodePembayaranElement.addEventListener('change', function(e) {
            const buktiTransferGroup = document.getElementById('edit_bukti_transfer_group');
            const buktiTransferInput = document.getElementById('edit_bukti_transfer');
            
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
});

// Edit Pembayaran Function (disederhanakan)
function editPembayaran(id, nama, periode, nominal, tanggal, keterangan, status, metode, buktiTransfer) {
    // Set form action
    const editForm = document.getElementById('editForm');
    editForm.action = `/pembayaran/edit/${id}/`;
    
    // Fill form fields
    document.getElementById('editNamaSiswa').value = nama || '';
    document.getElementById('editPeriode').value = periode || '';
    document.getElementById('editNominal').value = nominal || '';
    document.getElementById('editTanggal').value = tanggal || '';
    document.getElementById('editKeterangan').value = keterangan || '';
    document.getElementById('editStatus').value = status || '';
    document.getElementById('edit_metode_pembayaran').value = metode || '';
    
    // Trigger change event untuk menampilkan/menyembunyikan field berdasarkan metode saat ini
    const editMetodeElement = document.getElementById('edit_metode_pembayaran');
    if (editMetodeElement) {
        editMetodeElement.dispatchEvent(new Event('change'));
    }
    
        // Show existing bukti transfer info if available
    if (metode === 'transfer' && buktiTransfer) {
        const currentBuktiInfo = document.getElementById('currentBuktiInfo');
        const currentBuktiName = document.getElementById('currentBuktiName');
        if (currentBuktiInfo && currentBuktiName) {
            currentBuktiInfo.style.display = 'block';
            currentBuktiName.textContent = buktiTransfer;
        }
    }
    
    // Show modal
    document.getElementById('editModal').style.display = 'block';
    
    // Focus on first editable field
    setTimeout(() => {
        document.getElementById('editNominal').focus();
    }, 100);
}

// Close Modal Function
function closeModal() {
    document.getElementById('editModal').style.display = 'none';
}

// Close modal when clicking outside
window.addEventListener('click', function(event) {
    const editModal = document.getElementById('editModal');
    const buktiModal = document.getElementById('buktiModal');
    
    if (event.target === editModal) {
        closeModal();
    }
    
    if (event.target === buktiModal) {
        closeBuktiModal();
    }
});

// Close modal with Escape key
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeModal();
        closeBuktiModal();
    }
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
    document.getElementById('buktiModal').style.display = 'none';
}

console.log('Simple Histori Pembayaran functions loaded:', {
    editPembayaran: typeof editPembayaran,
    closeModal: typeof closeModal
});
