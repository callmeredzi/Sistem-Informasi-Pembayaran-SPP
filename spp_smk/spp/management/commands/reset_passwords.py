from django.core.management.base import BaseCommand
from spp.models import User


class Command(BaseCommand):
    help = 'Reset password untuk user bendahara dan kesiswaan'

    def handle(self, *args, **options):
        try:
            # Set password untuk bendahara
            bendahara = User.objects.get(username='bendahara')
            bendahara.set_password('bendahara123')
            bendahara.save()
            self.stdout.write(
                self.style.SUCCESS(f'✅ Password bendahara berhasil di-set: bendahara123')
            )
            
            # Set password untuk kesiswaan
            kesiswaan = User.objects.get(username='kesiswaan')
            kesiswaan.set_password('kesiswaan123')
            kesiswaan.save()
            self.stdout.write(
                self.style.SUCCESS(f'✅ Password kesiswaan berhasil di-set: kesiswaan123')
            )
            
            # Test password
            if bendahara.check_password('bendahara123'):
                self.stdout.write('✅ Test password bendahara: BERHASIL')
            else:
                self.stdout.write(self.style.ERROR('❌ Test password bendahara: GAGAL'))
                
            if kesiswaan.check_password('kesiswaan123'):
                self.stdout.write('✅ Test password kesiswaan: BERHASIL')
            else:
                self.stdout.write(self.style.ERROR('❌ Test password kesiswaan: GAGAL'))
                
        except User.DoesNotExist as e:
            self.stdout.write(
                self.style.ERROR(f'❌ User tidak ditemukan: {e}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {e}')
            )
