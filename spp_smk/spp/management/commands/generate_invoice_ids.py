from django.core.management.base import BaseCommand
from spp.models import Pembayaran
from datetime import datetime


class Command(BaseCommand):
    help = 'Generate invoice ID untuk pembayaran yang belum memiliki invoice_id'

    def handle(self, *args, **options):
        # Cari pembayaran yang belum punya invoice_id, urutkan berdasarkan tanggal
        pembayaran_tanpa_invoice = Pembayaran.objects.filter(
            invoice_id__isnull=True
        ).order_by('tanggal', 'id_pembayaran')

        count_updated = 0
        
        self.stdout.write(f"Found {pembayaran_tanpa_invoice.count()} pembayaran without invoice_id")
        
        for pembayaran in pembayaran_tanpa_invoice:
            try:
                # Generate invoice berdasarkan tanggal pembayaran
                tahun = pembayaran.tanggal.year
                bulan = pembayaran.tanggal.month
                prefix = f"INV-{tahun}{bulan:02d}"
                
                # Cari invoice terakhir di periode yang sama
                last_invoice = Pembayaran.objects.filter(
                    invoice_id__startswith=prefix
                ).exclude(invoice_id__isnull=True).exclude(invoice_id='').order_by('-invoice_id').first()
                
                if last_invoice and last_invoice.invoice_id:
                    try:
                        last_number = int(last_invoice.invoice_id.split('-')[2])
                        new_number = last_number + 1
                    except (IndexError, ValueError):
                        new_number = 1
                else:
                    new_number = 1
                
                new_invoice = f"{prefix}-{new_number:03d}"
                
                # Update invoice_id
                pembayaran.invoice_id = new_invoice
                pembayaran.save(update_fields=['invoice_id'])
                
                count_updated += 1
                self.stdout.write(
                    f"✅ {count_updated}. {pembayaran.siswa.nama} - {pembayaran.bulan_spp} ({pembayaran.tanggal}) -> {new_invoice}"
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f"❌ Error updating {pembayaran.siswa.nama} - {pembayaran.bulan_spp}: {str(e)}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(f'\n🎉 Successfully updated {count_updated} pembayaran records with invoice IDs')
        )
