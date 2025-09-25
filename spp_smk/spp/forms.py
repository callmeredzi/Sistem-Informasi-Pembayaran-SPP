from django import forms
from .models import Siswa, Pembayaran

class SiswaForm(forms.ModelForm):
    class Meta:
        model = Siswa
        fields = ['nis', 'nama', 'kelas', 'jurusan', 'jenis_kelamin']
        widgets = {
            'nis': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Masukkan NIS'}),
            'nama': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Masukkan nama lengkap'}),
            'kelas': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Contoh: XII TKJ 1'}),
            'jurusan': forms.Select(attrs={'class': 'form-select'}),
            'jenis_kelamin': forms.RadioSelect(attrs={'class': 'form-radio'}),
        }
        labels = {
            'nis': 'NIS',
            'nama': 'Nama Lengkap',
            'kelas': 'Kelas',
            'jurusan': 'Jurusan',
            'jenis_kelamin': 'Jenis Kelamin',
        }

    def clean_nis(self):
        nis = self.cleaned_data['nis']
        if len(nis) < 5:
            raise forms.ValidationError("NIS harus minimal 5 karakter")
        return nis

class PembayaranForm(forms.ModelForm):
    class Meta:
        model = Pembayaran
        fields = ['siswa', 'bulan_spp', 'tanggal', 'nominal', 'metode', 'status', 'keterangan']
        widgets = {
            'siswa': forms.Select(attrs={'class': 'form-select'}),
            'bulan_spp': forms.Select(attrs={'class': 'form-select'}),
            'tanggal': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'nominal': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Masukkan nominal pembayaran'}),
            'metode': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'keterangan': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3, 'placeholder': 'Keterangan tambahan (opsional)'}),
        }
        labels = {
            'siswa': 'Siswa',
            'bulan_spp': 'Bulan SPP',
            'tanggal': 'Tanggal Pembayaran',
            'nominal': 'Nominal (Rp)',
            'metode': 'Metode Pembayaran',
            'status': 'Status',
            'keterangan': 'Keterangan',
        }

    def clean_nominal(self):
        nominal = self.cleaned_data['nominal']
        if nominal <= 0:
            raise forms.ValidationError("Nominal harus lebih dari 0")
        return nominal
