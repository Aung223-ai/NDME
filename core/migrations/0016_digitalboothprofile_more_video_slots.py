from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0015_plan_duration_months'),
    ]

    operations = [
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_4',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_5',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_6',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_7',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_8',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_9',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_source_10',
            field=models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='link', max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_4',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_5',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_6',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_7',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_8',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_9',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_url_10',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_4',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_5',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_6',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_7',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_8',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_9',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='promo_video_file_10',
            field=models.FileField(blank=True, null=True, upload_to='booth_video_files/'),
        ),
    ]
