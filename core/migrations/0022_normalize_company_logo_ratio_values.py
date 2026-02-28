from django.db import migrations


def normalize_logo_ratios(apps, schema_editor):
    DigitalBoothProfile = apps.get_model('core', 'DigitalBoothProfile')
    DigitalBoothProfile.objects.filter(company_logo_ratio='square').update(company_logo_ratio='r1_1')
    DigitalBoothProfile.objects.filter(company_logo_ratio='wide').update(company_logo_ratio='r1_5')
    DigitalBoothProfile.objects.filter(company_logo_ratio__isnull=True).update(company_logo_ratio='r1_1')


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0021_alter_digitalboothprofile_company_logo_ratio'),
    ]

    operations = [
        migrations.RunPython(normalize_logo_ratios, migrations.RunPython.noop),
    ]
