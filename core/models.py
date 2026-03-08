from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    LEVEL_ORDER = {
        'visitor': 0,
        'basic': 1,
        'standard': 2,
        'premium': 3,
        'platinum': 4,
    }
    ROLE_CHOICES = (
        ('visitor', 'Visitor'),
        ('admin', 'Admin'),
    )
    LEVEL_CHOICES = (
        ('visitor', '🌱 Visitor'),
        ('basic', '🌱 Basic Booth'),
        ('standard', '⚡ Standard Booth'),
        ('premium', '🚀 Premium Booth'),
        ('platinum', '👑 Platinum Expo Partner'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='visitor')
    account_level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='visitor')
    level_expiry = models.DateField(blank=True, null=True)
    account_id = models.CharField(max_length=7, unique=True, blank=True, null=True)

    def get_level_icon(self):
        icons = {'visitor': '🌱', 'basic': '🌱', 'standard': '⚡', 'premium': '🚀', 'platinum': '👑'}
        return icons.get(self.account_level, '🌱')

    def get_level_name(self):
        names = {'visitor': 'Visitor', 'basic': 'Basic Booth', 'standard': 'Standard Booth', 'premium': 'Premium Booth', 'platinum': 'Platinum Expo Partner'}
        return names.get(self.account_level, 'Visitor')

    def get_level_color(self):
        colors = {'visitor': '#a078f8', 'basic': '#2f69ff', 'standard': '#8850f8', 'premium': '#a078f8', 'platinum': '#a078f8'}
        return colors.get(self.account_level, '#a078f8')

    def is_plan_active(self):
        if self.role == 'admin':
            return True
        if self.account_level == 'visitor':
            return False
        if self.level_expiry and self.level_expiry < timezone.localdate():
            return False
        return True

    def has_plan_level(self, minimum_level):
        if self.role == 'admin':
            return True
        if not self.is_plan_active():
            return False
        current = self.LEVEL_ORDER.get(self.account_level, 0)
        required = self.LEVEL_ORDER.get(minimum_level, 999)
        return current >= required

    def can_access_dashboard(self):
        return self.role == 'admin' or self.is_plan_active()

    def can_access_meet(self):
        # Direct chat is available for all paid plans
        return self.has_plan_level('basic')

    def can_access_exhibitor_features(self):
        # Booth detail page is available for all paid plans
        return self.has_plan_level('basic')

    def can_access_product_features(self):
        return self.has_plan_level('basic')

    def can_use_featured_listing(self):
        return self.has_plan_level('standard')

    def can_use_featured_placement_priority(self):
        return self.has_plan_level('premium')

    def can_use_featured_placement_top(self):
        return self.has_plan_level('platinum')

    def can_access_analytics_dashboard(self):
        return self.has_plan_level('premium')

    def can_show_verified_badge(self):
        return self.has_plan_level('premium')

    def can_use_homepage_banner(self):
        return self.has_plan_level('basic')

    def has_account_manager(self):
        return self.has_plan_level('platinum')

    def can_use_gallery(self):
        return self.has_plan_level('standard')

    def can_use_video_introduction(self):
        return self.has_plan_level('standard')

    def video_upload_limit(self):
        if self.role == 'admin':
            return 10
        limits = {
            'basic': 0,
            'standard': 1,
            'premium': 3,
            'platinum': 10,
        }
        return limits.get(self.account_level, 0)

    def can_use_custom_landing_page(self):
        return self.has_plan_level('platinum')

    def can_use_priority_lead_notification(self):
        return self.has_plan_level('platinum')

    def product_limit(self):
        if self.role == 'admin':
            return None
        limits = {
            'basic': 5,
            'standard': 15,
            'premium': 30,
            'platinum': None,
        }
        return limits.get(self.account_level, 0)

    def product_image_limit(self):
        limits = {
            'basic': 3,
            'standard': 3,
            'premium': 5,
            'platinum': None,
        }
        return limits.get(self.account_level, 0)

    def product_video_limit(self):
        limits = {
            'basic': 0,
            'standard': 1,
            'premium': 3,
            'platinum': None,
        }
        return limits.get(self.account_level, 0)

    def save(self, *args, **kwargs):
        if not self.account_id:
            import random
            while True:
                new_id = str(random.randint(1000000, 9999999))
                if not User.objects.filter(account_id=new_id).exists():
                    self.account_id = new_id
                    break
        super().save(*args, **kwargs)


class SiteContent(models.Model):
    about_us = models.TextField(blank=True)
    about_us_image = models.ImageField(upload_to='site_content/', blank=True, null=True)
    what_is_solar_expo = models.TextField(blank=True)
    what_is_solar_expo_image = models.ImageField(upload_to='site_content/', blank=True, null=True)
    why_choose_us = models.TextField(blank=True)
    why_choose_us_image = models.ImageField(upload_to='site_content/', blank=True, null=True)
    our_plans_image = models.ImageField(upload_to='site_content/', blank=True, null=True)
    our_vision = models.TextField(blank=True)
    our_mission = models.TextField(blank=True)
    get_in_touch = models.TextField(blank=True)
    theme_black = models.CharField(max_length=7, default='#111111')
    theme_white = models.CharField(max_length=7, default='#ffffff')
    theme_surface = models.CharField(max_length=7, default='#f8f8ff')
    theme_primary = models.CharField(max_length=7, default='#a078f8')
    theme_deep = models.CharField(max_length=7, default='#8850f8')
    theme_accent = models.CharField(max_length=7, default='#2f69ff')
    site_bg_mode = models.CharField(max_length=10, default='color')
    site_bg_color = models.CharField(max_length=7, default='#f8f8ff')
    site_bg_url = models.URLField(blank=True)
    site_bg_media = models.FileField(upload_to='site_content/backgrounds/', blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Site Content"


class Product(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    booth = models.ForeignKey('DigitalBoothProfile', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    product_type = models.ForeignKey('ProductType', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    name = models.CharField(max_length=120)
    price = models.CharField(max_length=40, blank=True)
    description = models.TextField(blank=True)
    warranty_time = models.CharField(max_length=80, blank=True)
    warranty_how = models.TextField(blank=True)
    made_in = models.CharField(max_length=80, blank=True)
    key_attributes = models.TextField(blank=True)
    reviews = models.TextField(blank=True)
    product_information = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ProductMedia(models.Model):
    MEDIA_TYPES = (
        ('image', 'Image'),
        ('video', 'Video'),
    )
    VIDEO_SOURCE_CHOICES = (
        ('link', 'Link'),
        ('file', 'File'),
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='media')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES)
    source = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='file')
    file = models.FileField(upload_to='product_media/', blank=True, null=True)
    url = models.URLField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.media_type}"


class PlanSetting(models.Model):
    PLAN_CHOICES = (
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('premium', 'Premium'),
        ('platinum', 'Platinum'),
    )

    plan_key = models.CharField(max_length=20, choices=PLAN_CHOICES, unique=True)
    display_name = models.CharField(max_length=50)
    price_label = models.CharField(max_length=50)
    duration_months = models.PositiveIntegerField(default=1)
    features = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['plan_key']

    def __str__(self):
        return self.display_name


class ProductType(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class DigitalBoothProfile(models.Model):
    FEATURED_CHOICES = (
        ('none', 'No Featured Placement'),
        ('priority', 'Priority Placement (Premium)'),
        ('top_sponsored', 'Top Sponsored (Platinum)'),
    )
    VIDEO_SOURCE_CHOICES = (
        ('link', 'Video Link'),
        ('file', 'Video File'),
    )
    LOGO_RATIO_CHOICES = (
        ('r1_1', '1:1'),
        ('r1_2', '1:2'),
        ('r1_3', '1:3'),
        ('r1_4', '1:4'),
        ('r1_5', '1:5'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='digital_booth')
    company_name = models.CharField(max_length=120, blank=True)
    company_tagline = models.CharField(max_length=220, blank=True)
    company_logo = models.ImageField(upload_to='booth_company/', blank=True, null=True)
    company_logo_ratio = models.CharField(max_length=10, choices=LOGO_RATIO_CHOICES, default='r1_1')
    product_service = models.TextField(blank=True)
    about_company = models.TextField(blank=True)
    years_experience = models.CharField(max_length=30, blank=True)
    installs_count = models.CharField(max_length=30, blank=True)
    cities_count = models.CharField(max_length=30, blank=True)
    certifications = models.TextField(blank=True, help_text='One per line')
    response_time_text = models.CharField(max_length=60, blank=True)
    rating_value = models.CharField(max_length=10, blank=True)
    reviews_count = models.CharField(max_length=20, blank=True)
    inquiry_form_enabled = models.BooleanField(default=True)
    direct_message_enabled = models.BooleanField(default=True)
    featured_placement = models.CharField(max_length=20, choices=FEATURED_CHOICES, default='none')
    promo_video_source_1 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_2 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_3 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_4 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_5 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_6 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_7 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_8 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_9 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_source_10 = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='link')
    promo_video_url = models.URLField(blank=True)
    promo_video_url_2 = models.URLField(blank=True)
    promo_video_url_3 = models.URLField(blank=True)
    promo_video_url_4 = models.URLField(blank=True)
    promo_video_url_5 = models.URLField(blank=True)
    promo_video_url_6 = models.URLField(blank=True)
    promo_video_url_7 = models.URLField(blank=True)
    promo_video_url_8 = models.URLField(blank=True)
    promo_video_url_9 = models.URLField(blank=True)
    promo_video_url_10 = models.URLField(blank=True)
    promo_video_file = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_2 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_3 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_4 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_5 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_6 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_7 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_8 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_9 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    promo_video_file_10 = models.FileField(upload_to='booth_video_files/', blank=True, null=True)
    video_thumbnail = models.ImageField(upload_to='booth_video/', blank=True, null=True)
    homepage_banner = models.ImageField(upload_to='booth_banners/', blank=True, null=True)
    project_1_title = models.CharField(max_length=120, blank=True)
    project_1_location = models.CharField(max_length=120, blank=True)
    project_1_image = models.ImageField(upload_to='booth_projects/', blank=True, null=True)
    project_2_image = models.ImageField(upload_to='booth_projects/', blank=True, null=True)
    project_3_image = models.ImageField(upload_to='booth_projects/', blank=True, null=True)
    product_1_name = models.CharField(max_length=100, blank=True)
    product_1_price = models.CharField(max_length=40, blank=True)
    product_1_type = models.ForeignKey(ProductType, on_delete=models.SET_NULL, blank=True, null=True, related_name='product_slot_1_booths')
    product_1_image = models.ImageField(upload_to='booth_products/', blank=True, null=True)
    product_2_name = models.CharField(max_length=100, blank=True)
    product_2_price = models.CharField(max_length=40, blank=True)
    product_2_type = models.ForeignKey(ProductType, on_delete=models.SET_NULL, blank=True, null=True, related_name='product_slot_2_booths')
    product_2_image = models.ImageField(upload_to='booth_products/', blank=True, null=True)
    product_3_name = models.CharField(max_length=100, blank=True)
    product_3_price = models.CharField(max_length=40, blank=True)
    product_3_type = models.ForeignKey(ProductType, on_delete=models.SET_NULL, blank=True, null=True, related_name='product_slot_3_booths')
    product_3_image = models.ImageField(upload_to='booth_products/', blank=True, null=True)
    review_1_name = models.CharField(max_length=80, blank=True)
    review_1_text = models.TextField(blank=True)
    review_2_name = models.CharField(max_length=80, blank=True)
    review_2_text = models.TextField(blank=True)
    why_choose_items = models.TextField(blank=True, help_text='One per line')
    lead_form_title = models.CharField(max_length=120, blank=True)
    lead_form_subtitle = models.CharField(max_length=240, blank=True)
    product_detail_title = models.CharField(max_length=120, blank=True)
    product_detail_price = models.CharField(max_length=40, blank=True)
    product_detail_price_unit = models.CharField(max_length=40, blank=True)
    product_detail_stock_label = models.CharField(max_length=60, blank=True)
    product_detail_rating = models.CharField(max_length=10, blank=True)
    product_detail_size = models.CharField(max_length=80, blank=True)
    product_detail_weight = models.CharField(max_length=80, blank=True)
    product_detail_description = models.TextField(blank=True)
    product_detail_note = models.TextField(blank=True)
    product_detail_hero = models.ImageField(upload_to='booth_products/', blank=True, null=True)
    product_detail_color_1 = models.CharField(max_length=20, blank=True)
    product_detail_color_2 = models.CharField(max_length=20, blank=True)
    seller_company_name = models.CharField(max_length=120, blank=True)
    seller_city = models.CharField(max_length=120, blank=True)
    seller_address = models.CharField(max_length=220, blank=True)
    seller_phone = models.CharField(max_length=40, blank=True)
    seller_number = models.CharField(max_length=40, blank=True)
    seller_email = models.EmailField(blank=True)
    seller_website_url = models.URLField(blank=True)
    seller_tiktok_url = models.URLField(blank=True)
    seller_viber_url = models.URLField(blank=True)
    seller_telegram_url = models.URLField(blank=True)
    seller_youtube_url = models.URLField(blank=True)
    seller_facebook_url = models.URLField(blank=True)
    seller_messenger_url = models.URLField(blank=True)
    seller_whatsapp_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Digital Booth: {self.user.username}"


class BoothLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='booth_likes')
    booth = models.ForeignKey(DigitalBoothProfile, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'booth')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} liked {self.booth.user.username}"


class Conversation(models.Model):
    user1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations_as_user1')
    user2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations_as_user2')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user1', 'user2')
        ordering = ['-updated_at']

    def get_other_user(self, current_user):
        return self.user2 if self.user1 == current_user else self.user1

    def last_message(self):
        return self.messages.order_by('-timestamp').first()

    def __str__(self):
        return f"Chat: {self.user1.username} & {self.user2.username}"


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        preview = self.text[:30] if self.text else '[Image]'
        return f"{self.sender.username}: {preview}"
