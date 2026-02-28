from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_digitalboothprofile_about_company_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_2',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_3',
            field=models.URLField(blank=True),
        ),
    ]

