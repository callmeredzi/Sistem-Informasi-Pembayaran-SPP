from django.contrib import admin
from .models import User, Siswa, Pembayaran

class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'nama_lengkap', 'role', 'is_staff')
    search_fields = ('username', 'nama_lengkap', 'role')

class SiswaAdmin(admin.ModelAdmin):
    list_display = ('nis', 'nama', 'kelas', 'jurusan', 'jenis_kelamin')
    search_fields = ('nis', 'nama', 'kelas', 'jurusan')

class PembayaranAdmin(admin.ModelAdmin):
    list_display = ('invoice_id', 'siswa', 'bulan_spp', 'tanggal', 'nominal', 'status', 'metode')
    list_filter = ('status', 'metode', 'bulan_spp')
    search_fields = ('siswa__nama', 'bulan_spp', 'invoice_id')
    readonly_fields = ('invoice_id',)  # Invoice auto-generate, tidak bisa diedit manual

admin.site.register(User, UserAdmin)
admin.site.register(Siswa, SiswaAdmin)
admin.site.register(Pembayaran, PembayaranAdmin)
