from django.urls import path
from django.shortcuts import render
from django.http import HttpResponse
from . import views

urlpatterns = [
    # ===== AUTHENTICATION =====
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('test/', views.test_pembayaran_simple, name='test_pembayaran'),  # Test URL
    path('simple-test/', lambda request: HttpResponse("Server Django berjalan dengan baik!"), name='simple_test'),
    
    # ===== DASHBOARD =====
    path('dashboard/bendahara/', views.dashboard_bendahara, name='dashboard_bendahara'),
    path('dashboard/kesiswaan/', views.dashboard_kesiswaan, name='dashboard_kesiswaan'),
    
    # ===== CRUD SISWA (Wakil Kesiswaan) =====
    path('siswa/kelola/', views.kelola_siswa, name='kelola_siswa'),
    path('siswa/hapus/<int:siswa_id>/', views.hapus_siswa, name='hapus_siswa'),
    path('siswa/data/<int:siswa_id>/', views.get_siswa_data, name='get_siswa_data'),
    
    # ===== CRUD PEMBAYARAN (Bendahara) =====
    path('pembayaran/', views.daftar_pembayaran, name='daftar_pembayaran'),
    path('pembayaran/histori/', views.histori_pembayaran, name='histori_pembayaran'),
    
    # ===== FITUR EDIT & DELETE PEMBAYARAN =====
    path('pembayaran/edit/<int:id_pembayaran>/', views.edit_pembayaran, name='edit_pembayaran'),
    path('pembayaran/delete/<int:id_pembayaran>/', views.delete_pembayaran, name='delete_pembayaran'),
    
    # Debug CSRF
    path('debug-csrf/', lambda request: render(request, 'debug_csrf.html'), name='debug_csrf'),
    
    # ===== BUKTI PEMBAYARAN =====
    path('pembayaran/bukti/<int:id_pembayaran>/', views.bukti_pembayaran, name='bukti_pembayaran'),
    path('pembayaran/bukti/<int:id_pembayaran>/pdf/', views.bukti_pembayaran_pdf, name='bukti_pembayaran_pdf'),
    
    # ===== LAPORAN SPP (Bendahara) =====
    path('laporan/', views.laporan_pembayaran, name='laporan_pembayaran'),
    path('laporan/export-siswa/', views.export_laporan_pembayaran_siswa_excel, name='export_laporan_pembayaran_siswa_excel'),
    path('laporan/export-siswa-pdf/', views.export_laporan_pembayaran_siswa_pdf, name='export_laporan_pembayaran_siswa_pdf'),
    
    # ===== AJAX ENDPOINTS (Optional) =====
    path('ajax/search-siswa/', views.search_siswa_ajax, name='search_siswa_ajax'),
]
