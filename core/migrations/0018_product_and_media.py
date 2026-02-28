from django.db import migrations, models
import django.db.models.deletion


def migrate_products(apps, schema_editor):
    User = apps.get_model('core', 'User')
    ProductType = apps.get_model('core', 'ProductType')
    DigitalBoothProfile = apps.get_model('core', 'DigitalBoothProfile')
    Product = apps.get_model('core', 'Product')
    ProductMedia = apps.get_model('core', 'ProductMedia')

    booths = DigitalBoothProfile.objects.select_related('user', 'product_1_type', 'product_2_type', 'product_3_type')
    for booth in booths:
        def add_product(slot):
            name = getattr(booth, f'product_{slot}_name')
            if not name:
                return
            price = getattr(booth, f'product_{slot}_price')
            ptype = getattr(booth, f'product_{slot}_type')
            product = Product.objects.create(
                user=booth.user,
                booth=booth,
                product_type=ptype,
                name=name,
                price=price or '',
                description='',
            )
            image = getattr(booth, f'product_{slot}_image')
            if image:
                ProductMedia.objects.create(
                    product=product,
                    media_type='image',
                    source='file',
                    file=image,
                    sort_order=0,
                )
        add_product(1)
        add_product(2)
        add_product(3)


def reverse_products(apps, schema_editor):
    Product = apps.get_model('core', 'Product')
    ProductMedia = apps.get_model('core', 'ProductMedia')
    ProductMedia.objects.all().delete()
    Product.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0017_delete_sitebrand'),
    ]

    operations = [
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120)),
                ('price', models.CharField(blank=True, max_length=40)),
                ('description', models.TextField(blank=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('booth', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='products', to='core.digitalboothprofile')),
                ('product_type', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='products', to='core.producttype')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='products', to='core.user')),
            ],
        ),
        migrations.CreateModel(
            name='ProductMedia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('media_type', models.CharField(choices=[('image', 'Image'), ('video', 'Video')], max_length=10)),
                ('source', models.CharField(choices=[('link', 'Link'), ('file', 'File')], default='file', max_length=10)),
                ('file', models.FileField(blank=True, null=True, upload_to='product_media/')),
                ('url', models.URLField(blank=True)),
                ('sort_order', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('product', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='media', to='core.product')),
            ],
        ),
        migrations.RunPython(migrate_products, reverse_products),
    ]
