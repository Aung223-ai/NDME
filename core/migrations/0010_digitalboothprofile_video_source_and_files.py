from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0009_digitalboothprofile_product_detail_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_2',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_3',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_1',
            field=models.CharField(choices=[('link', 'Video Link'), ('file', 'Video File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_2',
            field=models.CharField(choices=[('link', 'Video Link'), ('file', 'Video File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_3',
            field=models.CharField(choices=[('link', 'Video Link'), ('file', 'Video File')], default='link', max_length=10),
        ),
    ]

