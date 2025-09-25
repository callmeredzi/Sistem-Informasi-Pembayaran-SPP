# Sistem Pembayaran SPP SMK

Sistem informasi untuk mengelola pembayaran SPP menggunakan Django.

**Python Version**: 3.12.3

## 📋 Fitur

- **Manajemen User**: Autentikasi Bendahara dan Kesiswaan
- **Manajemen Siswa**: CRUD data siswa (NIS, nama, kelas, jurusan)
- **Pembayaran SPP**: Pembayaran tunai/transfer dengan upload bukti
- **Dashboard**: Dashboard berbeda untuk Bendahara dan Kesiswaan
- **Generate Bukti Pembayaran**: Export bukti pembayaran siswa dalam format PDF yang siap cetak
- **Sistem Laporan**: Laporan Siswa (Format PDF dan Excel) dan Laporan SPP (Format Excel)
- **Histori**: Tracking riwayat pembayaran siswa


## 🛠️ Instalasi

### 1. Clone Repository

```bash
git clone https://github.com/your-username/Sistem-Informasi_Pembayaran-SPP.git
cd Sistem-Informasi_Pembayaran-SPP
```

### 2. Buat Virtual Environment

**Ubuntu/Linux:**
```bash
python3 -m venv env
source env/bin/activate
```

**Windows:**
```bash
python -m venv env
env\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Database
- Buat database MySQL dengan nama `sesuai_keinginan`
- Edit `spp_smk/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'sesuai_database',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

### 5. Migrasi Database
```bash
cd spp_smk
python manage.py makemigrations
python manage.py migrate
```

### 6. Jalankan Server
```bash
python manage.py runserver
```

Akses: `http://127.0.0.1:8000`

## 🐛 Troubleshooting

### Ubuntu/Linux Errors

#### 1. Python/pip tidak ditemukan
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

#### 2. Error mysqlclient installation
```bash
sudo apt-get install python3-dev default-libmysqlclient-dev build-essential
pip install mysqlclient
```

#### 3. Error WeasyPrint dependencies
```bash
sudo apt-get install python3-dev python3-pip python3-cffi python3-brotli libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0
```

#### 4. Permission denied pada direktori media
```bash
chmod 755 spp_smk/media/
chmod 755 spp_smk/media/bukti_transfer/
```

### Windows Errors

#### 1. mysqlclient installation error
```bash
# Option 1: Install PyMySQL sebagai alternatif
pip install PyMySQL
```
Tambahkan di `spp_smk/settings.py`:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

#### 2. WeasyPrint installation error
- Install Microsoft Visual C++ Build Tools
- Atau gunakan WSL (Windows Subsystem for Linux)
- Alternatif: Install via conda
```bash
conda install -c conda-forge weasyprint
```

#### 3. Error 'python' tidak dikenali
- Pastikan Python sudah di-add ke PATH
- Gunakan `py` instead of `python`:
```bash
py -m venv env
py manage.py runserver
```

#### 4. Virtual environment activation error
```bash
# Jika PowerShell restrict execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
env\Scripts\activate
```

### Common Database Errors

#### 1. MySQL connection refused
- Pastikan MySQL service berjalan:
```bash
# Ubuntu
sudo systemctl start mysql
sudo systemctl enable mysql

# Windows (sebagai Administrator)
net start mysql80
```

#### 2. Database tidak exist
```sql
CREATE DATABASE nama_database_anda;
```

#### 3. User permission error
```sql
GRANT ALL PRIVILEGES ON nama_database_anda.* TO 'username'@'localhost';
FLUSH PRIVILEGES;
```
