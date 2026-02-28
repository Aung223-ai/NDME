from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0016_digitalboothprofile_more_video_slots'),
    ]

    operations = [
        migrations.DeleteModel(
            name='SiteBrand',
        ),
    ]
