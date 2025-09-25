from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Q, Sum, Count
from dateutil.relativedelta import relativedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from django.http import HttpResponse
import io

def filter_laporan_spp(pembayaran_queryset, rentang_waktu='', bulan_pilihan=None, tahun_pilihan=None, bulan_mulai=None, bulan_akhir=None, tahun_mulai=None, tahun_akhir=None):
    """
    Filter data pembayaran SPP berdasarkan rentang waktu yang dipilih.
    Filter berdasarkan bulan_spp (bulan SPP yang dibayar), bukan tanggal pembayaran.
    
    Args:
        pembayaran_queryset: QuerySet dari model Pembayaran
        rentang_waktu: string ('perbulan', '6bulan', '12bulan')
        bulan_pilihan: string nama bulan untuk filter perbulan (opsional)
        bulan_mulai: string nama bulan mulai untuk rentang (opsional)
        bulan_akhir: string nama bulan akhir untuk rentang (opsional)
        tahun_mulai: int tahun mulai untuk rentang (opsional)
        tahun_akhir: int tahun akhir untuk rentang (opsional)
    
    Returns:
        dict: {
            'data_pembayaran': QuerySet yang sudah difilter,
            'tampilan_ringkas': boolean,
            'periode_filter': string deskripsi periode,
            'tanggal_mulai': datetime,
            'tanggal_akhir': datetime,
            'statistik': dict dengan ringkasan data
        }
    """
    
    sekarang = timezone.now()
    tanggal_akhir = sekarang.date()
    tampilan_ringkas = False
    
    # Default: return empty results if no filter is applied
    if not rentang_waktu:
        return {
            'data_pembayaran': pembayaran_queryset.none(),
            'tampilan_ringkas': False,
            'periode_filter': 'Belum ada filter yang dipilih',
            'tanggal_mulai': sekarang.date(),
            'tanggal_akhir': tanggal_akhir,
            'statistik': {
                'total_nominal': 0,
                'total_transaksi': 0,
                'lunas': 0,
                'belum_lunas': 0,
            }
        }
    
    if rentang_waktu == 'perbulan':
        if bulan_pilihan and tahun_pilihan:
            # Filter berdasarkan bulan dan tahun SPP tertentu (format: bulan-tahun)
            filter_string = f"{bulan_pilihan.lower()}-{tahun_pilihan}"
            data_pembayaran = pembayaran_queryset.filter(bulan_spp=filter_string)
            periode_filter = f"Bulan SPP {bulan_pilihan.title()} {tahun_pilihan}"
            tanggal_mulai = sekarang.date()
        elif bulan_pilihan and not tahun_pilihan:
            # Jika ada bulan tapi tidak ada tahun, return error
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Pilih tahun terlebih dahulu',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'error': 'Pilih tahun untuk melengkapi filter',
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        else:
            # Jika perbulan tapi belum pilih bulan, return empty
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Pilih bulan dan tahun terlebih dahulu',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        
        tampilan_ringkas = False
        
    elif rentang_waktu in ['6bulan', '12bulan']:
        # Rentang bulan dengan pilihan user dan tahun
        if not bulan_mulai or not bulan_akhir:
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Pilih rentang bulan terlebih dahulu',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        
        # Default tahun jika tidak dipilih
        if not tahun_mulai:
            tahun_mulai = sekarang.year
        if not tahun_akhir:
            tahun_akhir = sekarang.year
            
        # Convert string ke int jika diperlukan
        try:
            tahun_mulai = int(tahun_mulai)
            tahun_akhir = int(tahun_akhir)
        except (ValueError, TypeError):
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Tahun tidak valid',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        
        # Mapping bulan ke nomor dan display
        bulan_dict = {
            'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
            'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
            'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
        }
        
        bulan_display = {
            'januari': 'Januari', 'februari': 'Februari', 'maret': 'Maret',
            'april': 'April', 'mei': 'Mei', 'juni': 'Juni',
            'juli': 'Juli', 'agustus': 'Agustus', 'september': 'September',
            'oktober': 'Oktober', 'november': 'November', 'desember': 'Desember'
        }
        
        # Validasi rentang bulan
        bulan_mulai_num = bulan_dict.get(bulan_mulai.lower())
        bulan_akhir_num = bulan_dict.get(bulan_akhir.lower())
        
        if not bulan_mulai_num or not bulan_akhir_num:
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Bulan tidak valid',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        
        # Hitung jumlah bulan dalam rentang dengan mempertimbangkan tahun
        from datetime import date
        
        # Buat tanggal mulai dan akhir untuk perhitungan
        try:
            tanggal_mulai_calc = date(tahun_mulai, bulan_mulai_num, 1)
            # Untuk tanggal akhir, gunakan hari terakhir bulan
            if bulan_akhir_num == 12:
                tanggal_akhir_calc = date(tahun_akhir, 12, 31)
            else:
                next_month = date(tahun_akhir, bulan_akhir_num + 1, 1)
                tanggal_akhir_calc = date(next_month.year, next_month.month - 1, 31) if next_month.month > 1 else date(next_month.year - 1, 12, 31)
                # Simplified: gunakan tanggal 1 bulan berikutnya
                tanggal_akhir_calc = date(tahun_akhir, bulan_akhir_num, 28)  # Approximation
                
            # Hitung selisih bulan
            jumlah_bulan = (tahun_akhir - tahun_mulai) * 12 + (bulan_akhir_num - bulan_mulai_num) + 1
            
        except ValueError:
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': 'Tanggal tidak valid',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                }
            }
        
        # Validasi maksimal rentang
        max_bulan = 6 if rentang_waktu == '6bulan' else 12
        if jumlah_bulan > max_bulan:
            return {
                'data_pembayaran': pembayaran_queryset.none(),
                'tampilan_ringkas': False,
                'periode_filter': f'❌ Rentang terlalu panjang: {jumlah_bulan} bulan. Maksimal {max_bulan} bulan untuk laporan ini.',
                'tanggal_mulai': sekarang.date(),
                'tanggal_akhir': tanggal_akhir,
                'statistik': {
                    'total_nominal': 0,
                    'total_transaksi': 0,
                    'lunas': 0,
                    'belum_lunas': 0,
                },
                'error': True,
                'error_message': f'Anda memilih rentang {jumlah_bulan} bulan ({bulan_display[bulan_mulai.lower()]} {tahun_mulai} - {bulan_display[bulan_akhir.lower()]} {tahun_akhir}). Maksimal {max_bulan} bulan untuk laporan {rentang_waktu}.'
            }
        
        # Generate list bulan dalam rentang dengan tahun
        bulan_list = []
        bulan_names = ['januari', 'februari', 'maret', 'april', 'mei', 'juni',
                      'juli', 'agustus', 'september', 'oktober', 'november', 'desember']
        
        # Generate semua bulan dalam rentang
        current_tahun = tahun_mulai
        current_bulan = bulan_mulai_num
        
        for i in range(jumlah_bulan):
            bulan_name = bulan_names[current_bulan - 1]
            bulan_list.append(f"{bulan_name}-{current_tahun}")
            
            # Next month
            current_bulan += 1
            if current_bulan > 12:
                current_bulan = 1
                current_tahun += 1
        
        # Filter menggunakan __in dengan list bulan-tahun
        data_pembayaran = pembayaran_queryset.filter(bulan_spp__in=bulan_list)
        tanggal_mulai = sekarang.date()
        
        # Format periode yang lebih informatif
        if tahun_mulai == tahun_akhir:
            periode_filter = f"{bulan_display[bulan_mulai.lower()]} - {bulan_display[bulan_akhir.lower()]} {tahun_mulai}"
        else:
            periode_filter = f"{bulan_display[bulan_mulai.lower()]} {tahun_mulai} - {bulan_display[bulan_akhir.lower()]} {tahun_akhir}"
        
        tampilan_ringkas = True
        
    else:
        # Invalid rentang_waktu, return empty
        return {
            'data_pembayaran': pembayaran_queryset.none(),
            'tampilan_ringkas': False,
            'periode_filter': 'Filter tidak valid',
            'tanggal_mulai': sekarang.date(),
            'tanggal_akhir': tanggal_akhir,
            'statistik': {
                'total_nominal': 0,
                'total_transaksi': 0,
                'lunas': 0,
                'belum_lunas': 0,
            }
        }
    
    # Hitung statistik
    total_pembayaran = data_pembayaran.aggregate(
        total_nominal=Sum('nominal'),
        total_transaksi=Count('id_pembayaran')
    )
    
    # Hitung statistik dengan menangani kedua format status
    from django.db.models import Q
    
    lunas_count = data_pembayaran.filter(status='lunas').count()
    belum_lunas_count = data_pembayaran.filter(
        Q(status='belum lunas') | Q(status='belum_lunas')
    ).count()
    
    statistik = {
        'total_nominal': total_pembayaran['total_nominal'] or 0,
        'total_transaksi': total_pembayaran['total_transaksi'] or 0,
        'lunas': lunas_count,
        'belum_lunas': belum_lunas_count,
    }
    
    return {
        'data_pembayaran': data_pembayaran.select_related('siswa').order_by('-tanggal'),
        'tampilan_ringkas': tampilan_ringkas,
        'periode_filter': periode_filter,
        'tanggal_mulai': tanggal_mulai,
        'tanggal_akhir': tanggal_akhir,
        'statistik': statistik
    }


def generate_laporan_ringkas_by_month(data_pembayaran, tanggal_mulai, tanggal_akhir):
    """
    Generate laporan ringkas bulanan untuk tampilan 6 bulan atau 12 bulan.
    Mengelompokkan data pembayaran per bulan SPP dan menghitung total debit/kredit.
    
    Args:
        data_pembayaran: QuerySet pembayaran yang sudah difilter
        tanggal_mulai: tanggal mulai filter (untuk compatibility)
        tanggal_akhir: tanggal akhir filter (untuk compatibility)
    
    Returns:
        list: Data pembayaran yang dikelompokkan per bulan SPP
    """
    from django.db.models import Sum
    from collections import defaultdict
    
    # Group pembayaran by bulan_spp
    laporan_bulanan = defaultdict(lambda: {'debit': 0, 'kredit': 0, 'total': 0})
    
    # Mapping bulan ke display name
    bulan_display = {
        'januari': 'Januari', 'februari': 'Februari', 'maret': 'Maret',
        'april': 'April', 'mei': 'Mei', 'juni': 'Juni',
        'juli': 'Juli', 'agustus': 'Agustus', 'september': 'September',
        'oktober': 'Oktober', 'november': 'November', 'desember': 'Desember'
    }
    
    # Order bulan untuk sorting yang benar (mulai dari Januari)
    bulan_order = {
        'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
        'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
        'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
    }
    
    for pembayaran in data_pembayaran:
        # Extract bulan dari format bulan-tahun
        bulan_spp_full = pembayaran.bulan_spp
        
        if '-' in bulan_spp_full:
            bulan_key, tahun = bulan_spp_full.split('-', 1)
            bulan_display_name = f"{bulan_display.get(bulan_key, bulan_key.title())} {tahun}"
        else:
            bulan_key = bulan_spp_full
            bulan_display_name = bulan_display.get(bulan_key, bulan_key.title())
        
        if pembayaran.status == 'lunas':
            laporan_bulanan[bulan_spp_full]['debit'] += pembayaran.nominal
        else:
            laporan_bulanan[bulan_spp_full]['kredit'] += pembayaran.nominal
        
        laporan_bulanan[bulan_spp_full]['bulan'] = bulan_display_name
        laporan_bulanan[bulan_spp_full]['bulan_key'] = bulan_key
        laporan_bulanan[bulan_spp_full]['total'] = (
            laporan_bulanan[bulan_spp_full]['debit'] - laporan_bulanan[bulan_spp_full]['kredit']
        )
    
    # Convert to list and sort by month order
    result = []
    for bulan_spp_full, data in laporan_bulanan.items():
        bulan_key = data['bulan_key']
        
        result.append({
            'bulan_key': bulan_spp_full,
            'bulan': data['bulan'],
            'debit': data['debit'],
            'kredit': data['kredit'],
            'total': data['total'],
            'order': bulan_order.get(bulan_key, 13)  # Default order for unknown months
        })
    
    # Sort by month order (Januari = 1, Februari = 2, dst.)
    result.sort(key=lambda x: x['order'])
    
    return result


def create_enhanced_excel_report(data_pembayaran, periode_filter, tampilan_ringkas=False, laporan_ringkas=None):
    """
    Create Excel report with enhanced design, charts and professional formatting
    """
    wb = Workbook()
    
    # Create main data sheet
    ws_data = wb.active
    ws_data.title = "Data Laporan"
    
    # Create charts sheet if we have sufficient data
    if len(data_pembayaran) > 0 or (laporan_ringkas and len(laporan_ringkas) > 0):
        ws_charts = wb.create_sheet("Grafik Analisis")
    
    # Professional styling
    school_green = '2E8B57'  # Sea Green
    accent_blue = '4682B4'   # Steel Blue
    
    title_font = Font(name='Calibri', size=18, bold=True, color='FFFFFF')
    header_font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    data_font = Font(name='Calibri', size=11)
    
    title_fill = PatternFill(start_color=school_green, end_color=school_green, fill_type='solid')
    header_fill = PatternFill(start_color=accent_blue, end_color=accent_blue, fill_type='solid')
    
    # Setup main data sheet
    _setup_data_sheet_enhanced(ws_data, data_pembayaran, periode_filter, tampilan_ringkas, 
                              laporan_ringkas, title_font, header_font, data_font, 
                              title_fill, header_fill)
    
    # Setup charts sheet if exists
    if len(data_pembayaran) > 0 or (laporan_ringkas and len(laporan_ringkas) > 0):
        _setup_charts_sheet_enhanced(ws_charts, data_pembayaran, laporan_ringkas, 
                                    periode_filter, title_font, header_font, data_font, 
                                    title_fill, header_fill)
    
    # Save to buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    # Create response
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    
    today = timezone.now().strftime('%Y%m%d_%H%M')
    clean_periode = periode_filter.replace(' ', '_').replace('/', '-').replace(':', '')
    filename = f"Laporan_SPP_Enhanced_{clean_periode}_{today}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


def _setup_data_sheet_enhanced(ws, data_pembayaran, periode_filter, tampilan_ringkas, 
                              laporan_ringkas, title_font, header_font, data_font, 
                              title_fill, header_fill):
    """Setup enhanced data sheet with professional formatting"""
    
    # School header with logo placeholder
    ws.merge_cells('A1:H4')
    header_text = ('SMK MA\'ARIF NU 1 KEMRANJEN\n'
                  'SISTEM PEMBAYARAN SPP\n'
                  f'LAPORAN PERIODE: {periode_filter}\n'
                  f'Dibuat: {timezone.now().strftime("%d/%m/%Y %H:%M WIB")}')
    
    ws['A1'] = header_text
    ws['A1'].font = title_font
    ws['A1'].fill = title_fill
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 80
    
    # Add spacing
    ws.row_dimensions[5].height = 15
    
    if tampilan_ringkas and laporan_ringkas:
        # Enhanced ringkas format
        headers = ['Periode', 'Pemasukan (Rp)', 'Pengeluaran (Rp)', 'Saldo (Rp)', 'Persentase']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=6, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        ws.row_dimensions[6].height = 25
        
        # Calculate total for percentage
        total_all = sum(item['total'] for item in laporan_ringkas)
        
        # Data rows with enhanced formatting
        for row, item in enumerate(laporan_ringkas, 7):
            ws.cell(row=row, column=1, value=f"{item['bulan']}")
            ws.cell(row=row, column=2, value=item['debit'])
            ws.cell(row=row, column=3, value=item['kredit'])
            ws.cell(row=row, column=4, value=item['total'])
            
            # Calculate percentage
            percentage = (item['total'] / total_all * 100) if total_all > 0 else 0
            ws.cell(row=row, column=5, value=f"{percentage:.1f}%")
            
            # Styling
            for col in range(1, 6):
                cell = ws.cell(row=row, column=col)
                cell.font = data_font
                
                if col == 1:  # Period column
                    cell.alignment = Alignment(horizontal='left', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True)
                elif col in [2, 3, 4]:  # Money columns
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
                    if col == 4:  # Total column
                        cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
                else:  # Percentage column
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True, color='4682B4')
        
        # Column widths
        column_widths = [25, 22, 22, 22, 15]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width
            
    else:
        # Enhanced detail format
        headers = ['No', 'Invoice', 'Nama Siswa', 'Kelas', 
                  'Jurusan', 'Bulan SPP', 'Nominal', 'Status', 'Keterangan']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=6, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        ws.row_dimensions[6].height = 25
        ws.freeze_panes = 'A7'
        
        # Data rows with enhanced formatting
        for row, pembayaran in enumerate(data_pembayaran, 7):
            ws.cell(row=row, column=1, value=row-6)
            ws.cell(row=row, column=2, value=pembayaran.invoice_id or f"PB-{pembayaran.id_pembayaran}")
            ws.cell(row=row, column=3, value=pembayaran.siswa.nama)
            ws.cell(row=row, column=4, value=pembayaran.siswa.kelas)
            ws.cell(row=row, column=5, value=pembayaran.siswa.jurusan)
            ws.cell(row=row, column=6, value=pembayaran.get_bulan_spp_display())
            ws.cell(row=row, column=7, value=pembayaran.nominal)
            
            # Enhanced status - Fixed for both status formats
            if pembayaran.status == 'lunas':
                status_text = "LUNAS"
                keterangan = "Pembayaran berhasil"
            elif pembayaran.status in ['belum lunas', 'belum_lunas']:
                status_text = "BELUM LUNAS"
                keterangan = "Menunggu pembayaran"
            else:
                status_text = "PENDING"
                keterangan = "Menunggu konfirmasi"
                
            ws.cell(row=row, column=8, value=status_text)
            ws.cell(row=row, column=9, value=keterangan)
            
            # Enhanced cell styling
            for col in range(1, 10):
                cell = ws.cell(row=row, column=col)
                cell.font = data_font
                
                # Alternating row colors
                if row % 2 == 0:
                    cell.fill = PatternFill(start_color='F8F9FA', end_color='F8F9FA', fill_type='solid')
                
                # Column specific styling
                if col == 1:  # Number
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
                elif col == 2:  # Invoice
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True, color='4682B4')
                elif col == 3:  # Name
                    cell.alignment = Alignment(horizontal='left', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True)
                elif col in [4, 5]:  # Class, Major
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                elif col == 6:  # Month
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.font = Font(name='Calibri', size=11, bold=True, color='8B4513')
                elif col == 7:  # Nominal
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
                    cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
                elif col == 8:  # Status
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    if pembayaran.status == 'lunas':
                        cell.fill = PatternFill(start_color='D4EDDA', end_color='D4EDDA', fill_type='solid')
                        cell.font = Font(name='Calibri', size=11, bold=True, color='155724')
                    else:
                        cell.fill = PatternFill(start_color='FFF3CD', end_color='FFF3CD', fill_type='solid')
                        cell.font = Font(name='Calibri', size=11, bold=True, color='856404')
                elif col == 9:  # Keterangan
                    cell.alignment = Alignment(horizontal='left', vertical='center')
                    cell.font = Font(name='Calibri', size=10, italic=True, color='6C757D')
        
        # Enhanced column widths
        column_widths = [8, 18, 25, 10, 18, 15, 18, 15, 20]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width


def _setup_charts_sheet_enhanced(ws, data_pembayaran, laporan_ringkas, periode_filter,
                                title_font, header_font, data_font, title_fill, header_fill):
    """Setup enhanced charts and analytics sheet with professional design"""
    
    # Professional color scheme - more subtle
    navy_blue = '2C3E50'      # Dark professional blue
    light_gray = 'F8F9FA'     # Very light gray
    medium_gray = 'E9ECEF'    # Medium gray
    soft_blue = '6C757D'      # Soft blue-gray
    success_green = '28A745'  # Professional green
    warning_orange = 'FD7E14' # Professional orange
    danger_red = 'DC3545'     # Professional red
    
    # Professional title with subtle styling
    ws.merge_cells('A1:N3')
    dashboard_text = ('LAPORAN ANALISIS PEMBAYARAN SPP\n'
                     f'Periode: {periode_filter}\n'
                     f'Dicetak: {timezone.now().strftime("%d/%m/%Y %H:%M WIB")}')
    
    ws['A1'] = dashboard_text
    ws['A1'].font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill(start_color=navy_blue, end_color=navy_blue, fill_type='solid')
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 70
    
    # Add professional border
    thin_border = Border(
        left=Side(style='thin', color='CCCCCC'), 
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'), 
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    current_row = 5
    
    # ===== RINGKASAN EKSEKUTIF (Simplified Overview) =====
    if data_pembayaran:
        current_row = _create_executive_summary(ws, data_pembayaran, current_row, navy_blue, light_gray, thin_border)
        current_row += 2
        
        # ===== DISTRIBUSI STATUS =====
        current_row = _create_status_distribution(ws, data_pembayaran, current_row, navy_blue, medium_gray, thin_border)
        current_row += 2
    
    # ===== ANALISIS BULANAN =====
    if laporan_ringkas and len(laporan_ringkas) > 1:
        current_row = _create_monthly_analysis(ws, laporan_ringkas, current_row, navy_blue, light_gray, thin_border)
    
    # Set professional column widths
    column_widths = [18, 15, 15, 15, 15, 15, 15, 12, 12, 12, 12, 12, 12, 12]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64+i)].width = width

def _create_executive_summary(ws, data_pembayaran, start_row, navy_blue, light_gray, thin_border):
    """Create clean executive summary section"""
    # Section header
    ws.merge_cells(f'A{start_row}:N{start_row}')
    ws[f'A{start_row}'] = 'RINGKASAN EKSEKUTIF'
    ws[f'A{start_row}'].font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    ws[f'A{start_row}'].fill = PatternFill(start_color=navy_blue, end_color=navy_blue, fill_type='solid')
    ws[f'A{start_row}'].alignment = Alignment(horizontal='center', vertical='center')
    ws[f'A{start_row}'].border = thin_border
    
    start_row += 2
    
    # Calculate metrics
    total_lunas = sum(1 for p in data_pembayaran if p.status == 'lunas')
    total_pending = sum(1 for p in data_pembayaran if p.status in ['belum lunas', 'belum_lunas'])
    total_all = total_lunas + total_pending
    total_nominal = sum(p.nominal for p in data_pembayaran)
    success_rate = (total_lunas / total_all * 100) if total_all > 0 else 0
    
    # Clean metrics layout - 2 columns, 4 rows
    metrics = [
        ('Total Transaksi', f'{len(data_pembayaran):,}'),
        ('Total Nominal', f'Rp {total_nominal:,.0f}'),
        ('Tingkat Keberhasilan', f'{success_rate:.1f}%'),
        ('Status Sistem', 'Aktif'),
    ]
    
    # Left column metrics
    for i, (label, value) in enumerate(metrics):
        row = start_row + i
        
        # Label
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=1).font = Font(name='Calibri', size=11, bold=True)
        ws.cell(row=row, column=1).fill = PatternFill(start_color=light_gray, end_color=light_gray, fill_type='solid')
        ws.cell(row=row, column=1).border = thin_border
        
        # Separator
        ws.cell(row=row, column=2, value=':')
        ws.cell(row=row, column=2).alignment = Alignment(horizontal='center')
        ws.cell(row=row, column=2).border = thin_border
        
        # Value
        ws.cell(row=row, column=3, value=value)
        ws.cell(row=row, column=3).font = Font(name='Calibri', size=11, bold=True)
        ws.cell(row=row, column=3).border = thin_border
        
        # Merge value cells for better readability
        ws.merge_cells(f'C{row}:E{row}')
    
    return start_row + 4

def _create_status_distribution(ws, data_pembayaran, start_row, navy_blue, medium_gray, thin_border):
    """Create clean status distribution table"""
    # Section header
    ws.merge_cells(f'A{start_row}:G{start_row}')
    ws[f'A{start_row}'] = 'DISTRIBUSI STATUS PEMBAYARAN'
    ws[f'A{start_row}'].font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    ws[f'A{start_row}'].fill = PatternFill(start_color=navy_blue, end_color=navy_blue, fill_type='solid')
    ws[f'A{start_row}'].alignment = Alignment(horizontal='center', vertical='center')
    ws[f'A{start_row}'].border = thin_border
    
    start_row += 2
    
    # Clean table headers
    headers = ['Status', 'Jumlah', 'Persentase', 'Nilai (Rp)', 'Keterangan']
    for col, header in enumerate(headers, 1):
        ws.cell(row=start_row, column=col, value=header)
        ws.cell(row=start_row, column=col).font = Font(name='Calibri', size=11, bold=True)
        ws.cell(row=start_row, column=col).fill = PatternFill(start_color=medium_gray, end_color=medium_gray, fill_type='solid')
        ws.cell(row=start_row, column=col).alignment = Alignment(horizontal='center', vertical='center')
        ws.cell(row=start_row, column=col).border = thin_border
    
    start_row += 1
    
    # Calculate status data
    total_lunas = sum(1 for p in data_pembayaran if p.status == 'lunas')
    total_pending = sum(1 for p in data_pembayaran if p.status in ['belum lunas', 'belum_lunas'])
    total_all = total_lunas + total_pending
    lunas_nominal = sum(p.nominal for p in data_pembayaran if p.status == 'lunas')
    pending_nominal = sum(p.nominal for p in data_pembayaran if p.status in ['belum lunas', 'belum_lunas'])
    
    lunas_percent = (total_lunas/total_all*100 if total_all > 0 else 0)
    pending_percent = (total_pending/total_all*100 if total_all > 0 else 0)
    
    # Status data with professional styling
    status_data = [
        ('LUNAS', total_lunas, f'{lunas_percent:.1f}%', lunas_nominal, 
         'Baik' if lunas_percent >= 80 else 'Perlu Perhatian'),
        ('BELUM LUNAS', total_pending, f'{pending_percent:.1f}%', pending_nominal, 
         'Normal' if pending_percent <= 20 else 'Tinggi')
    ]
    
    for status, jumlah, persen, nominal, keterangan in status_data:
        ws.cell(row=start_row, column=1, value=status)
        ws.cell(row=start_row, column=2, value=jumlah)
        ws.cell(row=start_row, column=3, value=persen)
        ws.cell(row=start_row, column=4, value=nominal)
        ws.cell(row=start_row, column=4).number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
        ws.cell(row=start_row, column=5, value=keterangan)
        
        # Professional styling - subtle colors
        for col in range(1, 6):
            ws.cell(row=start_row, column=col).font = Font(name='Calibri', size=10)
            ws.cell(row=start_row, column=col).alignment = Alignment(horizontal='center' if col != 1 else 'left')
            ws.cell(row=start_row, column=col).border = thin_border
        
        start_row += 1
    
    return start_row

def _create_monthly_analysis(ws, laporan_ringkas, start_row, navy_blue, light_gray, thin_border):
    """Create clean monthly analysis table"""
    ws.merge_cells(f'A{start_row}:H{start_row}')
    ws[f'A{start_row}'] = 'ANALISIS TREN BULANAN'
    ws[f'A{start_row}'].font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    ws[f'A{start_row}'].fill = PatternFill(start_color=navy_blue, end_color=navy_blue, fill_type='solid')
    ws[f'A{start_row}'].alignment = Alignment(horizontal='center', vertical='center')
    ws[f'A{start_row}'].border = thin_border
    
    start_row += 2
    
    # Professional headers
    headers = ['Bulan', 'Total (Rp)', 'Tren', 'Target %', 'Peringkat', 'Status']
    for col, header in enumerate(headers, 1):
        ws.cell(row=start_row, column=col, value=header)
        ws.cell(row=start_row, column=col).font = Font(name='Calibri', size=11, bold=True)
        ws.cell(row=start_row, column=col).fill = PatternFill(start_color=light_gray, end_color=light_gray, fill_type='solid')
        ws.cell(row=start_row, column=col).alignment = Alignment(horizontal='center', vertical='center')
        ws.cell(row=start_row, column=col).border = thin_border
    
    start_row += 1
    
    # Monthly data with clean analysis
    target_monthly = 15000000
    sorted_months = sorted(laporan_ringkas, key=lambda x: x['total'], reverse=True)
    
    for i, item in enumerate(laporan_ringkas):
        ws.cell(row=start_row, column=1, value=item['bulan'])
        ws.cell(row=start_row, column=2, value=item['total'])
        ws.cell(row=start_row, column=2).number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
        
        # Simple trend analysis
        if i > 0:
            prev_total = laporan_ringkas[i-1]['total']
            if item['total'] > prev_total:
                trend = "Naik"
            elif item['total'] < prev_total:
                trend = "Turun"
            else:
                trend = "Stabil"
        else:
            trend = "Baseline"
        
        ws.cell(row=start_row, column=3, value=trend)
        
        # Target achievement
        achievement = (item['total'] / target_monthly * 100) if target_monthly > 0 else 0
        ws.cell(row=start_row, column=4, value=f"{achievement:.1f}%")
        
        # Ranking
        ranking = next((idx+1 for idx, m in enumerate(sorted_months) if m['bulan'] == item['bulan']), len(sorted_months))
        ws.cell(row=start_row, column=5, value=f"#{ranking}")
        
        # Simple status
        if achievement >= 100:
            status = "Excellent"
        elif achievement >= 80:
            status = "Good"
        elif achievement >= 60:
            status = "Fair"
        else:
            status = "Poor"
        
        ws.cell(row=start_row, column=6, value=status)
        
        # Clean styling
        for col in range(1, 7):
            ws.cell(row=start_row, column=col).font = Font(name='Calibri', size=10)
            ws.cell(row=start_row, column=col).alignment = Alignment(horizontal='center' if col != 1 else 'left')
            ws.cell(row=start_row, column=col).border = thin_border
        
        start_row += 1
    
    return start_row

def create_excel_report_siswa(siswa, pembayaran_list, periode_filter):
    """
    Generate Excel report untuk laporan pembayaran SPP per siswa individual
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
    from django.http import HttpResponse
    from datetime import datetime
    from django.db.models import Sum, Count
    
    # Create workbook and worksheet
    wb = Workbook()
    ws = wb.active
    ws.title = f"Laporan Siswa - {siswa.nama}"
    
    # Title styles
    title_font = Font(name='Arial', size=16, bold=True)
    subtitle_font = Font(name='Arial', size=12, bold=True)
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    normal_font = Font(name='Arial', size=10)
    
    # Colors and fills
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    light_blue_fill = PatternFill(start_color='D6EAF8', end_color='D6EAF8', fill_type='solid')
    
    # Border style
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    current_row = 1  # Mulai dari baris 1
    
    # Header sekolah - gabung baris 1 dan 2, center, batasan sampai M
    ws.cell(row=current_row, column=1, value="SEKOLAH MENENGAH KEJURUAN").font = title_font
    ws.cell(row=current_row, column=1).alignment = Alignment(horizontal='center', vertical='center')
    ws.merge_cells(f'A{current_row}:M{current_row + 1}')  # Gabung baris 1-2, sampai kolom M
    current_row += 2
    
    ws.cell(row=current_row, column=1, value="SMK Ma'arif NU 1 Kemranjen").font = subtitle_font
    ws.cell(row=current_row, column=1).alignment = Alignment(horizontal='center')
    ws.merge_cells(f'A{current_row}:M{current_row}')  # Sampai kolom M
    current_row += 1
    
    ws.cell(row=current_row, column=1, value="LAPORAN PEMBAYARAN SPP PER SISWA").font = subtitle_font
    ws.cell(row=current_row, column=1).alignment = Alignment(horizontal='center')
    ws.merge_cells(f'A{current_row}:M{current_row}')  # Sampai kolom M
    current_row += 3
    
    # IDENTITAS SISWA (Kolom A-D, sisi kiri)
    identitas_start_row = current_row
    ws.cell(row=current_row, column=1, value="IDENTITAS SISWA").font = subtitle_font
    ws.cell(row=current_row, column=1).fill = light_blue_fill
    ws.cell(row=current_row, column=1).border = thin_border
    ws.merge_cells(f'A{current_row}:D{current_row}')
    current_row += 1
    
    # Data identitas dengan border (Kolom A-D)
    identitas_data = [
        ("NIS", siswa.nis or "2024009"),
        ("Nama", siswa.nama or "Fajar Nugroho"),
        ("Kelas", siswa.kelas or "X"),
        ("Jurusan", siswa.jurusan or "TKJ"),
        ("Periode", periode_filter or "Seluruh Riwayat")
    ]
    
    for label, value in identitas_data:
        ws.cell(row=current_row, column=1, value=label).font = normal_font
        ws.cell(row=current_row, column=1).border = thin_border
        ws.cell(row=current_row, column=2, value=":").font = normal_font
        ws.cell(row=current_row, column=2).border = thin_border
        ws.cell(row=current_row, column=2).alignment = Alignment(horizontal='center')
        ws.cell(row=current_row, column=3, value=value).font = normal_font
        ws.cell(row=current_row, column=3).border = thin_border
        ws.merge_cells(f'C{current_row}:D{current_row}')
        current_row += 1
    
    current_row += 1
    
    # Calculate statistics - FIX: Handle both status formats
    stats = pembayaran_list.aggregate(
        total_nominal=Sum('nominal') or 0,
        total_transaksi=Count('id_pembayaran')
    )
    total_lunas = pembayaran_list.filter(status='lunas').count()
    # Fix status detection for both formats
    total_belum_lunas = pembayaran_list.filter(
        Q(status='belum lunas') | Q(status='belum_lunas')
    ).count()
    
    # RINGKASAN (Kolom A-D, sisi kiri, lanjutan dari identitas)
    ws.cell(row=current_row, column=1, value="RINGKASAN").font = subtitle_font
    ws.cell(row=current_row, column=1).fill = light_blue_fill
    ws.cell(row=current_row, column=1).border = thin_border
    ws.merge_cells(f'A{current_row}:D{current_row}')
    current_row += 1
    
    # Data ringkasan dengan border (Kolom A-D)
    ringkasan_data = [
        ("Total Transaksi", f"{stats['total_transaksi']} transaksi"),
        ("Total Nominal", f"Rp {stats['total_nominal']:,.0f}"),
        ("Status Lunas", f"{total_lunas} transaksi"),
        ("Status Belum Lunas", f"{total_belum_lunas} transaksi")
    ]
    
    for label, value in ringkasan_data:
        ws.cell(row=current_row, column=1, value=label).font = normal_font
        ws.cell(row=current_row, column=1).border = thin_border
        ws.cell(row=current_row, column=2, value=":").font = normal_font
        ws.cell(row=current_row, column=2).border = thin_border
        ws.cell(row=current_row, column=2).alignment = Alignment(horizontal='center')
        ws.cell(row=current_row, column=3, value=value).font = normal_font
        ws.cell(row=current_row, column=3).border = thin_border
        ws.merge_cells(f'C{current_row}:D{current_row}')
        current_row += 1
    
    # DETAIL TRANSAKSI (Kolom F-M, sisi kanan)
    detail_start_row = identitas_start_row
    ws.cell(row=detail_start_row, column=6, value="DETAIL TRANSAKSI").font = subtitle_font
    ws.cell(row=detail_start_row, column=6).fill = light_blue_fill
    ws.cell(row=detail_start_row, column=6).border = thin_border
    ws.merge_cells(f'F{detail_start_row}:M{detail_start_row}')  # Hanya sampai kolom M untuk menghindari overflow
    detail_start_row += 1
    
    # Header tabel detail transaksi (Kolom F-M)
    headers = [
        "No", "Invoice", "Bulan SPP", "Tanggal", 
        "Nominal", "Metode", "Status", "Keterangan"
    ]
    
    for col_num, header in enumerate(headers, 6):  # Mulai dari kolom 6 (F)
        cell = ws.cell(row=detail_start_row, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border
    
    detail_start_row += 1
    
    # Data rows transaksi (Kolom F-M)
    for idx, pembayaran in enumerate(pembayaran_list, 1):
        # Invoice ID dengan fallback
        invoice_display = pembayaran.invoice_id if pembayaran.invoice_id else f"INV-{pembayaran.id_pembayaran:06d}"
        
        # Fix status display - hanya dari database, tanpa logika tambahan
        status_display = pembayaran.status
        if status_display in ['belum_lunas', 'belum lunas']:
            status_display = 'BELUM LUNAS'
        elif status_display == 'lunas':
            status_display = 'LUNAS'
        
        # Keterangan langsung dari database tanpa kalkulasi
        keterangan_text = pembayaran.keterangan if pembayaran.keterangan else "-"
        
        row_data = [
            idx,
            invoice_display,
            pembayaran.bulan_spp if pembayaran.bulan_spp else 'desember-2025',
            pembayaran.tanggal.strftime('%d/%m/%Y'),
            f"Rp {pembayaran.nominal:,.0f}",
            pembayaran.metode.title() if pembayaran.metode else 'Tunai',
            status_display,
            keterangan_text
        ]
        
        for col_num, value in enumerate(row_data, 6):  # Mulai dari kolom 6 (F)
            cell = ws.cell(row=detail_start_row, column=col_num, value=value)
            cell.font = normal_font
            cell.border = thin_border
            
            # Alignment
            if col_num == 6:  # No
                cell.alignment = Alignment(horizontal='center')
            elif col_num == 10:  # Nominal
                cell.alignment = Alignment(horizontal='right')
            elif col_num == 9:  # Tanggal
                cell.alignment = Alignment(horizontal='center')
            else:
                cell.alignment = Alignment(horizontal='left')
            
            # Status color coding
            if col_num == 12:  # Status column
                if 'belum' in str(value).lower():
                    cell.fill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')  # Light red
                elif 'lunas' in str(value).lower():
                    cell.fill = PatternFill(start_color='E6FFE6', end_color='E6FFE6', fill_type='solid')  # Light green
            elif idx % 2 == 0 and col_num != 12:  # Alternating row colors, except status column
                cell.fill = light_blue_fill
        
        detail_start_row += 1
    
    # Set column widths untuk layout 2 kolom - batasan sampai M
    # Kolom A-D untuk identitas/ringkasan (kiri)
    ws.column_dimensions['A'].width = 15  # Label
    ws.column_dimensions['B'].width = 3   # Titik dua
    ws.column_dimensions['C'].width = 20  # Value
    ws.column_dimensions['D'].width = 5   # Spacer
    ws.column_dimensions['E'].width = 3   # Separator
    
    # Kolom F-M untuk detail transaksi (kanan) - batasan sampai M  
    ws.column_dimensions['F'].width = 5   # No
    ws.column_dimensions['G'].width = 15  # Invoice
    ws.column_dimensions['H'].width = 12  # Bulan SPP
    ws.column_dimensions['I'].width = 12  # Tanggal
    ws.column_dimensions['J'].width = 15  # Nominal
    ws.column_dimensions['K'].width = 10  # Metode
    ws.column_dimensions['L'].width = 15  # Status (diperlebar untuk "BELUM LUNAS")
    ws.column_dimensions['M'].width = 20  # Keterangan
    
    # Footer
    footer_row = max(current_row, detail_start_row) + 2
    ws.cell(row=footer_row, column=1, value=f"Dicetak pada: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}").font = Font(size=9, italic=True)
    
    # Save to response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    
    # Clean filename
    safe_nama = "".join(c for c in siswa.nama if c.isalnum() or c in (' ', '-', '_')).rstrip()
    filename = f"Laporan_Siswa_{safe_nama}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    wb.save(response)
    return response
