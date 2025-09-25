// Siswa Kelola JavaScript Functions
document.addEventListener('DOMContentLoaded', function() {
    
    // Form toggle functions
    window.toggleForm = function() {
        document.getElementById('formModal').style.display = 'flex';
        document.getElementById('modalTitle').textContent = 'Tambah Siswa';
        document.getElementById('formAction').value = 'add';
        document.getElementById('submitBtn').textContent = 'Simpan';
        
        // Clear form
        clearForm();
    }

    window.closeForm = function() {
        document.getElementById('formModal').style.display = 'none';
        clearForm();
    }

    function clearForm() {
        document.getElementById('nisInput').value = '';
        document.getElementById('namaInput').value = '';
        document.getElementById('kelasInput').value = '';
        document.getElementById('jurusanInput').value = '';
        document.getElementById('jenisKelaminInput').value = '';
        document.getElementById('siswaId').value = '';
    }

    window.editSiswa = function(id) {
        // Fetch siswa data menggunakan AJAX
        fetch('/siswa/data/' + id + '/')
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                    return;
                }
                
                // Populate form dengan data siswa
                document.getElementById('nisInput').value = data.nis;
                document.getElementById('namaInput').value = data.nama;
                document.getElementById('kelasInput').value = data.kelas;
                document.getElementById('jurusanInput').value = data.jurusan;
                document.getElementById('jenisKelaminInput').value = data.jenis_kelamin;
                document.getElementById('siswaId').value = data.id_siswa;
                
                // Show modal untuk edit
                document.getElementById('formModal').style.display = 'flex';
                document.getElementById('modalTitle').textContent = 'Edit Siswa';
                document.getElementById('formAction').value = 'edit';
                document.getElementById('submitBtn').textContent = 'Update';
            })
            .catch(error => {
                alert('Terjadi kesalahan: ' + error);
            });
    }

    window.deleteSiswa = function(id) {
        if (confirm('Apakah Anda yakin ingin menghapus siswa ini?')) {
            // Create a form to submit the delete request
            var form = document.createElement('form');
            form.method = 'POST';
            form.action = '/siswa/hapus/' + id + '/';
            
            // Add CSRF token
            var csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
            if (csrfToken) {
                var csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrfmiddlewaretoken';
                csrfInput.value = csrfToken.value;
                form.appendChild(csrfInput);
            }
            
            document.body.appendChild(form);
            form.submit();
        }
    }

    // Close modal when clicking outside
    window.onclick = function(event) {
        var modal = document.getElementById('formModal');
        if (modal && event.target == modal) {
            modal.style.display = 'none';
        }
    }
});
