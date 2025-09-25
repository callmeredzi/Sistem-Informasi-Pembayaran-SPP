import os
import tempfile
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.contrib.staticfiles import finders
from weasyprint import HTML, CSS
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from .models import Pembayaran
import io
import base64

# Import untuk laporan SPP
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Q, Sum, Count
from dateutil.relativedelta import relativedelta


# ========================================
# SECTION: UTILITY FUNCTIONS
# ========================================

def image_to_base64(image_path):
    """
    Konversi gambar ke base64 untuk embedding di template
    """
    try:
        static_path = finders.find(image_path)
        if static_path:
            with open(static_path, 'rb') as img_file:
                return base64.b64encode(img_file.read()).decode('utf-8')
    except:
        pass
    return ""


# ========================================
# SECTION: CETAK BUKTI PEMBAYARAN
# ========================================


def generate_bukti_pembayaran_pdf(request, pembayaran_id):
    """
    Menghasilkan bukti pembayaran dalam format PDF menggunakan WeasyPrint
    """
    
    # Ambil data pembayaran berdasarkan ID
    pembayaran = get_object_or_404(Pembayaran, id_pembayaran=pembayaran_id)
    
    # Context untuk template
    context = {
        'pembayaran': pembayaran,
        'siswa': pembayaran.siswa,
        'logo_base64': image_to_base64('img/logo/logo.png'),
        'cap_base64': image_to_base64('img/cap/cap.png'),
    }
    
    # Render template HTML khusus untuk PDF
    html_string = render_to_string('pembayaran/bukti_pembayaran_pdf.html', context, request=request)
    
    # Buat file temporary untuk PDF
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        # Convert HTML ke PDF menggunakan WeasyPrint
        html = HTML(string=html_string, base_url=request.build_absolute_uri())
        
        # CSS tambahan untuk styling PDF
        css_string = """
        @page {
            size: A4;
            margin: 2cm 1.5cm;
        }
        body {
            font-family: Arial, sans-serif;
            font-size: 12px;
            line-height: 1.4;
            color: #000;
        }
        """
        
        css = CSS(string=css_string)
        html.write_pdf(temp_file.name, stylesheets=[css])
        
        # Baca file PDF yang sudah dibuat
        with open(temp_file.name, 'rb') as pdf_file:
            pdf_content = pdf_file.read()
        
        # Hapus file temporary
        os.unlink(temp_file.name)
    
    # Buat response HTTP dengan PDF
    response = HttpResponse(pdf_content, content_type='application/pdf')
    filename = f"bukti_pembayaran_{pembayaran.siswa.nis}_{pembayaran.bulan_spp}.pdf"
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    
    return response


# === FUNCTIONS FOR LAPORAN SPP ===

def export_laporan_spp_excel(data_pembayaran, periode_filter, tampilan_ringkas=False, laporan_ringkas=None):
    """
    Export laporan SPP ke Excel dengan format yang lebih profesional dan menarik
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Laporan SPP"
    
    # Enhanced Styling definitions
    # Header styles
    main_title_font = Font(name='Calibri', size=18, bold=True, color='FFFFFF')
    subtitle_font = Font(name='Calibri', size=14, italic=True, color='2F4F4F')
    header_font = Font(name='Calibri', size=12, bold=True, color='FFFFFF')
    data_font = Font(name='Calibri', size=11)
    
    # Fill colors
    main_header_fill = PatternFill(start_color='2E8B57', end_color='2E8B57', fill_type='solid')  # Sea Green
    sub_header_fill = PatternFill(start_color='3CB371', end_color='3CB371', fill_type='solid')   # Medium Sea Green
    alternate_fill = PatternFill(start_color='F0F8FF', end_color='F0F8FF', fill_type='solid')   # Alice Blue
    
    # Alignment styles
    center_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    right_alignment = Alignment(horizontal='right', vertical='center')
    left_alignment = Alignment(horizontal='left', vertical='center')
    
    # Border styles
    thick_border = Border(
        left=Side(style='thick', color='2E8B57'),
        right=Side(style='thick', color='2E8B57'),
        top=Side(style='thick', color='2E8B57'),
        bottom=Side(style='thick', color='2E8B57')
    )
    
    thin_border = Border(
        left=Side(style='thin', color='708090'),
        right=Side(style='thin', color='708090'),
        top=Side(style='thin', color='708090'),
        bottom=Side(style='thin', color='708090')
    )
    
    # School Header Section
    if tampilan_ringkas:
        ws.merge_cells('A1:D3')
    else:
        ws.merge_cells('A1:H3')
    
    # Add school logo placeholder and header
    ws['A1'] = 'SMK MA\'ARIF NU 1 KEMRANJEN\nLAPORAN PEMBAYARAN SPP\n' + f'Periode: {periode_filter}'
    ws['A1'].font = main_title_font
    ws['A1'].fill = main_header_fill
    ws['A1'].alignment = center_alignment
    ws['A1'].border = thick_border
    
    # Set row height for header
    ws.row_dimensions[1].height = 60
    ws.row_dimensions[2].height = 15
    ws.row_dimensions[3].height = 15
    
    # Add export info
    if tampilan_ringkas:
        ws.merge_cells('A4:D4')
    else:
        ws.merge_cells('A4:H4')
    
    export_date = timezone.now().strftime('%d/%m/%Y %H:%M WIB')
    ws['A4'] = f'Diekspor pada: {export_date} | Sistem Pembayaran SPP'
    ws['A4'].font = Font(name='Calibri', size=10, italic=True, color='696969')
    ws['A4'].alignment = center_alignment
    ws.row_dimensions[4].height = 20
    
    # Add spacing
    ws.row_dimensions[5].height = 10
    
    if tampilan_ringkas and laporan_ringkas:
        # Enhanced Format ringkas untuk 6/12 bulan
        headers = ['Bulan', 'Debit (Rp)', 'Kredit (Rp)', 'Total (Rp)']
        
        # Set headers with enhanced styling
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=6, column=col, value=header)
            cell.font = header_font
            cell.fill = sub_header_fill
            cell.alignment = center_alignment
            cell.border = thick_border
        
        ws.row_dimensions[6].height = 25
        
        # Set data with alternating colors
        for row, item in enumerate(laporan_ringkas, 7):
            # Month name
            ws.cell(row=row, column=1, value=f" {item['bulan']}")
            # Financial data
            ws.cell(row=row, column=2, value=item['debit'])
            ws.cell(row=row, column=3, value=item['kredit'])
            ws.cell(row=row, column=4, value=item['total'])
            
            # Apply styling
            for col in range(1, 5):
                cell = ws.cell(row=row, column=col)
                cell.font = data_font
                cell.border = thin_border
                
                # Alternating row colors
                if row % 2 == 0:
                    cell.fill = alternate_fill
                
                if col == 1:  # Month column
                    cell.alignment = left_alignment
                    cell.font = Font(name='Calibri', size=11, bold=True)
                else:  # Money columns
                    cell.alignment = right_alignment
                    cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
                    # Different colors for different amounts
                    if col == 4:  # Total column
                        cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
        
        # Enhanced column widths
        column_widths = [30, 25, 25, 25]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width
            
        # Enhanced summary section
        last_row = len(laporan_ringkas) + 8
        ws.row_dimensions[last_row-1].height = 15  # Spacing
        
        # Total section with enhanced styling
        total_all = sum(item['total'] for item in laporan_ringkas)
        total_debit = sum(item['debit'] for item in laporan_ringkas)
        total_kredit = sum(item['kredit'] for item in laporan_ringkas)
        
        # Grand total header
        ws.merge_cells(f'A{last_row}:D{last_row}')
        ws.cell(row=last_row, column=1, value='RINGKASAN TOTAL')
        ws.cell(row=last_row, column=1).font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
        ws.cell(row=last_row, column=1).fill = main_header_fill
        ws.cell(row=last_row, column=1).alignment = center_alignment
        ws.cell(row=last_row, column=1).border = thick_border
        ws.row_dimensions[last_row].height = 25
        
        # Summary details
        summary_data = [
            ('Total Debit:', total_debit),
            ('Total Kredit:', total_kredit),
            ('GRAND TOTAL:', total_all)
        ]
        
        for i, (label, value) in enumerate(summary_data, 1):
            ws.cell(row=last_row + i, column=1, value=label)
            ws.cell(row=last_row + i, column=1).font = Font(name='Calibri', size=12, bold=True)
            ws.cell(row=last_row + i, column=1).alignment = left_alignment
            
            ws.cell(row=last_row + i, column=4, value=value)
            ws.cell(row=last_row + i, column=4).font = Font(name='Calibri', size=12, bold=True, color='2E8B57')
            ws.cell(row=last_row + i, column=4).number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
            ws.cell(row=last_row + i, column=4).alignment = right_alignment
            
            # Special styling for grand total
            if i == 3:
                for col in range(1, 5):
                    cell = ws.cell(row=last_row + i, column=col)
                    cell.fill = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
                    cell.border = thick_border
            
    else:
        # Enhanced Format detail untuk per bulan
        headers = ['No', 'Invoice', 'Nama Siswa', 'Kelas', 'Jurusan', 'Bulan', 'Nominal (Rp)', 'Status']
        
        # Set headers with enhanced styling
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=6, column=col, value=header)
            cell.font = header_font
            cell.fill = sub_header_fill
            cell.alignment = center_alignment
            cell.border = thick_border
        
        ws.row_dimensions[6].height = 25
        
        # Freeze panes to keep header visible when scrolling
        ws.freeze_panes = 'A7'
        
        # Set data with enhanced styling
        for row, pembayaran in enumerate(data_pembayaran, 7):
            # Data population
            ws.cell(row=row, column=1, value=row-6)
            ws.cell(row=row, column=2, value=pembayaran.invoice_id or f"PB-{pembayaran.id_pembayaran}")
            ws.cell(row=row, column=3, value=f"{pembayaran.siswa.nama}")
            ws.cell(row=row, column=4, value=pembayaran.siswa.kelas)
            ws.cell(row=row, column=5, value=pembayaran.siswa.jurusan)
            ws.cell(row=row, column=6, value=f" {pembayaran.get_bulan_spp_display()}")
            ws.cell(row=row, column=7, value=pembayaran.nominal)
            
            # Status without emoji
            status_display = "LUNAS" if pembayaran.status == 'lunas' else "PENDING"
            ws.cell(row=row, column=8, value=status_display)
            
            # Enhanced styling for each cell
            for col in range(1, 9):
                cell = ws.cell(row=row, column=col)
                cell.font = data_font
                cell.border = thin_border
                
                # Alternating row colors
                if row % 2 == 0:
                    cell.fill = alternate_fill
                
                # Column-specific styling
                if col == 1:  # Number column
                    cell.alignment = center_alignment
                    cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
                elif col == 2:  # Invoice column
                    cell.alignment = center_alignment
                    cell.font = Font(name='Calibri', size=11, bold=True, color='4169E1')
                elif col == 3:  # Name column
                    cell.alignment = left_alignment
                    cell.font = Font(name='Calibri', size=11, bold=True)
                elif col == 4 or col == 5:  # Class and Major
                    cell.alignment = center_alignment
                elif col == 6:  # Month
                    cell.alignment = center_alignment
                    cell.font = Font(name='Calibri', size=11, bold=True, color='8B4513')
                elif col == 7:  # Nominal column
                    cell.alignment = right_alignment
                    cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
                    cell.font = Font(name='Calibri', size=11, bold=True, color='2E8B57')
                elif col == 8:  # Status column
                    cell.alignment = center_alignment
                    if pembayaran.status == 'lunas':
                        cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
                        cell.font = Font(name='Calibri', size=11, bold=True, color='006100')
                    else:
                        cell.fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
                        cell.font = Font(name='Calibri', size=11, bold=True, color='9C5700')
        
        # Enhanced column widths
        column_widths = [8, 20, 35, 12, 25, 18, 20, 18]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width
        
        # Enhanced summary section
        last_row = len(data_pembayaran) + 8
        
        # Add separator
        ws.row_dimensions[last_row-1].height = 15
        for col in range(1, 9):
            ws.cell(row=last_row-1, column=col).fill = PatternFill(start_color='D3D3D3', end_color='D3D3D3', fill_type='solid')
            ws.cell(row=last_row-1, column=col).border = thin_border
        
        # Calculate statistics
        total_nominal = sum(p.nominal for p in data_pembayaran)
        total_lunas = sum(1 for p in data_pembayaran if p.status == 'lunas')
        total_belum_lunas = sum(1 for p in data_pembayaran if p.status == 'belum lunas')
        total_records = total_lunas + total_belum_lunas
        
        # Summary header
        ws.merge_cells(f'A{last_row}:H{last_row}')
        ws.cell(row=last_row, column=1, value='RINGKASAN LAPORAN PEMBAYARAN SPP')
        ws.cell(row=last_row, column=1).font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
        ws.cell(row=last_row, column=1).fill = main_header_fill
        ws.cell(row=last_row, column=1).alignment = center_alignment
        ws.cell(row=last_row, column=1).border = thick_border
        ws.row_dimensions[last_row].height = 25
        
        # Statistics with enhanced formatting
        stats = [
            ('Total Nominal Pembayaran:', total_nominal, 'money'),
            ('Total Pembayaran Lunas:', total_lunas, 'count'),
            ('Total Pembayaran Pending:', total_belum_lunas, 'count'),
            ('Total Seluruh Transaksi:', total_records, 'count'),
            (' Persentase Lunas:', f"{(total_lunas/total_records*100 if total_records > 0 else 0):.1f}%", 'percent'),
            (' Persentase Pending:', f"{(total_belum_lunas/total_records*100 if total_records > 0 else 0):.1f}%", 'percent')
        ]
        
        for i, (label, value, type_) in enumerate(stats, 1):
            # Label
            ws.cell(row=last_row + i, column=1, value=label)
            ws.cell(row=last_row + i, column=1).font = Font(name='Calibri', size=12, bold=True)
            ws.cell(row=last_row + i, column=1).alignment = left_alignment
            
            # Value
            if type_ == 'money':
                ws.cell(row=last_row + i, column=3, value=value)
                ws.cell(row=last_row + i, column=3).number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'
                ws.cell(row=last_row + i, column=3).font = Font(name='Calibri', size=12, bold=True, color='2E8B57')
            else:
                ws.cell(row=last_row + i, column=3, value=str(value))
                color = '2E8B57' if 'Lunas' in label or 'Persentase Lunas' in label else 'CD853F'
                ws.cell(row=last_row + i, column=3).font = Font(name='Calibri', size=12, bold=True, color=color)
            
            ws.cell(row=last_row + i, column=3).alignment = left_alignment
            
            # Add background for important stats
            if i <= 2:  # Total and Lunas
                for col in range(1, 4):
                    ws.cell(row=last_row + i, column=col).fill = PatternFill(start_color='F0FFF0', end_color='F0FFF0', fill_type='solid')
        
        # Footer information
        footer_row = last_row + len(stats) + 2
        ws.merge_cells(f'A{footer_row}:H{footer_row}')
        footer_text = f" Laporan ini dihasilkan secara otomatis oleh Sistem Pembayaran SPP SMK Ma'arif NU 1 Kemranjen"
        ws.cell(row=footer_row, column=1, value=footer_text)
        ws.cell(row=footer_row, column=1).font = Font(name='Calibri', size=10, italic=True, color='696969')
        ws.cell(row=footer_row, column=1).alignment = center_alignment
    
    # Simpan ke memory buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    # Buat response HTTP dengan file Excel yang enhanced
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    
    # Format filename yang lebih informatif
    today = timezone.now().strftime('%Y%m%d_%H%M')
    clean_periode = periode_filter.replace(' ', '_').replace('/', '-').replace(':', '')
    tipe = "Ringkas" if tampilan_ringkas else "Detail"
    filename = f"Laporan_SPP_{tipe}_{clean_periode}_{today}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


# ========================================
# SECTION: LAPORAN SPP
# ========================================

def filter_laporan_spp(pembayaran_queryset, rentang_waktu='perbulan', bulan_pilihan=None):
    """
    Filter data pembayaran SPP berdasarkan rentang waktu yang dipilih.
    
    Args:
        pembayaran_queryset: QuerySet dari model Pembayaran
        rentang_waktu: string ('perbulan', '6bulan', '12bulan')
        bulan_pilihan: string nama bulan untuk filter perbulan (opsional)
    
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
    
    if rentang_waktu == 'perbulan':
        if bulan_pilihan:
            # Filter berdasarkan bulan tertentu di tahun ini
            bulan_dict = {
                'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
                'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
                'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
            }
            
            bulan_angka = bulan_dict.get(bulan_pilihan.lower())
            if bulan_angka:
                data_pembayaran = pembayaran_queryset.filter(
                    tanggal__month=bulan_angka,
                    tanggal__year=sekarang.year
                )
                periode_filter = f"{bulan_pilihan.title()} {sekarang.year}"
                tanggal_mulai = datetime(sekarang.year, bulan_angka, 1).date()
            else:
                # Jika bulan tidak valid, tampilkan bulan ini
                data_pembayaran = pembayaran_queryset.filter(
                    tanggal__month=sekarang.month,
                    tanggal__year=sekarang.year
                )
                periode_filter = f"{sekarang.strftime('%B')} {sekarang.year}"
                tanggal_mulai = datetime(sekarang.year, sekarang.month, 1).date()
        else:
            # Filter bulan ini jika tidak ada bulan yang dipilih
            data_pembayaran = pembayaran_queryset.filter(
                tanggal__month=sekarang.month,
                tanggal__year=sekarang.year
            )
            periode_filter = f"{sekarang.strftime('%B')} {sekarang.year}"
            tanggal_mulai = datetime(sekarang.year, sekarang.month, 1).date()
        
        tampilan_ringkas = False
        
    elif rentang_waktu == '6bulan':
        # 6 bulan terakhir
        tanggal_mulai = (sekarang - relativedelta(months=6)).date()
        data_pembayaran = pembayaran_queryset.filter(
            tanggal__gte=tanggal_mulai,
            tanggal__lte=tanggal_akhir
        )
        periode_filter = f"6 Bulan Terakhir ({tanggal_mulai.strftime('%m/%Y')} - {tanggal_akhir.strftime('%m/%Y')})"
        tampilan_ringkas = True
        
    elif rentang_waktu == '12bulan':
        # 12 bulan terakhir
        tanggal_mulai = (sekarang - relativedelta(months=12)).date()
        data_pembayaran = pembayaran_queryset.filter(
            tanggal__gte=tanggal_mulai,
            tanggal__lte=tanggal_akhir
        )
        periode_filter = f"12 Bulan Terakhir ({tanggal_mulai.strftime('%m/%Y')} - {tanggal_akhir.strftime('%m/%Y')})"
        tampilan_ringkas = True
        
    else:
        # Default ke bulan ini
        data_pembayaran = pembayaran_queryset.filter(
            tanggal__month=sekarang.month,
            tanggal__year=sekarang.year
        )
        periode_filter = f"{sekarang.strftime('%B')} {sekarang.year}"
        tanggal_mulai = datetime(sekarang.year, sekarang.month, 1).date()
        tampilan_ringkas = False
    
    # Hitung statistik
    total_pembayaran = data_pembayaran.aggregate(
        total_nominal=Sum('nominal'),
        total_transaksi=Count('id_pembayaran')
    )
    
    lunas_count = data_pembayaran.filter(status='lunas').count()
    belum_lunas_count = data_pembayaran.filter(status='belum lunas').count()
    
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
    Mengelompokkan data pembayaran per bulan dan menghitung total debit/kredit.
    
    Args:
        data_pembayaran: QuerySet pembayaran yang sudah difilter
        tanggal_mulai: tanggal mulai filter
        tanggal_akhir: tanggal akhir filter
    
    Returns:
        list: Data pembayaran yang dikelompokkan per bulan
    """
    from collections import defaultdict
    
    # Group pembayaran by month
    laporan_bulanan = defaultdict(lambda: {'debit': 0, 'kredit': 0, 'total': 0})
    
    for pembayaran in data_pembayaran:
        bulan_key = pembayaran.tanggal.strftime('%Y-%m')
        bulan_display = pembayaran.tanggal.strftime('%B %Y')
        
        if pembayaran.status == 'lunas':
            laporan_bulanan[bulan_key]['debit'] += pembayaran.nominal
        else:
            laporan_bulanan[bulan_key]['kredit'] += pembayaran.nominal
        
        laporan_bulanan[bulan_key]['bulan'] = bulan_display
        laporan_bulanan[bulan_key]['total'] = (
            laporan_bulanan[bulan_key]['debit'] - laporan_bulanan[bulan_key]['kredit']
        )
    
    # Convert to list and sort by month
    result = []
    for bulan_key, data in laporan_bulanan.items():
        result.append({
            'bulan_key': bulan_key,
            'bulan': data['bulan'],
            'debit': data['debit'],
            'kredit': data['kredit'],
            'total': data['total']
        })
    
    # Sort by year-month key
    result.sort(key=lambda x: x['bulan_key'])
    
    return result
