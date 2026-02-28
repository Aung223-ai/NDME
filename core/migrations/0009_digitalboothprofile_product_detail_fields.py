from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_digitalboothprofile_more_video_urls'),
    ]

    operations = [
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_color_1',
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_color_2',
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_description',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_hero',
            field=models.ImageField(blank=True, null=True, upload_to='booth_products/'),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_note',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_price',
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_price_unit',
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_rating',
            field=models.CharField(blank=True, max_length=10),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_size',
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_stock_label',
            field=models.CharField(blank=True, max_length=60),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_title',
            field=models.CharField(blank=True, max_length=120),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='product_detail_weight',
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_address',
            field=models.CharField(blank=True, max_length=220),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_city',
            field=models.CharField(blank=True, max_length=120),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_company_name',
            field=models.CharField(blank=True, max_length=120),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_facebook_url',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_messenger_url',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_phone',
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name='digitalboothprofile',
            name='seller_whatsapp_url',
            field=models.URLField(blank=True),
        ),
    ]

