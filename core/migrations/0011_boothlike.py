from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0010_digitalboothprofile_video_source_and_files'),
    ]

    operations = [
        migrations.CreateModel(
            name='BoothLike',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('booth', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='likes', to='core.digitalboothprofile')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='booth_likes', to='core.user')),
            ],
            options={
                'ordering': ['-created_at'],
                'unique_together': {('user', 'booth')},
            },
        ),
    ]

