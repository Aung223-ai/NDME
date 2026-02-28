from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0018_product_and_media'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='warranty_time',
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name='product',
            name='warranty_how',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='product',
            name='made_in',
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name='product',
            name='key_attributes',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='product',
            name='reviews',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='product',
            name='product_information',
            field=models.TextField(blank=True),
        ),
    ]
