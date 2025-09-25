from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Siswa, Pembayaran
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.db import models
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from .utils_laporan import filter_laporan_spp, generate_laporan_ringkas_by_month

# ✅ TEST VIEW (for debugging)
def test_pembayaran_simple(request):
    """Simple test view to verify pembayaran system works"""
    
    print("=== TEST PEMBAYARAN SIMPLE ===")
    
    if request.user.is_authenticated:
        print(f"User: {request.user.username}")
        print(f"Role: {request.user.role}")
        print(f"Authenticated: {request.user.is_authenticated}")
        user_info = f"Username: {request.user.username}, Role: {request.user.role}"
        auth_status = "Authenticated: True"
    else:
        print("User: Anonymous")
        print("Authenticated: False")
        user_info = "Username: Anonymous"
        auth_status = "Authenticated: False"
    
    # Get siswa count
    siswa_count = Siswa.objects.count()
    print(f"Siswa count: {siswa_count}")
    
    # Check session
    session_info = f"Session keys: {list(request.session.keys())}"
    print(f"Session: {session_info}")
    
    # Simple HTML response
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Pembayaran</title>
        <style>
            body {{ font-family: Arial; margin: 40px; }}
            .success {{ color: green; font-weight: bold; }}
            .info {{ color: blue; }}
            .error {{ color: red; }}
        </style>
    </head>
    <body>
        <h1>🔧 Debug Sistem Pembayaran</h1>
        
        <div class="info">
            <h3>Authentication Status:</h3>
            <p>{auth_status}</p>
            <p>{user_info}</p>
            <p>Session: {session_info}</p>
        </div>
        
        <div class="info">
            <h3>Database Info:</h3>
            <p>Total Siswa: {siswa_count}</p>
        </div>
        
        <div>
            <h3>Test Links:</h3>
            <a href="/pembayaran/" target="_blank">🔗 Form Pembayaran Lengkap</a><br><br>
            <a href="/dashboard/bendahara/" target="_blank">🔗 Dashboard Bendahara</a><br><br>
            <a href="/" target="_blank">🔗 Login Page</a><br><br>
            <a href="/logout/" target="_blank">🔗 Logout</a>
        </div>
        
        <div style="margin-top: 30px; padding: 15px; background: #f0f0f0; border-radius: 5px;">
            <h4>Manual Login Test:</h4>
            <form method="post" action="/" target="_blank">
                <input type="hidden" name="csrfmiddlewaretoken" value="dummy">
                <p>Username: <input type="text" name="username" value="admin"></p>
                <p>Password: <input type="password" name="password" value="admin123"></p>
                <button type="submit">Login</button>
            </form>
        </div>
        
        <div style="margin-top: 20px; padding: 15px; background: #ffe6e6; border-radius: 5px;">
            <h4>Direct Access Test (No Auth Required):</h4>
            <p>Coba buka di browser biasa: <strong>http://localhost:8001/test/</strong></p>
            <p>Kemudian: <strong>http://localhost:8001/pembayaran/</strong></p>
        </div>
    </body>
    </html>
    """
    
    return HttpResponse(html)

# ✅ LOGIN
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.role == 'bendahara':
                return redirect('dashboard_bendahara')
            elif user.role == 'wakil_kesiswaan':
                return redirect('dashboard_kesiswaan')
            else:
                logout(request)
                messages.error(request, "Role pengguna tidak dikenali.")
        else:
            messages.error(request, "Username atau password salah.")
    return render(request, 'login.html')

# ✅ LOGOUT
def logout_view(request):
    logout(request)
    return redirect('login')

# ✅ DASHBOARD ROLE-BASED
@login_required
def dashboard_bendahara(request):
    # Cek role - hanya bendahara yang bisa akses
    if request.user.role != 'bendahara':
        return redirect('login')
    
    # Get statistics
    total_siswa = Siswa.objects.count()
    total_pembayaran = Pembayaran.objects.count()
    
    # Calculate students who have paid and haven't paid for CURRENT month
    from django.utils import timezone
    current_month = timezone.now().month
    current_year = timezone.now().year
    
    # Get unique students who have paid this month
    siswa_sudah_bayar = Pembayaran.objects.filter(
        tanggal__month=current_month,
        tanggal__year=current_year
    ).values('siswa').distinct().count()
    
    siswa_belum_bayar = total_siswa - siswa_sudah_bayar
    
    # Calculate total payment amount for current month
    total_pembayaran_bulan = Pembayaran.objects.filter(
        tanggal__month=current_month,
        tanggal__year=current_year
    ).aggregate(total=models.Sum('nominal'))['total'] or 0
    
    # Format rupiah
    total_pembayaran_formatted = f"{total_pembayaran_bulan:,.0f}".replace(',', '.')
    
    # Get current month name for display
    month_names = {
        1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April', 5: 'Mei', 6: 'Juni',
        7: 'Juli', 8: 'Agustus', 9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember'
    }
    current_month_name = month_names.get(current_month, f'Bulan {current_month}')
    
    # Get daily payment data for last 7 days (for chart)
    from django.db.models import Sum
    from datetime import datetime, timedelta
    from collections import defaultdict
    
    # Calculate 7 hari terakhir dari hari ini kebelakang
    today = timezone.now().date()
    daily_payments = []
    daily_labels = []
    
    for i in range(6, -1, -1):  # 6, 5, 4, 3, 2, 1, 0 (7 hari terakhir)
        target_date = today - timedelta(days=i)
        
        # Get total payments for this specific date
        day_total = Pembayaran.objects.filter(
            tanggal__year=target_date.year,
            tanggal__month=target_date.month,
            tanggal__day=target_date.day
        ).aggregate(total=Sum('nominal'))['total'] or 0
        
        # Convert to millions for chart display
        day_total_millions = day_total / 1000000 if day_total > 0 else 0
        
        daily_payments.append(round(day_total_millions, 1))
        daily_labels.append(target_date.strftime('%d/%m'))
    
    context = {
        'total_siswa': total_siswa,
        'sudah_bayar': siswa_sudah_bayar,
        'belum_bayar': siswa_belum_bayar,
        'total_pembayaran_bulan': total_pembayaran_formatted,
        'current_month_name': current_month_name,
        'current_year': current_year,
        'daily_payments': daily_payments,
        'daily_labels': daily_labels,
        'jumlah_siswa': total_siswa,  # Keep for backward compatibility
        'jumlah_pembayaran': total_pembayaran,  # Keep for backward compatibility
    }
    
    return render(request, 'dashboard_bendahara.html', context)

@login_required
def dashboard_kesiswaan(request):
    # Cek role - hanya wakil kesiswaan yang bisa akses
    if request.user.role != 'wakil_kesiswaan':
        return redirect('login')
    
    # Get total siswa
    total_siswa = Siswa.objects.count()
    
    # Get gender statistics
    laki_laki = Siswa.objects.filter(jenis_kelamin='L').count()
    perempuan = Siswa.objects.filter(jenis_kelamin='P').count()
    
    # Get class statistics
    kelas_x = Siswa.objects.filter(kelas='X').count()
    kelas_xi = Siswa.objects.filter(kelas='XI').count()
    kelas_xii = Siswa.objects.filter(kelas='XII').count()
    
    return render(request, 'dashboard_kesiswaan.html', {
        'total_siswa': total_siswa,
        'laki_laki': laki_laki,
        'perempuan': perempuan,
        'kelas_x': kelas_x,
        'kelas_xi': kelas_xi,
        'kelas_xii': kelas_xii,
    })

# ✅ PEMBAYARAN (Hanya Bendahara) - ENHANCED DEBUG VERSION
@login_required
def daftar_pembayaran(request):
    print("=== DEBUG daftar_pembayaran START ===")
    print(f"User authenticated: {request.user.is_authenticated}")
    
    if request.user.is_authenticated:
        print(f"User: {request.user.username}")
        print(f"User role: '{request.user.role}'")
        print(f"Is bendahara: {request.user.role == 'bendahara'}")
    
    # More lenient role check for debugging
    if not request.user.is_authenticated:
        print("User not authenticated - redirecting to login")
        return redirect('login')
        
    if request.user.role != 'bendahara':
        print(f"User role '{request.user.role}' != 'bendahara' - redirecting to login")
        return redirect('login')
    
    # Get all students for form with search capability
    search = request.GET.get('search_siswa', '')
    if search:
        siswa_list = Siswa.objects.filter(
            models.Q(nama__icontains=search) |
            models.Q(nis__icontains=search)
        ).order_by('kelas', 'nama')
    else:
        siswa_list = Siswa.objects.all().order_by('kelas', 'nama')
    
    print(f"Total siswa: {siswa_list.count()}")
    
    # Handle form submission
    if request.method == 'POST':
        print("POST request received")
        try:
            siswa_id = request.POST.get('siswa')
            bulan = request.POST.get('bulan')
            tahun = request.POST.get('tahun')
            jumlah = request.POST.get('jumlah')
            tanggal_bayar = request.POST.get('tanggal_bayar')
            metode_pembayaran = request.POST.get('metode_pembayaran')
            bukti_transfer = request.FILES.get('bukti_transfer')
            keterangan = request.POST.get('keterangan', '')
            
            if siswa_id and bulan and tahun and jumlah and tanggal_bayar and metode_pembayaran:
                siswa = get_object_or_404(Siswa, id_siswa=siswa_id)
                
                # Validasi bukti transfer jika metode transfer
                if metode_pembayaran == 'transfer' and not bukti_transfer:
                    messages.error(request, "Bukti transfer wajib diupload untuk metode transfer!")
                    return redirect('daftar_pembayaran')
                
                # Convert bulan number to month name
                bulan_names = {
                    '01': 'januari', '02': 'februari', '03': 'maret', '04': 'april',
                    '05': 'mei', '06': 'juni', '07': 'juli', '08': 'agustus',
                    '09': 'september', '10': 'oktober', '11': 'november', '12': 'desember'
                }
                bulan_spp = f"{bulan_names.get(bulan)}-{tahun}"
                
                # Check if payment already exists for this period
                existing_payment = Pembayaran.objects.filter(
                    siswa=siswa, bulan_spp=bulan_spp
                ).first()
                
                if existing_payment:
                    messages.warning(request, f"Pembayaran untuk {siswa.nama} bulan {bulan}/{tahun} sudah ada!")
                else:
                    # Create new payment
                    status = request.POST.get('status', 'lunas')
                    pembayaran = Pembayaran.objects.create(
                        siswa=siswa,
                        bulan_spp=bulan_spp,
                        nominal=int(jumlah),
                        tanggal=tanggal_bayar,
                        metode=metode_pembayaran,
                        bukti_transfer=bukti_transfer if metode_pembayaran == 'transfer' else None,
                        keterangan=keterangan,
                        status=status
                    )
                    messages.success(request, f"Pembayaran {metode_pembayaran} untuk {siswa.nama} berhasil dicatat!")
            else:
                messages.error(request, "Semua field wajib harus diisi!")
                
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan: {str(e)}")
        
        return redirect('daftar_pembayaran')
    
    # Get recent payments for history section
    recent_payments = Pembayaran.objects.select_related('siswa').order_by('-tanggal')[:5]
    print(f"Recent payments: {recent_payments.count()}")
    
    # Get summary statistics
    from django.utils import timezone
    today = timezone.now().date()
    
    # Today's transactions
    transaksi_hari_ini = Pembayaran.objects.filter(tanggal=today).count()
    total_hari_ini = Pembayaran.objects.filter(tanggal=today).aggregate(
        total=models.Sum('nominal')
    )['total'] or 0
    
    # This month's transactions
    transaksi_bulan_ini = Pembayaran.objects.filter(
        tanggal__month=today.month,
        tanggal__year=today.year
    ).count()
    total_bulan_ini = Pembayaran.objects.filter(
        tanggal__month=today.month,
        tanggal__year=today.year
    ).aggregate(total=models.Sum('nominal'))['total'] or 0

    context = {
        'siswa_list': siswa_list,
        'recent_payments': recent_payments,
        'transaksi_hari_ini': transaksi_hari_ini,
        'total_hari_ini': total_hari_ini,
        'transaksi_bulan_ini': transaksi_bulan_ini,
        'total_bulan_ini': total_bulan_ini,
        'current_date': today,
        'search_siswa': search,  # Untuk maintain search term
    }
    
    print(f"Context data: siswa_list={len(context['siswa_list'])}, recent_payments={len(context['recent_payments'])}")
    print("=== END DEBUG ===")
    
    return render(request, 'pembayaran/form.html', context)

# ✅ HISTORI PEMBAYARAN - SIMPLIFIED WITH SEARCH ONLY (NAMA DAN NIS)
@login_required
def histori_pembayaran(request):
    if request.user.role != 'bendahara':
        return redirect('login')
    
    # Get search parameter only (nama dan NIS saja)
    search = request.GET.get('search', '').strip()
    
    # Base queryset with related data
    pembayaran_list = Pembayaran.objects.select_related('siswa').all()
    
    # Apply search filter - HANYA mencari nama siswa dan NIS
    if search:
        pembayaran_list = pembayaran_list.filter(
            models.Q(siswa__nama__icontains=search) | 
            models.Q(siswa__nis__icontains=search)
        )
    
    # Order by latest first
    pembayaran_list = pembayaran_list.order_by('-tanggal', '-id_pembayaran')
    
    # Debug: Log transfer payments
    print("=== HISTORI PEMBAYARAN DEBUG ===")
    for p in pembayaran_list[:5]:  # Check first 5 payments
        print(f"Payment ID: {p.id_pembayaran}, Metode: {p.metode}, Bukti Transfer: {bool(p.bukti_transfer)}")
        if p.bukti_transfer:
            print(f"  Bukti URL: {p.bukti_transfer.url}")
    print("=== END DEBUG ===")
    
    # Summary statistics based on filtered data
    total_transaksi = pembayaran_list.count()
    total_pembayaran = pembayaran_list.aggregate(
        total=models.Sum('nominal')
    )['total'] or 0
    
    # Get unique students who have paid (from filtered data)
    siswa_lunas = pembayaran_list.values('siswa').distinct().count()
    total_siswa = Siswa.objects.count()
    siswa_belum_lunas = total_siswa - siswa_lunas
    
    # Add pagination (optional) - with option to show all
    show_all = request.GET.get('show_all', False)
    
    if show_all:
        # Show all records without pagination
        page_obj = pembayaran_list
        is_paginated = False
        num_pages = 1
    else:
        # Use pagination
        from django.core.paginator import Paginator
        paginator = Paginator(pembayaran_list, 20)  # 20 items per page
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        is_paginated = paginator.num_pages > 1
        num_pages = paginator.num_pages
    
    context = {
        'pembayaran_list': page_obj,
        'total_transaksi': total_transaksi,
        'total_pembayaran': total_pembayaran,
        'siswa_lunas': siswa_lunas,
        'siswa_belum_lunas': siswa_belum_lunas,
        'is_paginated': is_paginated,
        'page_obj': page_obj,
        'num_pages': num_pages,
        'show_all': show_all,
        # Search state for form persistence
        'current_search': search,
    }
    
    return render(request, 'pembayaran/histori.html', context)

# ✅ EDIT PEMBAYARAN
from django.views.decorators.csrf import csrf_exempt

@login_required
def edit_pembayaran(request, id_pembayaran):
    """View untuk edit pembayaran"""
    # Add CSRF debugging
    print(f"=== EDIT PEMBAYARAN DEBUG ===")
    print(f"Method: {request.method}")
    print(f"CSRF Cookie: {request.META.get('CSRF_COOKIE')}")
    print(f"CSRF Token in POST: {request.POST.get('csrfmiddlewaretoken')}")
    print(f"CSRF Token in Headers: {request.META.get('HTTP_X_CSRFTOKEN')}")
    print(f"Session Key: {request.session.session_key}")
    print(f"POST Data: {dict(request.POST)}")
    print(f"Headers: {dict(request.META)}")
    
    if request.user.role != 'bendahara':
        messages.error(request, "Anda tidak memiliki akses untuk mengedit pembayaran.")
        return redirect('login')
    
    pembayaran = get_object_or_404(Pembayaran, id_pembayaran=id_pembayaran)
    
    if request.method == 'POST':
        try:
            # Get form data
            nominal = request.POST.get('nominal')
            tanggal = request.POST.get('tanggal')
            keterangan = request.POST.get('keterangan', '')
            status = request.POST.get('status')
            metode = request.POST.get('metode')
            bukti_transfer = request.FILES.get('bukti_transfer')
            
            print(f"Form data received:")
            print(f"  nominal: {nominal}")
            print(f"  tanggal: {tanggal}")  
            print(f"  keterangan: {keterangan}")
            print(f"  status: {status}")
            print(f"  metode: {metode}")
            print(f"  bukti_transfer: {bukti_transfer}")
            
            # Validate data
            if not nominal or not tanggal or not status or not metode:
                print("Validation failed: nominal, tanggal, status, or metode missing")
                messages.error(request, "Nominal, tanggal, status, dan metode harus diisi!")
                return redirect('histori_pembayaran')
            
            # Validate file upload untuk metode transfer
            # Note: Tidak wajib karena mungkin sudah ada bukti sebelumnya
            if metode == 'transfer' and bukti_transfer:
                # Validasi ukuran file (max 5MB seperti form tambah)
                if bukti_transfer.size > 5 * 1024 * 1024:
                    messages.error(request, "Ukuran file bukti transfer maksimal 5MB!")
                    return redirect('histori_pembayaran')
                
                # Validasi tipe file
                allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'application/pdf']
                if bukti_transfer.content_type not in allowed_types:
                    messages.error(request, "Format file harus JPG, PNG, atau PDF!")
                    return redirect('histori_pembayaran')
            
            # Validate nominal
            try:
                nominal = int(nominal)
                if nominal <= 0:
                    messages.error(request, "Nominal harus lebih dari 0!")
                    return redirect('histori_pembayaran')
                if nominal > 10000000:  # 10 million limit
                    messages.error(request, "Nominal terlalu besar!")
                    return redirect('histori_pembayaran')
            except ValueError:
                messages.error(request, "Nominal harus berupa angka!")
                return redirect('histori_pembayaran')
            
            # Validate tanggal
            from datetime import datetime, date
            try:
                tanggal_obj = datetime.strptime(tanggal, '%Y-%m-%d').date()
                today = date.today()
                
                if tanggal_obj > today:
                    messages.error(request, "Tanggal tidak boleh di masa depan!")
                    return redirect('histori_pembayaran')
                    
            except ValueError:
                messages.error(request, "Format tanggal tidak valid!")
                return redirect('histori_pembayaran')
            
            # Validate status
            if status not in ['lunas', 'belum lunas']:
                messages.error(request, "Status tidak valid!")
                return redirect('histori_pembayaran')
            
            # Validate metode
            if metode not in ['tunai', 'transfer']:
                messages.error(request, "Metode pembayaran tidak valid!")
                return redirect('histori_pembayaran')
            
            # Update pembayaran
            old_nominal = pembayaran.nominal
            old_tanggal = pembayaran.tanggal
            old_status = pembayaran.status
            old_metode = pembayaran.metode
            old_bukti = pembayaran.bukti_transfer
            
            pembayaran.nominal = nominal
            pembayaran.tanggal = tanggal
            pembayaran.keterangan = keterangan
            pembayaran.status = status
            pembayaran.metode = metode
            
            # Handle bukti transfer sama seperti form tambah pembayaran
            if metode == 'transfer' and bukti_transfer:
                # Hapus file lama jika ada file baru diupload
                if pembayaran.bukti_transfer:
                    try:
                        pembayaran.bukti_transfer.delete(save=False)
                    except:
                        pass  # File mungkin sudah tidak ada
                pembayaran.bukti_transfer = bukti_transfer
                print(f"  Bukti transfer updated: {bukti_transfer.name}")
            elif metode == 'tunai':
                # Jika diubah ke tunai, hapus bukti transfer
                if pembayaran.bukti_transfer:
                    try:
                        pembayaran.bukti_transfer.delete(save=False)
                    except:
                        pass
                    pembayaran.bukti_transfer = None
                    print("  Bukti transfer removed (changed to tunai)")
            # Jika metode transfer tapi tidak ada file baru, biarkan file lama
            
            pembayaran.save()
            
            # Log the change (optional)
            print(f"Pembayaran {id_pembayaran} updated by {request.user.username}")
            print(f"  Nominal: {old_nominal} -> {nominal}")
            print(f"  Tanggal: {old_tanggal} -> {tanggal}")
            print(f"  Status: {old_status} -> {status}")
            print(f"  Metode: {old_metode} -> {metode}")
            print(f"  Bukti: {old_bukti} -> {pembayaran.bukti_transfer}")
            
            messages.success(request, f"Pembayaran {pembayaran.siswa.nama} untuk periode {pembayaran.bulan_spp} berhasil diupdate!")
            
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan: {str(e)}")
            print(f"Error editing pembayaran {id_pembayaran}: {str(e)}")
    
    # Preserve search parameter only
    search_param = request.GET.get('search')
    redirect_url = 'histori_pembayaran'
    if search_param:
        redirect_url += f'?search={search_param}'
    
    return redirect(redirect_url)

# ✅ DELETE PEMBAYARAN
@login_required  
def delete_pembayaran(request, id_pembayaran):
    """View untuk hapus pembayaran"""
    if request.user.role != 'bendahara':
        messages.error(request, "Anda tidak memiliki akses untuk menghapus pembayaran.")
        return redirect('login')
    
    if request.method == 'POST':
        try:
            pembayaran = get_object_or_404(Pembayaran, id_pembayaran=id_pembayaran)
            nama_siswa = pembayaran.siswa.nama
            periode = pembayaran.bulan_spp
            nominal = pembayaran.nominal
            
            # Log the deletion (optional)
            print(f"Pembayaran {id_pembayaran} deleted by {request.user.username}")
            print(f"  Siswa: {nama_siswa}")
            print(f"  Periode: {periode}")
            print(f"  Nominal: {nominal}")
            
            # Delete associated file if exists
            if pembayaran.bukti_transfer:
                try:
                    pembayaran.bukti_transfer.delete(save=False)
                except Exception as e:
                    print(f"Error deleting file: {str(e)}")
            
            # Delete pembayaran
            pembayaran.delete()
            
            messages.success(request, f"Pembayaran {nama_siswa} untuk periode {periode} berhasil dihapus!")
            
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan: {str(e)}")
            print(f"Error deleting pembayaran {id_pembayaran}: {str(e)}")
    else:
        messages.error(request, "Metode request tidak valid!")
    
    # Preserve search parameter only
    search_param = request.GET.get('search')
    redirect_url = 'histori_pembayaran'
    if search_param:
        redirect_url += f'?search={search_param}'
    
    return redirect(redirect_url)

# ✅ AJAX SEARCH SISWA (Optional)
@login_required
def search_siswa_ajax(request):
    """AJAX endpoint untuk pencarian siswa berdasarkan nama atau NIS"""
    if request.user.role != 'bendahara':
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)
    
    if request.method == 'GET':
        search_term = request.GET.get('q', '').strip()
        
        if len(search_term) >= 2:  # Minimal 2 karakter untuk pencarian
            # Pencarian berdasarkan nama atau NIS (case insensitive)
            siswa_list = Siswa.objects.filter(
                models.Q(nama__icontains=search_term) |
                models.Q(nis__icontains=search_term)
            ).order_by('kelas', 'nama')[:15]  # Limit 15 hasil
            
            results = []
            for siswa in siswa_list:
                results.append({
                    'id_siswa': siswa.id_siswa,
                    'nama': siswa.nama,
                    'nis': siswa.nis,
                    'kelas': siswa.kelas,
                    'jurusan': siswa.get_jurusan_display(),
                })
            
            return JsonResponse({
                'status': 'success',
                'siswa_list': results,
                'total_found': len(results)
            })
        else:
            return JsonResponse({
                'status': 'success',
                'siswa_list': [],
                'message': 'Ketik minimal 2 karakter untuk mencari'
            })
    
    return JsonResponse({
        'status': 'success', 
        'siswa_list': [],
        'message': 'Method tidak diizinkan'
    })

# ✅ CRUD SISWA (Hanya Wakil Kesiswaan)
@login_required
def daftar_siswa(request):
    if request.user.role != 'wakil_kesiswaan':
        return redirect('login')
    siswa_list = Siswa.objects.all()
    return render(request, 'siswa/index.html', {'siswa_list': siswa_list})

@login_required
def kelola_siswa(request):
    if request.user.role != 'wakil_kesiswaan':
        return redirect('login')
    
    # Handle form submission for new student or edit student
    if request.method == 'POST':
        action = request.POST.get('action', 'add')
        nis = request.POST.get('nis')
        nama = request.POST.get('nama')
        kelas = request.POST.get('kelas')
        jurusan = request.POST.get('jurusan')
        jenis_kelamin = request.POST.get('jenis_kelamin')
        
        if nis and nama and kelas and jurusan and jenis_kelamin:
            try:
                if action == 'add':
                    # Check if NIS already exists
                    if Siswa.objects.filter(nis=nis).exists():
                        messages.error(request, f"NIS {nis} sudah terdaftar!")
                    else:
                        siswa = Siswa.objects.create(
                            nis=nis,
                            nama=nama,
                            kelas=kelas,
                            jurusan=jurusan,
                            jenis_kelamin=jenis_kelamin
                        )
                        messages.success(request, f"Siswa {nama} berhasil ditambahkan!")
                        
                elif action == 'edit':
                    siswa_id = request.POST.get('siswa_id')
                    if siswa_id:
                        siswa = get_object_or_404(Siswa, id_siswa=siswa_id)
                        # Check if NIS already exists for other students
                        if Siswa.objects.filter(nis=nis).exclude(id_siswa=siswa_id).exists():
                            messages.error(request, f"NIS {nis} sudah terdaftar!")
                        else:
                            siswa.nis = nis
                            siswa.nama = nama
                            siswa.kelas = kelas
                            siswa.jurusan = jurusan
                            siswa.jenis_kelamin = jenis_kelamin
                            siswa.save()
                            messages.success(request, f"Data siswa {nama} berhasil diupdate!")
                            
            except Exception as e:
                messages.error(request, f"Terjadi kesalahan: {str(e)}")
        else:
            messages.error(request, "Semua field harus diisi!")
        
        return redirect('kelola_siswa')
    
    # Get all students for display
    siswa_list = Siswa.objects.all().order_by('kelas', 'nama')
    
    return render(request, 'siswa/kelola.html', {'siswa_list': siswa_list})

@login_required
def hapus_siswa(request, siswa_id):
    if request.user.role != 'wakil_kesiswaan':
        return redirect('login')
    
    if request.method == 'POST':
        try:
            siswa = get_object_or_404(Siswa, id_siswa=siswa_id)
            nama_siswa = siswa.nama
            siswa.delete()
            messages.success(request, f"Siswa {nama_siswa} berhasil dihapus!")
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan: {str(e)}")
    
    return redirect('kelola_siswa')

@login_required
def get_siswa_data(request, siswa_id):
    if request.user.role != 'wakil_kesiswaan':
        return redirect('login')
    
    try:
        siswa = get_object_or_404(Siswa, id_siswa=siswa_id)
        data = {
            'id_siswa': siswa.id_siswa,
            'nis': siswa.nis,
            'nama': siswa.nama,
            'kelas': siswa.kelas,
            'jurusan': siswa.jurusan,
            'jenis_kelamin': siswa.jenis_kelamin
        }
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=404)

# ✅ LAPORAN PEMBAYARAN SPP (Hanya Bendahara)
def laporan_pembayaran_logic(request):
    """Logika asli laporan_pembayaran yang tidak diubah"""
    # Get filter parameters
    rentang_waktu = request.GET.get('rentang_waktu', '')
    bulan_pilihan = request.GET.get('bulan', '')
    tahun_pilihan = request.GET.get('tahun', '')
    bulan_mulai = request.GET.get('bulan_mulai', '')
    bulan_akhir = request.GET.get('bulan_akhir', '')
    tahun_mulai = request.GET.get('tahun_mulai', '')
    tahun_akhir = request.GET.get('tahun_akhir', '')
    export_excel = request.GET.get('export', '')
    
    # Default: no filter applied, show empty results
    pembayaran_list = []
    tampilan_ringkas = False
    laporan_ringkas = None
    periode_filter = ''
    hasil_filter = {}  # Initialize hasil_filter
    statistik = {
        'total_nominal': 0,
        'total_transaksi': 0,
        'lunas': 0,
        'belum_lunas': 0,
    }
    
    # Only show data if filter is applied
    if rentang_waktu:
        # Get base queryset
        pembayaran_queryset = Pembayaran.objects.all()
        
        # Apply time range filter using utility function
        hasil_filter = filter_laporan_spp(
            pembayaran_queryset=pembayaran_queryset,
            rentang_waktu=rentang_waktu,
            bulan_pilihan=bulan_pilihan,
            tahun_pilihan=tahun_pilihan,
            bulan_mulai=bulan_mulai,
            bulan_akhir=bulan_akhir,
            tahun_mulai=tahun_mulai,
            tahun_akhir=tahun_akhir
        )
        
        pembayaran_list = hasil_filter['data_pembayaran']
        tampilan_ringkas = hasil_filter['tampilan_ringkas']
        periode_filter = hasil_filter['periode_filter']
        statistik = hasil_filter['statistik']
        
        # Generate summary data for ringkas view
        if tampilan_ringkas:
            laporan_ringkas = generate_laporan_ringkas_by_month(
                hasil_filter['data_pembayaran'],
                hasil_filter['tanggal_mulai'],
                hasil_filter['tanggal_akhir']
            )
        
        # Handle Excel export - hanya export jika ada filter yang aktif
        if export_excel == 'excel' and rentang_waktu:
            from .utils_laporan import create_enhanced_excel_report
            return create_enhanced_excel_report(
                pembayaran_list,
                periode_filter,
                tampilan_ringkas,
                laporan_ringkas
            )
    
    context = {
        'pembayaran_list': pembayaran_list,
        'tampilan_ringkas': tampilan_ringkas,
        'laporan_ringkas': laporan_ringkas,
        'periode_filter': periode_filter,
        'statistik': statistik,
        'filter_aktif': {
            'rentang_waktu': rentang_waktu,
            'bulan': bulan_pilihan,
            'tahun': tahun_pilihan,
            'bulan_mulai': bulan_mulai,
            'bulan_akhir': bulan_akhir,
            'tahun_mulai': tahun_mulai,
            'tahun_akhir': tahun_akhir,
            'error': hasil_filter.get('error', False) if rentang_waktu else False,
        },
        'has_filter': bool(rentang_waktu),  # Flag untuk cek apakah filter sudah dipilih
        'tipe_laporan': 'spp'  # Flag untuk template
    }
    
    return context

def laporan_pembayaran_siswa_logic(request):
    """Logika untuk laporan per siswa (fitur baru)"""
    # Get filter parameters
    siswa_id = request.GET.get('siswa_id', '')
    search = request.GET.get('search', '').strip()  # Parameter pencarian seperti histori
    rentang_waktu = request.GET.get('rentang_waktu', '')
    bulan_pilihan = request.GET.get('bulan', '')
    tahun_pilihan = request.GET.get('tahun', '')
    bulan_mulai = request.GET.get('bulan_mulai', '')
    bulan_akhir = request.GET.get('bulan_akhir', '')
    tahun_mulai = request.GET.get('tahun_mulai', '')
    tahun_akhir = request.GET.get('tahun_akhir', '')
    
    # Initialize variables
    siswa_terpilih = None
    pembayaran_list = []
    periode_filter = ''
    statistik = {
        'total_nominal': 0,
        'total_transaksi': 0,
        'lunas': 0,
        'belum_lunas': 0,
    }
    
    # Handle search functionality (seperti histori pembayaran)
    semua_siswa = Siswa.objects.all().order_by('kelas', 'nama')
    if search:
        # Filter siswa berdasarkan pencarian nama atau NIS
        semua_siswa = semua_siswa.filter(
            models.Q(nama__icontains=search) | 
            models.Q(nis__icontains=search)
        )
    
    # Initialize variables
    siswa_terpilih = None
    pembayaran_list = []
    periode_filter = ''
    statistik = {
        'total_nominal': 0,
        'total_transaksi': 0,
        'lunas': 0,
        'belum_lunas': 0,
    }
    
    # Get selected student if siswa_id is provided
    if siswa_id:
        try:
            siswa_terpilih = Siswa.objects.get(id_siswa=siswa_id)
            
            # Get student's payments
            pembayaran_queryset = Pembayaran.objects.filter(siswa=siswa_terpilih)
            
            # Apply time filter if provided
            if rentang_waktu:
                from .utils_laporan import filter_laporan_spp
                hasil_filter = filter_laporan_spp(
                    pembayaran_queryset=pembayaran_queryset,
                    rentang_waktu=rentang_waktu,
                    bulan_pilihan=bulan_pilihan,
                    tahun_pilihan=tahun_pilihan,
                    bulan_mulai=bulan_mulai,
                    bulan_akhir=bulan_akhir,
                    tahun_mulai=tahun_mulai,
                    tahun_akhir=tahun_akhir
                )
                pembayaran_list = hasil_filter['data_pembayaran']
                periode_filter = hasil_filter['periode_filter']
                statistik = hasil_filter['statistik']
            else:
                # Show all payments for the student if no time filter
                pembayaran_list = pembayaran_queryset.order_by('-tanggal')
                periode_filter = 'Seluruh Riwayat'
                
                # Calculate statistics
                from django.db.models import Sum, Count
                stats = pembayaran_list.aggregate(
                    total_nominal=Sum('nominal') or 0,
                    total_transaksi=Count('id_pembayaran')
                )
                # Hitung belum lunas dengan menangani kedua format (spasi dan underscore)
                from django.db.models import Q
                belum_lunas_count = pembayaran_list.filter(
                    Q(status='belum lunas') | Q(status='belum_lunas')
                ).count()
                
                statistik.update({
                    'total_nominal': stats['total_nominal'],
                    'total_transaksi': stats['total_transaksi'],
                    'lunas': pembayaran_list.filter(status='lunas').count(),
                    'belum_lunas': belum_lunas_count,
                })
                
        except Siswa.DoesNotExist:
            siswa_terpilih = None
    
    context = {
        'siswa_terpilih': siswa_terpilih,
        'pembayaran_list': pembayaran_list,
        'periode_filter': periode_filter,
        'statistik': statistik,
        'filter_aktif': {
            'siswa_id': siswa_id,
            'search': search,  # Tambahkan parameter search
            'rentang_waktu': rentang_waktu,
            'bulan': bulan_pilihan,
            'tahun': tahun_pilihan,
            'bulan_mulai': bulan_mulai,
            'bulan_akhir': bulan_akhir,
            'tahun_mulai': tahun_mulai,
            'tahun_akhir': tahun_akhir,
        },
        'has_siswa': bool(siswa_id and siswa_terpilih),
        'tipe_laporan': 'siswa',  # Flag untuk template
        'semua_siswa': semua_siswa  # Siswa yang sudah difilter berdasarkan pencarian
    }
    
    return context  # Return context dict, bukan render

@login_required
def laporan_pembayaran(request):
    """View unified untuk laporan SPP (lama) dan laporan siswa (baru)"""
    if request.user.role != 'bendahara':
        return redirect('login')
    
    # Check tipe laporan yang diminta
    tipe_laporan = request.GET.get('tipe', None)  # tidak ada default, tampilkan menu
    
    if tipe_laporan == 'siswa':
        # Mode laporan per siswa (fitur baru)
        context = laporan_pembayaran_siswa_logic(request)
        return render(request, 'laporan/siswa.html', context)
    elif tipe_laporan == 'spp':
        # Mode laporan SPP (fitur lama)
        result = laporan_pembayaran_logic(request)
        # Cek apakah result adalah HttpResponse (untuk Excel export) atau context dict
        if hasattr(result, 'content'):  # HttpResponse memiliki content attribute
            return result  # Langsung return HttpResponse untuk Excel export
        else:
            context = result  # Ini adalah context dict untuk render template
            return render(request, 'laporan/spp.html', context)
    else:
        # Tampilkan menu utama
        return render(request, 'laporan/index.html')

@login_required
def bukti_pembayaran(request, id_pembayaran):
    """View untuk mencetak bukti pembayaran SPP"""
    pembayaran = get_object_or_404(Pembayaran, id_pembayaran=id_pembayaran)
    
    # Check if PDF format is requested
    if request.GET.get('format') == 'pdf':
        from .utils import generate_bukti_pembayaran_pdf
        return generate_bukti_pembayaran_pdf(request, id_pembayaran)
    
    from django.utils import timezone
    context = {
        'pembayaran': pembayaran,
        'now': timezone.now(),
    }
    
    return render(request, 'pembayaran/bukti_pembayaran.html', context)

@login_required
def bukti_pembayaran_pdf(request, id_pembayaran):
    """View untuk download bukti pembayaran dalam format PDF"""
    from .utils import generate_bukti_pembayaran_pdf
    return generate_bukti_pembayaran_pdf(request, id_pembayaran)

@login_required
def export_laporan_pembayaran_siswa_excel(request):
    """View untuk export laporan pembayaran SPP per siswa ke Excel"""
    if request.user.role != 'bendahara':
        return redirect('login')
    
    # Get parameters (same as laporan_pembayaran_siswa)
    siswa_id = request.GET.get('siswa_id', '')
    rentang_waktu = request.GET.get('rentang_waktu', '')
    bulan_pilihan = request.GET.get('bulan', '')
    tahun_pilihan = request.GET.get('tahun', '')
    bulan_mulai = request.GET.get('bulan_mulai', '')
    bulan_akhir = request.GET.get('bulan_akhir', '')
    tahun_mulai = request.GET.get('tahun_mulai', '')
    tahun_akhir = request.GET.get('tahun_akhir', '')
    
    # Validate siswa_id
    if not siswa_id:
        from django.contrib import messages
        messages.error(request, 'Silakan pilih siswa terlebih dahulu.')
        return redirect('laporan_pembayaran')
    
    try:
        siswa_terpilih = Siswa.objects.get(id_siswa=siswa_id)
    except Siswa.DoesNotExist:
        from django.contrib import messages
        messages.error(request, 'Data siswa tidak ditemukan.')
        return redirect('laporan_pembayaran')
    
    # Get student's payments with same logic as laporan_pembayaran_siswa
    pembayaran_queryset = Pembayaran.objects.filter(siswa=siswa_terpilih)
    
    if rentang_waktu:
        from .utils_laporan import filter_laporan_spp
        hasil_filter = filter_laporan_spp(
            pembayaran_queryset=pembayaran_queryset,
            rentang_waktu=rentang_waktu,
            bulan_pilihan=bulan_pilihan,
            tahun_pilihan=tahun_pilihan,
            bulan_mulai=bulan_mulai,
            bulan_akhir=bulan_akhir,
            tahun_mulai=tahun_mulai,
            tahun_akhir=tahun_akhir
        )
        pembayaran_list = hasil_filter['data_pembayaran']
        periode_filter = hasil_filter['periode_filter']
    else:
        pembayaran_list = pembayaran_queryset.order_by('-tanggal')
        periode_filter = 'Seluruh Riwayat'
    
    # Generate Excel report for student
    from .utils_laporan import create_excel_report_siswa
    return create_excel_report_siswa(siswa_terpilih, pembayaran_list, periode_filter)


@login_required
def export_laporan_pembayaran_siswa_pdf(request):
    """View untuk export laporan pembayaran SPP per siswa ke PDF"""
    if request.user.role != 'bendahara':
        return redirect('login')
    
    # Get parameters (same as laporan_pembayaran_siswa)
    siswa_id = request.GET.get('siswa_id', '')
    rentang_waktu = request.GET.get('rentang_waktu', '')
    bulan_pilihan = request.GET.get('bulan', '')
    tahun_pilihan = request.GET.get('tahun', '')
    bulan_mulai = request.GET.get('bulan_mulai', '')
    bulan_akhir = request.GET.get('bulan_akhir', '')
    tahun_mulai = request.GET.get('tahun_mulai', '')
    tahun_akhir = request.GET.get('tahun_akhir', '')
    
    # Validate siswa_id
    if not siswa_id:
        from django.contrib import messages
        messages.error(request, 'Silakan pilih siswa terlebih dahulu.')
        return redirect('laporan_pembayaran')
    
    try:
        siswa_terpilih = Siswa.objects.get(id_siswa=siswa_id)
    except Siswa.DoesNotExist:
        from django.contrib import messages
        messages.error(request, 'Data siswa tidak ditemukan.')
        return redirect('laporan_pembayaran')
    
    # Get student's payments with same logic as laporan_pembayaran_siswa
    pembayaran_queryset = Pembayaran.objects.filter(siswa=siswa_terpilih)
    
    if rentang_waktu:
        from .utils_laporan import filter_laporan_spp
        hasil_filter = filter_laporan_spp(
            pembayaran_queryset=pembayaran_queryset,
            rentang_waktu=rentang_waktu,
            bulan_pilihan=bulan_pilihan,
            tahun_pilihan=tahun_pilihan,
            bulan_mulai=bulan_mulai,
            bulan_akhir=bulan_akhir,
            tahun_mulai=tahun_mulai,
            tahun_akhir=tahun_akhir
        )
        pembayaran_list = hasil_filter['data_pembayaran']
        periode_filter = hasil_filter['periode_filter']
    else:
        pembayaran_list = pembayaran_queryset.order_by('-tanggal')
        periode_filter = 'Seluruh Riwayat'
    
    # Calculate statistics
    total_pembayaran = pembayaran_list.count()
    total_lunas = pembayaran_list.filter(status='lunas').count()
    total_belum_lunas = pembayaran_list.filter(status='belum_lunas').count()
    total_nominal = sum(p.nominal for p in pembayaran_list)
    
    # Generate PDF
    from django.template.loader import render_to_string
    from weasyprint import HTML, CSS
    from django.http import HttpResponse
    from .utils import image_to_base64
    
    context = {
        'siswa': siswa_terpilih,
        'pembayaran_list': pembayaran_list,
        'periode_filter': periode_filter,
        'total_pembayaran': total_pembayaran,
        'total_lunas': total_lunas,
        'total_belum_lunas': total_belum_lunas,
        'total_nominal': total_nominal,
        'logo_base64': image_to_base64('img/logo/logo.png'),
        'cap_base64': image_to_base64('img/cap/cap.png'),
    }
    
    html_string = render_to_string('laporan/laporan_siswa_pdf.html', context)
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf = html.write_pdf()
    
    response = HttpResponse(pdf, content_type='application/pdf')
    filename = f'Laporan_Pembayaran_SPP_{siswa_terpilih.nama}_{periode_filter.replace(" ", "_")}.pdf'
    # Gunakan 'inline' agar PDF ditampilkan di browser terlebih dahulu
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    
    return response
    
    return response
    return create_excel_report_siswa(siswa_terpilih, pembayaran_list, periode_filter)