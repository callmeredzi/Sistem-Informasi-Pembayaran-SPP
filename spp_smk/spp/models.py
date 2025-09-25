from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

# Custom User Manager
class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('Username is required')
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, password, **extra_fields)

# Model User untuk autentikasi
class User(AbstractBaseUser, PermissionsMixin):
    id_user = models.AutoField(primary_key=True)
    username = models.CharField(max_length=150, unique=True)
    nama_lengkap = models.CharField(max_length=100)
    role = models.CharField(
        max_length=30,
        choices=[
            ('bendahara', 'Bendahara'),
            ('wakil_kesiswaan', 'Wakil Kesiswaan')
        ]
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    last_login = models.DateTimeField(null=True, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['nama_lengkap', 'role']
    
    def get_role_display(self):
        role_dict = {
            'bendahara': 'Bendahara',
            'wakil_kesiswaan': 'Wakil Kesiswaan'
        }
        return role_dict.get(self.role, self.role)
    
    def __str__(self):
        return self.nama_lengkap

# Model Siswa
class Siswa(models.Model):
    JURUSAN_CHOICES = [
        ('TBSM', 'TBSM'),
        ('AKL', 'AKL'),
        ('TKJ', 'TKJ'),
    ]
    
    id_siswa = models.AutoField(primary_key=True)
    nis = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=100)
    kelas = models.CharField(max_length=20)
    jurusan = models.CharField(max_length=100, choices=JURUSAN_CHOICES)
    jenis_kelamin = models.CharField(
        max_length=1,
        choices=[
            ('L', 'Laki-laki'),
            ('P', 'Perempuan')
        ]
    )
    
    def __str__(self):
        return f"{self.nis} - {self.nama}"

# Model Pembayaran
class Pembayaran(models.Model):
    BULAN_CHOICES = [
        ('januari', 'Januari'),
        ('februari', 'Februari'),
        ('maret', 'Maret'),
        ('april', 'April'),
        ('mei', 'Mei'),
        ('juni', 'Juni'),
        ('juli', 'Juli'),
        ('agustus', 'Agustus'),
        ('september', 'September'),
        ('oktober', 'Oktober'),
        ('november', 'November'),
        ('desember', 'Desember'),
    ]
    
    id_pembayaran = models.AutoField(primary_key=True)
    siswa = models.ForeignKey(Siswa, on_delete=models.CASCADE)
    tanggal = models.DateField()
    bulan_spp = models.CharField(max_length=20, choices=BULAN_CHOICES)
    nominal = models.IntegerField()
    metode = models.CharField(
        max_length=10,
        choices=[
            ('tunai', 'Tunai'),
            ('transfer', 'Transfer')
        ]
    )
    bukti_transfer = models.FileField(upload_to='bukti_transfer/', blank=True, null=True)
    keterangan = models.TextField(blank=True, null=True)
    status = models.CharField(
        max_length=15,
        choices=[
            ('lunas', 'Lunas'),
            ('belum lunas', 'Belum Lunas')
        ]
    )
    invoice_id = models.CharField(max_length=30, unique=True, blank=True, null=True)
    
    class Meta:
        ordering = ['-tanggal']
        unique_together = [['siswa', 'bulan_spp']]  # Mencegah duplikasi pembayaran
    
    def generate_invoice(self):
        """Generate invoice dengan format INV-YYYYMM-NNN"""
        from datetime import datetime, date
        
        # Pastikan tanggal adalah objek date
        if isinstance(self.tanggal, str):
            # Jika tanggal masih string, convert ke date object
            try:
                tanggal_obj = datetime.strptime(self.tanggal, '%Y-%m-%d').date()
            except ValueError:
                # Jika format berbeda, gunakan tanggal hari ini
                tanggal_obj = date.today()
        elif isinstance(self.tanggal, datetime):
            tanggal_obj = self.tanggal.date()
        elif self.tanggal is None:
            # Jika tanggal None, gunakan tanggal hari ini
            tanggal_obj = date.today()
        else:
            tanggal_obj = self.tanggal
        
        tahun = tanggal_obj.year
        bulan = tanggal_obj.month
        
        # Format prefix berdasarkan tanggal pembayaran: INV-YYYYMM
        prefix = f"INV-{tahun}{bulan:02d}"
        
        # Cari invoice terakhir di bulan yang sama
        last_invoice = Pembayaran.objects.filter(
            invoice_id__startswith=prefix
        ).exclude(invoice_id__isnull=True).exclude(invoice_id='').exclude(
            id_pembayaran=self.id_pembayaran  # Exclude current record jika sedang update
        ).order_by('-invoice_id').first()
        
        if last_invoice and last_invoice.invoice_id:
            # Extract nomor urut dari invoice terakhir
            try:
                last_number = int(last_invoice.invoice_id.split('-')[2])
                new_number = last_number + 1
            except (IndexError, ValueError):
                new_number = 1
        else:
            new_number = 1
            
        return f"{prefix}-{new_number:03d}"
    
    def save(self, *args, **kwargs):
        """Override save untuk auto-generate invoice"""
        # Generate invoice jika belum ada
        if not self.invoice_id:
            try:
                self.invoice_id = self.generate_invoice()
            except Exception as e:
                # Jika gagal generate invoice, gunakan fallback
                from datetime import date
                today = date.today()
                count = Pembayaran.objects.count() + 1
                self.invoice_id = f"INV-{today.year}{today.month:02d}-{count:03d}"
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.siswa.nama} - {self.bulan_spp} - {self.status}"
