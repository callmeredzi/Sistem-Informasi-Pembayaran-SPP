# Generated manually for adding invoice_id field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('spp', '0002_add_bukti_transfer'),
    ]

    operations = [
        migrations.AddField(
            model_name='pembayaran',
            name='invoice_id',
            field=models.CharField(blank=True, max_length=30, null=True, unique=True),
        ),
        migrations.AlterUniqueTogether(
            name='pembayaran',
            unique_together={('siswa', 'bulan_spp')},
        ),
    ]
