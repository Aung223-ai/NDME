from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
import logging
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User, Conversation, Message, DigitalBoothProfile, SiteContent, PlanSetting, BoothLike, ProductType, Product, ProductMedia
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Case, When, Value, IntegerField, Count
from django.utils import timezone
import calendar
import re
from urllib.parse import parse_qs, urlparse
from django.urls import reverse
from django.views.decorators.http import require_POST

# Custom User Creation Form needed for custom User model
from django import forms

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role') 

DEFAULT_SITE_CONTENT = {
    'about_us': 'NDME is a digital-first platform connecting solar brands, installers, EPC teams, and serious buyers.',
    'what_is_solar_expo': 'NDME is an online expo experience where exhibitors present products, services, and live updates in one mobile-first flow.',
    'why_choose_us': 'Fast lead generation, direct messaging, verified exhibitor visibility, and plan-based growth tools built for conversion.',
    'our_vision': 'To become Myanmar’s most trusted digital ecosystem for clean-energy business growth.',
    'our_mission': 'To help every solar business showcase better, sell faster, and support customers with confidence.',
    'get_in_touch': 'Contact us at support@ndme.com or +95 9 000 000 000.',
}

THEME_DEFAULTS = {
    'theme_black': '#111111',
    'theme_white': '#ffffff',
    'theme_surface': '#f5f0ff',
    'theme_primary': '#8f63f9',
    'theme_deep': '#6f3fe8',
    'theme_accent': '#b190ff',
    'site_bg_mode': 'color',
    'site_bg_color': '#f5f0ff',
}

DEFAULT_PLAN_SETTINGS = {
    'basic': {
        'display_name': 'Basic Booth',
        'price_label': '$99 / month',
        'duration_months': 1,
        'features': 'Digital Booth Page, Product/Service, Inquiry Form, Direct Message',
    },
    'standard': {
        'display_name': 'Standard Booth',
        'price_label': '$249 / quarter',
        'duration_months': 3,
        'features': 'Basic features + Video Upload (1) + Featured Listing',
    },
    'premium': {
        'display_name': 'Premium Booth',
        'price_label': '$449 / 6 months',
        'duration_months': 6,
        'features': 'Standard features + Video Upload (3) + Verified Badge + Analytics',
    },
    'platinum': {
        'display_name': 'Platinum Expo Partner',
        'price_label': '$799 / year',
        'duration_months': 12,
        'features': 'Premium features + Video Upload (10) + Top Sponsored + Account Manager',
    },
}

FIXED_PLAN_FEATURES = {
    'basic': [
        'Digital Booth Page',
        'Logo + Cover Image',
        'Company Info & Contact',
        'Product / Service (up to 5)',
        'Inquiry Form',
        'Leads Dashboard',
    ],
    'standard': [
        'All Basic features',
        'Product / Service (up to 15)',
        'Direct Chat',
        'Photo Gallery',
        'Featured Listing',
        'Video Introduction (1 video)',
    ],
    'premium': [
        'All Standard features',
        'Product / Service (up to 30)',
        'Video Upload (up to 3 videos)',
        'Verified Badge',
        'Analytics Dashboard',
        'Priority Featured Placement',
    ],
    'platinum': [
        'All Premium features',
        'Unlimited Products',
        'Video Upload (up to 10 videos)',
        'Top Sponsored Placement',
        'Custom Landing Page',
        'Advanced Analytics + Export',
        'Priority Lead Routing + Dedicated Support',
    ],
}

DEFAULT_BOOTH_VALUES = {
    'company_name': 'SunPower Solutions',
    'company_tagline': 'Empowering Myanmar with Tier-1 Solar Technology since 2015.',
    'about_company': 'We specialize in residential and commercial solar installations using top-tier monocrystalline panels and smart hybrid inverters.',
    'years_experience': '8+',
    'installs_count': '500+',
    'cities_count': '6',
    'certifications': 'ISO 9001\nTier 1 Installer\nGov Approved',
    'response_time_text': 'Responds in 1h',
    'rating_value': '4.9',
    'reviews_count': '128',
    'project_1_title': '12kW Hybrid System',
    'project_1_location': 'Mandalay Region',
    'product_1_name': '5kW Hybrid',
    'product_1_price': '$120',
    'product_2_name': '550W Mono',
    'product_2_price': '$140',
    'product_3_name': '10kWh LiFePO4',
    'product_3_price': '$980',
    'review_1_name': 'U Kyaw Soe',
    'review_1_text': 'Excellent service! The installation team was very professional and finished in 2 days.',
    'review_2_name': 'Daw May',
    'review_2_text': 'Very happy with the 5kW hybrid system. Saves me a lot on diesel costs.',
    'why_choose_items': '25-Year Performance Warranty\nCertified Specialist Installers\nLifetime After-Sales Support',
    'lead_form_title': 'Get a Free Solar Quote',
    'lead_form_subtitle': 'Fill out the form below and we will contact you within 1 hour.',
}

DEFAULT_PRODUCT_DETAIL_VALUES = {
    'product_detail_title': '450W Mono PERC Panel',
    'product_detail_price': '$120',
    'product_detail_price_unit': 'per unit',
    'product_detail_stock_label': 'In Stock',
    'product_detail_rating': '4.8',
    'product_detail_size': '2094 x 1038 mm',
    'product_detail_weight': '24.5 kg',
    'product_detail_description': 'High-efficiency monocrystalline module with advanced cell technology for residential and commercial rooftop systems.',
    'product_detail_note': 'Minimum order quantity is 5 units. Installation service available upon request.',
    'product_detail_color_1': '#a078f8',
    'product_detail_color_2': '#a078f8',
    'seller_company_name': 'SunPower Solutions',
    'seller_city': 'Yangon, Myanmar',
    'seller_address': 'No. 123, Pyay Road, Kamaryut Tsp',
    'seller_phone': '+95 9 123 456 789',
    'seller_email': 'sales@sunpower-mm.com',
    'seller_website_url': '',
    'seller_tiktok_url': '',
    'seller_viber_url': '',
    'seller_telegram_url': '',
    'seller_youtube_url': '',
    'seller_facebook_url': '',
    'seller_messenger_url': '',
    'seller_whatsapp_url': '',
}

SOLAR_PRODUCT_TYPE_DEFS = {
    'solar_panels': 'Solar Panels',
    'inverters': 'Inverters',
    'battery_storage': 'Battery Storage',
    'mounting_structures': 'Mounting Structures',
    'charge_controllers': 'Charge Controllers',
    'solar_lights': 'Solar Lighting',
    'solar_water_heaters': 'Solar Water Heaters',
    'solar_pumps': 'Solar Water Pumps',
    'ev_chargers': 'EV Chargers',
    'cables_connectors': 'Cables & Connectors',
    'protection_devices': 'Protection Devices',
    'monitoring_systems': 'Monitoring & IoT',
    'cleaning_maintenance': 'Cleaning & Maintenance',
    'tools_testing': 'Tools & Test Equipment',
    'offgrid_kits': 'Off-Grid Kits',
    'hybrid_systems': 'Hybrid Systems',
    'street_lights': 'Solar Street Lights',
    'accessories': 'Accessories',
    'installation_services': 'Installation Services',
    'other_solar_products': 'Other Solar Products',
}

_PRODUCT_TYPE_KEYWORDS = {
    'solar_panels': ['panel', 'mono', 'poly', 'pv module', 'solar module'],
    'inverters': ['inverter', 'microinverter', 'string inverter'],
    'battery_storage': ['battery', 'lifepo4', 'agm', 'storage'],
    'mounting_structures': ['mounting', 'rack', 'rail', 'clamp', 'structure'],
    'charge_controllers': ['charge controller', 'mppt', 'pwm'],
    'solar_lights': ['light', 'floodlight', 'lamp'],
    'solar_water_heaters': ['water heater', 'geyser', 'thermal'],
    'solar_pumps': ['pump', 'submersible'],
    'ev_chargers': ['ev charger', 'car charger'],
    'cables_connectors': ['cable', 'connector', 'mc4', 'wire'],
    'protection_devices': ['breaker', 'fuse', 'spd', 'protection'],
    'monitoring_systems': ['monitoring', 'iot', 'smart meter', 'logger'],
    'cleaning_maintenance': ['cleaning', 'maintenance', 'service kit'],
    'tools_testing': ['tester', 'multimeter', 'tool'],
    'offgrid_kits': ['off-grid', 'off grid', 'kit'],
    'hybrid_systems': ['hybrid'],
    'street_lights': ['street light'],
    'accessories': ['accessory', 'adapter', 'bracket'],
    'installation_services': ['installation', 'consultation', 'epc'],
}


def _get_product_types():
    # Seed defaults once only when there are no custom types yet.
    if not ProductType.objects.exists():
        for slug, name in SOLAR_PRODUCT_TYPE_DEFS.items():
            ProductType.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'is_active': True},
            )
    return ProductType.objects.filter(is_active=True).order_by('name')


def _get_site_content():
    content, _ = SiteContent.objects.get_or_create(id=1, defaults=DEFAULT_SITE_CONTENT)
    dirty = False
    for field, default in THEME_DEFAULTS.items():
        if not getattr(content, field, None):
            setattr(content, field, default)
            dirty = True
    if dirty:
        content.save()
    return content


def _sanitize_hex(value, fallback):
    raw = (value or '').strip().lower()
    if re.fullmatch(r'#[0-9a-f]{6}', raw):
        return raw
    return fallback


def _get_plan_settings():
    plans = {}
    for key, defaults in DEFAULT_PLAN_SETTINGS.items():
        plan, _ = PlanSetting.objects.get_or_create(plan_key=key, defaults=defaults)
        locked_name = defaults.get('display_name', plan.display_name)
        locked_features = '\n'.join(FIXED_PLAN_FEATURES.get(key, []))
        dirty = False
        if plan.display_name != locked_name:
            plan.display_name = locked_name
            dirty = True
        if plan.features != locked_features:
            plan.features = locked_features
            dirty = True
        if dirty:
            plan.save(update_fields=['display_name', 'features'])
        plans[key] = plan
    return plans


def _get_default_duration_months(level_key):
    if level_key == 'visitor':
        return None
    plan = _get_plan_settings().get(level_key)
    if plan:
        return plan.duration_months
    fallback = {'basic': 1, 'standard': 3, 'premium': 6, 'platinum': 12}
    return fallback.get(level_key)


def _add_months(base_date, months):
    if months is None:
        return None
    total = base_date.month - 1 + months
    year = base_date.year + total // 12
    month = total % 12 + 1
    day = min(base_date.day, calendar.monthrange(year, month)[1])
    return base_date.replace(year=year, month=month, day=day)


def _get_plan_jd(level_key):
    jd_map = {
        'basic': {
            'title': 'Basic Booth Operator',
            'points': [
                'Set up digital booth profile and company intro.',
                'Upload up to 5 products/services.',
                'Collect leads via inquiry form and manage booth basics.',
            ],
        },
        'standard': {
            'title': 'Standard Booth Growth Operator',
            'points': [
                'Manage up to 15 products/services.',
                'Use direct chat, photo gallery, and 1 promo video.',
                'Run featured listing and follow up on incoming leads.',
            ],
        },
        'premium': {
            'title': 'Premium Booth Marketing Operator',
            'points': [
                'Manage up to 30 products/services with priority featured placement.',
                'Upload up to 3 videos and show verified badge.',
                'Use analytics dashboard and homepage featured visibility.',
            ],
        },
        'platinum': {
            'title': 'Platinum Expo Partner',
            'points': [
                'Run unlimited products with top sponsored placement.',
                'Upload up to 10 videos with custom landing and advanced analytics.',
                'Work with dedicated account manager for campaigns and growth.',
            ],
        },
    }
    return jd_map.get(level_key, {'title': 'Visitor', 'points': ['Await admin plan approval to activate booth features.']})


def _get_public_booths():
    today = timezone.localdate()
    return DigitalBoothProfile.objects.select_related(
        'user', 'product_1_type', 'product_2_type', 'product_3_type'
    ).filter(
        user__role='visitor'
    ).exclude(
        user__account_level='visitor'
    ).filter(
        Q(user__level_expiry__isnull=True) | Q(user__level_expiry__gte=today)
    ).annotate(
        level_rank=Case(
            When(user__account_level='platinum', then=Value(4)),
            When(user__account_level='premium', then=Value(3)),
            When(user__account_level='standard', then=Value(2)),
            When(user__account_level='basic', then=Value(1)),
            default=Value(0),
            output_field=IntegerField(),
        )
    ).order_by('-level_rank', '-updated_at')


def _to_embed_video_url(raw_url):
    if not raw_url:
        return ''
    parsed = urlparse(raw_url.strip())
    host = (parsed.netloc or '').lower()
    if 'youtube.com' in host and '/embed/' in parsed.path:
        video_id = parsed.path.split('/embed/', 1)[1].split('/')[0]
        return f'https://www.youtube.com/embed/{video_id}' if video_id else ''
    if 'youtu.be' in host:
        video_id = parsed.path.strip('/').split('/')[0]
        return f'https://www.youtube.com/embed/{video_id}' if video_id else ''
    if 'youtube.com' in host:
        video_id = parse_qs(parsed.query).get('v', [''])[0]
        if video_id:
            return f'https://www.youtube.com/embed/{video_id}'
    return ''


def _normalize_video_link_input(raw_value):
    value = (raw_value or '').strip()
    if not value:
        return ''
    # Allow full iframe embed code input by extracting src URL.
    if '<iframe' in value.lower():
        match = re.search(r'src=["\']([^"\']+)["\']', value, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return value


def _resolve_product_image_url(booth, image_field_name):
    if not booth:
        return "data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='640' viewBox='0 0 640 640'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23A078F8'/%3E%3Cstop offset='100%25' stop-color='%238850F8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='640' height='640' rx='48' fill='url(%23g)'/%3E%3Cg fill='none' stroke='%23ffffff' stroke-width='18' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M180 390h280'/%3E%3Cpath d='M220 320l100-170 100 170'/%3E%3Cpath d='M290 262h60'/%3E%3C/g%3E%3C/svg%3E"
    image = getattr(booth, image_field_name, None)
    if image:
        return image.url
    fallback_fields = [
        'product_1_image', 'product_2_image', 'product_3_image',
        'product_detail_hero', 'project_1_image', 'homepage_banner',
        'video_thumbnail', 'company_logo'
    ]
    for field_name in fallback_fields:
        value = getattr(booth, field_name, None)
        if value:
            return value.url
    # Local-safe inline fallback so cards always show an image.
    return "data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='640' viewBox='0 0 640 640'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23A078F8'/%3E%3Cstop offset='100%25' stop-color='%238850F8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='640' height='640' rx='48' fill='url(%23g)'/%3E%3Cg fill='none' stroke='%23ffffff' stroke-width='18' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M180 390h280'/%3E%3Cpath d='M220 320l100-170 100 170'/%3E%3Cpath d='M290 262h60'/%3E%3C/g%3E%3C/svg%3E"


def _detect_product_type_key(product_name, company_service):
    # Prefer product name classification first; service text is only fallback.
    name_text = (product_name or '').lower()
    service_text = (company_service or '').lower()
    for type_key, keywords in _PRODUCT_TYPE_KEYWORDS.items():
        if any(keyword in name_text for keyword in keywords):
            return type_key
    for type_key, keywords in _PRODUCT_TYPE_KEYWORDS.items():
        if any(keyword in service_text for keyword in keywords):
            return type_key
    return 'other_solar_products'


def _deny_feature_access(request, minimum_level, *, json_mode=False):
    level_names = {
        'basic': 'Basic Booth',
        'standard': 'Standard Booth',
        'premium': 'Premium Booth',
        'platinum': 'Platinum Expo Partner',
    }
    label = level_names.get(minimum_level, minimum_level.title())
    message = f"This feature requires an active {label} plan approved by admin."
    if json_mode:
        return JsonResponse({'error': message}, status=403)
    messages.error(request, message)
    return redirect('profile')

@login_required
def meet(request):
    """Conversation list page — shows existing chats with search bar."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic')
    request.session['chat_last_seen_at'] = timezone.now().isoformat()
    user = request.user
    conversations = Conversation.objects.filter(
        Q(user1=user) | Q(user2=user)
    ).order_by('-updated_at')
    
    conv_data = []
    for conv in conversations:
        other = conv.get_other_user(user)
        last_msg = conv.last_message()
        last_text = ''
        if last_msg:
            if last_msg.text:
                last_text = last_msg.text[:50] + ('...' if len(last_msg.text) > 50 else '')
            else:
                last_text = '📷 Image'
        conv_data.append({
            'conversation': conv,
            'other_user': other,
            'last_message': last_text,
            'last_time': last_msg.timestamp if last_msg else conv.created_at,
        })
    
    liked_companies = BoothLike.objects.filter(user=user).select_related('booth__user')[:50]
    liked_booth_user_ids = [like.booth.user_id for like in liked_companies if like.booth_id]
    liked_products = []
    if liked_booth_user_ids:
        liked_products_qs = Product.objects.filter(
            user_id__in=liked_booth_user_ids,
            is_active=True,
        ).select_related('user', 'product_type').prefetch_related('media').order_by('-id')[:60]
        for product_item in liked_products_qs:
            image_url = ''
            for media in product_item.media.all():
                if media.media_type != 'image':
                    continue
                if media.file:
                    image_url = media.file.url
                    break
                if media.url:
                    image_url = media.url
                    break
            booth = next((l.booth for l in liked_companies if l.booth and l.booth.user_id == product_item.user_id), None)
            image_url = image_url or _resolve_product_image_url(booth, 'product_detail_hero')
            liked_products.append({
                'id': product_item.id,
                'name': product_item.name,
                'price': product_item.price or '$--',
                'company': (booth.company_name if booth else '') or product_item.user.username,
                'image_url': image_url,
                'type_name': product_item.product_type.name if product_item.product_type else 'General',
            })

    return render(request, 'core/meet.html', {
        'conversations': conv_data,
        'liked_companies': liked_companies,
        'liked_products': liked_products,
    })

@login_required
def start_conversation(request, user_id):
    """Create or get existing conversation, redirect to chat room."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic')
    other_user = get_object_or_404(User, id=user_id)
    
    # Find existing conversation
    conv = Conversation.objects.filter(
        (Q(user1=request.user) & Q(user2=other_user)) |
        (Q(user1=other_user) & Q(user2=request.user))
    ).first()
    
    if not conv:
        conv = Conversation.objects.create(user1=request.user, user2=other_user)
    
    return redirect('chat_room', conv_id=conv.id)


@require_POST
@login_required
def send_admin_message(request):
    text = request.POST.get('text', '').strip()
    if not text:
        return JsonResponse({'error': 'Message is required'}, status=400)
    if len(text) > 1000:
        return JsonResponse({'error': 'Message is too long (max 1000 characters)'}, status=400)

    now_ts = timezone.now().timestamp()
    last_sent_ts = float(request.session.get('admin_msg_last_sent', 0))
    if now_ts - last_sent_ts < 2:
        return JsonResponse({'error': 'Please wait a moment before sending another message'}, status=429)

    admin_user = User.objects.filter(role='admin', is_active=True).exclude(id=request.user.id).first()
    if not admin_user:
        return JsonResponse({'error': 'Admin is not available right now'}, status=404)

    conv = Conversation.objects.filter(
        (Q(user1=request.user) & Q(user2=admin_user)) |
        (Q(user1=admin_user) & Q(user2=request.user))
    ).first()

    if not conv:
        conv = Conversation.objects.create(user1=request.user, user2=admin_user)

    Message.objects.create(conversation=conv, sender=request.user, text=text)
    conv.updated_at = timezone.now()
    conv.save(update_fields=['updated_at'])
    request.session['admin_msg_last_sent'] = now_ts
    return JsonResponse({'success': True, 'conversation_id': conv.id})

@login_required
def chat_room(request, conv_id):
    """Chat room page — shows message history."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic')
    request.session['chat_last_seen_at'] = timezone.now().isoformat()
    conv = get_object_or_404(Conversation, id=conv_id)
    
    # Verify user is part of this conversation
    if request.user != conv.user1 and request.user != conv.user2:
        return redirect('chat_list')
    
    other_user = conv.get_other_user(request.user)
    chat_messages = conv.messages.all().order_by('timestamp')
    
    return render(request, 'core/chat.html', {
        'conversation': conv,
        'other_user': other_user,
        'chat_messages': chat_messages,
    })

@require_POST
@login_required
def send_message(request):
    """AJAX POST — send text message."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic', json_mode=True)
    conv_id = request.POST.get('conversation_id')
    text = request.POST.get('text', '').strip()
    
    if not conv_id or not text:
        return JsonResponse({'error': 'Missing data'}, status=400)
    
    conv = get_object_or_404(Conversation, id=conv_id)
    
    if request.user != conv.user1 and request.user != conv.user2:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        text=text,
    )
    conv.updated_at = timezone.now()
    conv.save()
    
    return JsonResponse({
        'id': msg.id,
        'text': msg.text,
        'sender': msg.sender.username,
        'sender_id': msg.sender.id,
        'timestamp': msg.timestamp.strftime('%H:%M'),
        'is_mine': True,
    })

@require_POST
@login_required
def send_image(request):
    """AJAX POST — send image message."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic', json_mode=True)
    conv_id = request.POST.get('conversation_id')
    image = request.FILES.get('image')
    
    if not conv_id or not image:
        return JsonResponse({'error': 'Missing data'}, status=400)
    
    conv = get_object_or_404(Conversation, id=conv_id)
    
    if request.user != conv.user1 and request.user != conv.user2:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        image=image,
    )
    conv.updated_at = timezone.now()
    conv.save()
    
    return JsonResponse({
        'id': msg.id,
        'image_url': msg.image.url,
        'sender': msg.sender.username,
        'sender_id': msg.sender.id,
        'timestamp': msg.timestamp.strftime('%H:%M'),
        'is_mine': True,
    })

@login_required
def get_new_messages(request, conv_id):
    """AJAX GET — poll for new messages after a given message ID."""
    if not request.user.can_access_meet():
        return _deny_feature_access(request, 'basic', json_mode=True)
    conv = get_object_or_404(Conversation, id=conv_id)
    
    if request.user != conv.user1 and request.user != conv.user2:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    after_id = request.GET.get('after', 0)
    
    new_msgs = conv.messages.filter(id__gt=after_id).order_by('timestamp')
    
    data = []
    for msg in new_msgs:
        item = {
            'id': msg.id,
            'sender': msg.sender.username,
            'sender_id': msg.sender.id,
            'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_mine': msg.sender == request.user,
        }
        if msg.text:
            item['text'] = msg.text
        if msg.image:
            item['image_url'] = msg.image.url
        data.append(item)
    
    return JsonResponse({'messages': data})


@require_POST
@login_required
def toggle_booth_like(request):
    booth_id = request.POST.get('booth_id')
    booth = get_object_or_404(DigitalBoothProfile, id=booth_id)
    like, created = BoothLike.objects.get_or_create(user=request.user, booth=booth)
    if created:
        liked = True
    else:
        like.delete()
        liked = False
    return JsonResponse({'success': True, 'liked': liked})


@login_required
def profile_view(request):
    """User profile page."""
    context = {}
    if request.user.role != 'admin' and request.user.can_access_dashboard():
        booth = DigitalBoothProfile.objects.filter(user=request.user).first()
        plan_jd = _get_plan_jd(request.user.account_level)
        feature_access = {
            'meet': request.user.can_access_meet(),
            'expo_detail': request.user.can_access_exhibitor_features(),
            'product_detail': request.user.can_access_product_features(),
            'digital_booth_form': request.user.has_plan_level('basic'),
            'product_service_form': request.user.has_plan_level('basic'),
            'inquiry_form': request.user.has_plan_level('basic'),
            'direct_message': request.user.can_access_meet(),
            'photo_gallery': request.user.can_use_gallery(),
            'featured_listing': request.user.can_use_featured_listing(),
            'featured_priority': request.user.can_use_featured_placement_priority(),
            'featured_top_sponsored': request.user.can_use_featured_placement_top(),
            'video_form': request.user.can_use_video_introduction(),
            'video_upload_limit': request.user.video_upload_limit(),
            'analytics_dashboard': request.user.can_access_analytics_dashboard(),
            'verified_badge': request.user.can_show_verified_badge(),
            'homepage_banner': request.user.can_use_homepage_banner(),
            'custom_landing_page': request.user.can_use_custom_landing_page(),
            'priority_lead_notification': request.user.can_use_priority_lead_notification(),
            'account_manager': request.user.has_account_manager(),
        }
        context.update({
            'show_paid_dashboard_data': True,
            'plan_name': request.user.get_level_name(),
            'plan_icon': request.user.get_level_icon(),
            'plan_expiry': request.user.level_expiry,
            'plan_jd_title': plan_jd['title'],
            'plan_jd_points': plan_jd['points'],
            'digital_booth': booth,
            'feature_access': feature_access,
        })
    return render(request, 'core/profile.html', context)

@login_required
def dashboard_view(request, section='overview'):
    """Dashboard page for admin and approved plans."""
    if not request.user.can_access_dashboard():
        return _deny_feature_access(request, 'basic')

    if request.user.role == 'admin' and request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_site_content':
            content = _get_site_content()
            content.about_us = request.POST.get('about_us', '').strip()
            content.what_is_solar_expo = request.POST.get('what_is_solar_expo', '').strip()
            content.why_choose_us = request.POST.get('why_choose_us', '').strip()
            content.our_vision = request.POST.get('our_vision', '').strip()
            content.our_mission = request.POST.get('our_mission', '').strip()
            content.get_in_touch = request.POST.get('get_in_touch', '').strip()
            if request.FILES.get('about_us_image'):
                content.about_us_image = request.FILES['about_us_image']
            if request.FILES.get('what_is_solar_expo_image'):
                content.what_is_solar_expo_image = request.FILES['what_is_solar_expo_image']
            if request.FILES.get('why_choose_us_image'):
                content.why_choose_us_image = request.FILES['why_choose_us_image']
            if request.FILES.get('our_plans_image'):
                content.our_plans_image = request.FILES['our_plans_image']
            content.save()
            messages.success(request, 'About page content updated.')
            return redirect('dashboard')

        if action == 'update_plans':
            for key in DEFAULT_PLAN_SETTINGS.keys():
                plan, _ = PlanSetting.objects.get_or_create(plan_key=key, defaults=DEFAULT_PLAN_SETTINGS[key])
                plan.display_name = DEFAULT_PLAN_SETTINGS[key]['display_name']
                plan.price_label = request.POST.get(f'plan_price_{key}', plan.price_label).strip()[:50]
                duration_raw = request.POST.get(f'plan_duration_{key}', str(plan.duration_months)).strip()
                try:
                    plan.duration_months = max(1, int(duration_raw))
                except ValueError:
                    pass
                plan.features = '\n'.join(FIXED_PLAN_FEATURES.get(key, []))
                plan.save()
            messages.success(request, 'Plan settings updated.')
            return redirect('dashboard')

        if action == 'create_product_type':
            type_name = request.POST.get('product_type_name', '').strip()
            type_slug = request.POST.get('product_type_slug', '').strip().lower()
            if not type_name:
                messages.error(request, 'Product type name is required.')
                return redirect('dashboard')
            if not type_slug:
                type_slug = re.sub(r'[^a-z0-9]+', '-', type_name.lower()).strip('-')
            if not type_slug:
                messages.error(request, 'Invalid product type slug.')
                return redirect('dashboard')
            by_name = ProductType.objects.filter(name=type_name[:80]).first()
            if by_name and by_name.slug != type_slug:
                messages.error(request, f'Product type name "{type_name}" already exists with slug "{by_name.slug}".')
                return redirect('dashboard')
            product_type, created = ProductType.objects.get_or_create(
                slug=type_slug,
                defaults={'name': type_name[:80], 'is_active': True},
            )
            product_type.name = type_name[:80]
            product_type.is_active = True
            product_type.save(update_fields=['name', 'is_active'])
            if created:
                messages.success(request, f'Product type "{product_type.name}" created.')
            else:
                messages.success(request, f'Product type "{product_type.name}" updated.')
            return redirect('dashboard')

        if action == 'rename_product_type':
            type_id = request.POST.get('product_type_id', '').strip()
            type_name = request.POST.get('product_type_name', '').strip()
            type_slug = request.POST.get('product_type_slug', '').strip().lower()
            product_type = ProductType.objects.filter(id=type_id).first()
            if not product_type:
                messages.error(request, 'Product type not found.')
                return redirect('dashboard')
            if not type_name:
                messages.error(request, 'Product type name is required.')
                return redirect('dashboard')
            if not type_slug:
                type_slug = re.sub(r'[^a-z0-9]+', '-', type_name.lower()).strip('-')
            if not type_slug:
                messages.error(request, 'Invalid product type slug.')
                return redirect('dashboard')
            if ProductType.objects.exclude(id=product_type.id).filter(name=type_name[:80]).exists():
                messages.error(request, f'Product type name "{type_name}" already exists.')
                return redirect('dashboard')
            if ProductType.objects.exclude(id=product_type.id).filter(slug=type_slug).exists():
                messages.error(request, f'Product type slug "{type_slug}" already exists.')
                return redirect('dashboard')
            product_type.name = type_name[:80]
            product_type.slug = type_slug
            product_type.save(update_fields=['name', 'slug'])
            messages.success(request, f'Product type "{product_type.name}" renamed.')
            return redirect('dashboard')

        if action == 'toggle_product_type':
            type_id = request.POST.get('product_type_id', '').strip()
            product_type = ProductType.objects.filter(id=type_id).first()
            if not product_type:
                messages.error(request, 'Product type not found.')
                return redirect('dashboard')
            product_type.is_active = not product_type.is_active
            product_type.save(update_fields=['is_active'])
            status = 'active' if product_type.is_active else 'inactive'
            messages.success(request, f'Product type "{product_type.name}" is now {status}.')
            return redirect('dashboard')

        if action == 'delete_product_type':
            type_id = request.POST.get('product_type_id', '').strip()
            product_type = ProductType.objects.filter(id=type_id).first()
            if not product_type:
                messages.error(request, 'Product type not found.')
                return redirect('dashboard')
            name = product_type.name
            product_type.delete()
            messages.success(request, f'Product type "{name}" deleted.')
            return redirect('dashboard')

    if request.user.role != 'admin':
        booth, _ = DigitalBoothProfile.objects.get_or_create(user=request.user)
        plan_jd = _get_plan_jd(request.user.account_level)
        return render(request, 'core/dashboard.html', {
            'is_admin_dashboard': False,
            'plan_name': request.user.get_level_name(),
            'plan_icon': request.user.get_level_icon(),
            'plan_expiry': request.user.level_expiry,
            'plan_jd_title': plan_jd['title'],
            'plan_jd_points': plan_jd['points'],
            'digital_booth': booth,
            'admin_section': None,
            'feature_access': {
                'meet': request.user.can_access_meet(),
                'expo_detail': request.user.can_access_exhibitor_features(),
                'product_detail': request.user.can_access_product_features(),
                'digital_booth_form': request.user.has_plan_level('basic'),
                'product_service_form': request.user.has_plan_level('basic'),
                'inquiry_form': request.user.has_plan_level('basic'),
                'direct_message': request.user.can_access_meet(),
                'photo_gallery': request.user.can_use_gallery(),
                'featured_listing': request.user.can_use_featured_listing(),
                'featured_priority': request.user.can_use_featured_placement_priority(),
                'featured_top_sponsored': request.user.can_use_featured_placement_top(),
                'video_form': request.user.can_use_video_introduction(),
                'video_upload_limit': request.user.video_upload_limit(),
                'analytics_dashboard': request.user.can_access_analytics_dashboard(),
                'verified_badge': request.user.can_show_verified_badge(),
                'homepage_banner': request.user.can_use_homepage_banner(),
                'custom_landing_page': request.user.can_use_custom_landing_page(),
                'priority_lead_notification': request.user.can_use_priority_lead_notification(),
                'account_manager': request.user.has_account_manager(),
            },
        })

    total_users = User.objects.count()
    total_visitors = User.objects.filter(role='visitor').count()
    total_conversations = Conversation.objects.count()
    total_messages = Message.objects.count()
    recent_users = User.objects.order_by('-date_joined')[:5]
    # Level stats
    level_stats = {
        'basic': User.objects.filter(account_level='basic').count(),
        'standard': User.objects.filter(account_level='standard').count(),
        'premium': User.objects.filter(account_level='premium').count(),
        'platinum': User.objects.filter(account_level='platinum').count(),
    }
    admin_products = []
    if section == 'products':
        admin_products = Product.objects.filter(
            user__role='visitor'
        ).exclude(
            user__account_level='visitor'
        ).select_related('user', 'product_type').annotate(
            image_count=Count('media', filter=Q(media__media_type='image')),
            video_count=Count('media', filter=Q(media__media_type='video')),
        ).order_by('-id')

    return render(request, 'core/dashboard.html', {
        'is_admin_dashboard': True,
        'admin_section': section,
        'site_content': _get_site_content(),
        'plan_settings': _get_plan_settings(),
        'product_types': _get_product_types(),
        'all_product_types': ProductType.objects.all().order_by('-is_active', 'name'),
        'admin_products': admin_products,
        'total_users': total_users,
        'total_visitors': total_visitors,
        'total_conversations': total_conversations,
        'total_messages': total_messages,
        'recent_users': recent_users,
        'level_stats': level_stats,
    })


@login_required
def dashboard_overview(request):
    return dashboard_view(request, section='overview')


@login_required
def dashboard_branding(request):
    return dashboard_view(request, section='branding')


@login_required
def dashboard_plans(request):
    return dashboard_view(request, section='plans')


@login_required
def dashboard_products(request):
    return dashboard_view(request, section='products')


@login_required
def dashboard_products_manage(request):
    if not request.user.can_access_product_features():
        return _deny_feature_access(request, 'basic')
    if request.user.role == 'admin':
        return redirect('dashboard_products')

    booth = DigitalBoothProfile.objects.filter(user=request.user).first()
    products_qs = Product.objects.filter(user=request.user).select_related('product_type').annotate(
        image_count=Count('media', filter=Q(media__media_type='image')),
        video_count=Count('media', filter=Q(media__media_type='video')),
    ).order_by('-id')
    product_limit = request.user.product_limit()
    image_limit = request.user.product_image_limit()
    video_limit = request.user.product_video_limit()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'delete_product':
            product_id = request.POST.get('product_id')
            Product.objects.filter(id=product_id, user=request.user).delete()
            messages.success(request, 'Product deleted.')
            return redirect('dashboard_products_manage')

        if action == 'toggle_active':
            product_id = request.POST.get('product_id')
            product = Product.objects.filter(id=product_id, user=request.user).first()
            if product:
                product.is_active = not product.is_active
                product.save(update_fields=['is_active'])
                status_label = 'active' if product.is_active else 'inactive'
                messages.success(request, f'Product set to {status_label}.')
            return redirect('dashboard_products_manage')

        if action == 'update_product':
            product_id = request.POST.get('product_id')
            product = Product.objects.filter(id=product_id, user=request.user).first()
            if not product:
                messages.error(request, 'Product not found.')
                return redirect('dashboard_products_manage')

            name = request.POST.get('product_name', '').strip()
            price = request.POST.get('product_price', '').strip()
            description = request.POST.get('product_description', '').strip()
            warranty_time = request.POST.get('warranty_time', '').strip()
            warranty_how = request.POST.get('warranty_how', '').strip()
            made_in = request.POST.get('made_in', '').strip()
            key_attributes = request.POST.get('key_attributes', '').strip()
            reviews = request.POST.get('reviews', '').strip()
            product_information = request.POST.get('product_information', '').strip()
            type_id = request.POST.get('product_type')
            if not name:
                messages.error(request, 'Product name is required.')
                return redirect('dashboard_products_manage')
            if not type_id:
                messages.error(request, 'Product type is required.')
                return redirect('dashboard_products_manage')
            if not warranty_time or not warranty_how or not made_in or not key_attributes or not reviews or not product_information:
                messages.error(request, 'Please fill in warranty, made in, key attributes, reviews, and product information.')
                return redirect('dashboard_products_manage')
            ptype = ProductType.objects.filter(id=type_id, is_active=True).first()
            product.name = name[:120]
            product.price = price[:40]
            product.description = description
            product.product_type = ptype
            product.warranty_time = warranty_time[:80]
            product.warranty_how = warranty_how
            product.made_in = made_in[:80]
            product.key_attributes = key_attributes
            product.reviews = reviews
            product.product_information = product_information

            if request.POST.get('clear_media') == '1':
                ProductMedia.objects.filter(product=product).delete()

            images = request.FILES.getlist('product_images')
            video_files = request.FILES.getlist('product_video_files')
            video_links_raw = request.POST.get('product_video_links', '')
            video_links = [l.strip() for l in video_links_raw.splitlines() if l.strip()]

            current_image_count = ProductMedia.objects.filter(product=product, media_type='image').count()
            current_video_count = ProductMedia.objects.filter(product=product, media_type='video').count()
            new_image_count = len(images)
            new_video_count = len(video_files) + len(video_links)

            if image_limit is not None and (current_image_count + new_image_count) > image_limit:
                messages.error(request, f'Image limit per product is {image_limit}.')
            else:
                for idx, img in enumerate(images):
                    ProductMedia.objects.create(
                        product=product,
                        media_type='image',
                        source='file',
                        file=img,
                        sort_order=current_image_count + idx,
                    )

            if video_limit is not None and (current_video_count + new_video_count) > video_limit:
                messages.error(request, f'Video limit per product is {video_limit}.')
            else:
                order = current_video_count
                for vf in video_files:
                    ProductMedia.objects.create(
                        product=product,
                        media_type='video',
                        source='file',
                        file=vf,
                        sort_order=order,
                    )
                    order += 1
                for link in video_links:
                    ProductMedia.objects.create(
                        product=product,
                        media_type='video',
                        source='link',
                        url=link,
                        sort_order=order,
                    )
                    order += 1

            product.save()
            messages.success(request, 'Product updated.')
            return redirect('dashboard_products_manage')

        if action == 'create_product':
            if product_limit is not None and products_qs.count() >= product_limit:
                messages.error(request, 'Product limit reached for your plan.')
                return redirect('dashboard_products_manage')

            name = request.POST.get('product_name', '').strip()
            price = request.POST.get('product_price', '').strip()
            description = request.POST.get('product_description', '').strip()
            warranty_time = request.POST.get('warranty_time', '').strip()
            warranty_how = request.POST.get('warranty_how', '').strip()
            made_in = request.POST.get('made_in', '').strip()
            key_attributes = request.POST.get('key_attributes', '').strip()
            reviews = request.POST.get('reviews', '').strip()
            product_information = request.POST.get('product_information', '').strip()
            type_id = request.POST.get('product_type')
            if not name:
                messages.error(request, 'Product name is required.')
                return redirect('dashboard_products_manage')
            if not type_id:
                messages.error(request, 'Product type is required.')
                return redirect('dashboard_products_manage')
            if not warranty_time or not warranty_how or not made_in or not key_attributes or not reviews or not product_information:
                messages.error(request, 'Please fill in warranty, made in, key attributes, reviews, and product information.')
                return redirect('dashboard_products_manage')

            ptype = ProductType.objects.filter(id=type_id, is_active=True).first()
            product = Product.objects.create(
                user=request.user,
                booth=booth,
                product_type=ptype,
                name=name[:120],
                price=price[:40],
                description=description,
                warranty_time=warranty_time[:80],
                warranty_how=warranty_how,
                made_in=made_in[:80],
                key_attributes=key_attributes,
                reviews=reviews,
                product_information=product_information,
            )

            images = request.FILES.getlist('product_images')
            video_files = request.FILES.getlist('product_video_files')
            video_links_raw = request.POST.get('product_video_links', '')
            video_links = [l.strip() for l in video_links_raw.splitlines() if l.strip()]

            if image_limit is not None and len(images) > image_limit:
                messages.error(request, f'Image limit per product is {image_limit}.')
            else:
                for idx, img in enumerate(images):
                    ProductMedia.objects.create(
                        product=product,
                        media_type='image',
                        source='file',
                        file=img,
                        sort_order=idx,
                    )

            total_videos = len(video_files) + len(video_links)
            if video_limit is not None and total_videos > video_limit:
                messages.error(request, f'Video limit per product is {video_limit}.')
            else:
                order = 0
                for vf in video_files:
                    ProductMedia.objects.create(
                        product=product,
                        media_type='video',
                        source='file',
                        file=vf,
                        sort_order=order,
                    )
                    order += 1
                for link in video_links:
                    ProductMedia.objects.create(
                        product=product,
                        media_type='video',
                        source='link',
                        url=link,
                        sort_order=order,
                    )
                    order += 1

            messages.success(request, 'Congratulations! Your product was created successfully.')
            return redirect('dashboard_products_manage')

    return render(request, 'core/manage_products.html', {
        'booth': booth,
        'products': products_qs,
        'product_types': _get_product_types(),
        'product_limit': product_limit,
        'image_limit': image_limit,
        'video_limit': video_limit,
    })


@login_required
def digital_booth_view(request):
    if not request.user.can_access_dashboard():
        return _deny_feature_access(request, 'basic')

    if request.user.role == 'admin':
        messages.info(request, "Digital Booth form is for plan users.")
        return redirect('dashboard')

    booth, _ = DigitalBoothProfile.objects.get_or_create(user=request.user)
    for field, default_value in DEFAULT_BOOTH_VALUES.items():
        if not getattr(booth, field):
            setattr(booth, field, default_value)

    def _split_phone_numbers(raw_value):
        normalized = (raw_value or '').replace('\r', '\n')
        normalized = normalized.replace(',', '\n').replace(';', '\n')
        items = [item.strip() for item in normalized.split('\n') if item.strip()]
        return items[:5]

    if request.method == 'POST':
        submit_action = request.POST.get('submit_action', '').strip()
        booth.company_name = request.POST.get('company_name', '').strip()
        booth.company_tagline = request.POST.get('company_tagline', '').strip()
        logo_ratio = request.POST.get('company_logo_ratio', 'r1_1').strip()
        valid_logo_ratios = {'r1_1', 'r1_2', 'r1_3', 'r1_4', 'r1_5'}
        booth.company_logo_ratio = logo_ratio if logo_ratio in valid_logo_ratios else 'r1_1'
        booth.product_service = request.POST.get('product_service', '').strip()
        booth.about_company = request.POST.get('about_company', '').strip()
        booth.years_experience = request.POST.get('years_experience', '').strip()
        booth.installs_count = request.POST.get('installs_count', '').strip()
        booth.cities_count = request.POST.get('cities_count', '').strip()
        booth.certifications = request.POST.get('certifications', '').strip()
        booth.response_time_text = request.POST.get('response_time_text', '').strip()
        booth.rating_value = request.POST.get('rating_value', '').strip()
        booth.reviews_count = request.POST.get('reviews_count', '').strip()
        booth.inquiry_form_enabled = bool(request.POST.get('inquiry_form_enabled'))
        booth.direct_message_enabled = request.user.can_access_meet() and bool(request.POST.get('direct_message_enabled'))
        video_limit = request.user.video_upload_limit()
        valid_sources = {'link', 'file'}

        def field_name(base, idx):
            return base if idx == 1 else f"{base}_{idx}"

        srcs = []
        videos = []
        files = []
        for i in range(1, 11):
            src = request.POST.get(field_name('promo_video_source', i), 'link')
            src = src if src in valid_sources else 'link'
            url_raw = request.POST.get(field_name('promo_video_url', i), '')
            url = _normalize_video_link_input(url_raw)
            file_obj = request.FILES.get(field_name('promo_video_file', i))
            srcs.append(src)
            videos.append(url)
            files.append(file_obj)

        def set_video_slot(idx, src, url, file_obj):
            setattr(booth, field_name('promo_video_source', idx), src)
            if src == 'file':
                if file_obj:
                    setattr(booth, field_name('promo_video_file', idx), file_obj)
                setattr(booth, field_name('promo_video_url', idx), '')
            else:
                setattr(booth, field_name('promo_video_url', idx), url)
                setattr(booth, field_name('promo_video_file', idx), None)

        def clear_video_slot(idx):
            setattr(booth, field_name('promo_video_source', idx), 'link')
            setattr(booth, field_name('promo_video_url', idx), '')
            setattr(booth, field_name('promo_video_file', idx), None)

        if video_limit <= 0:
            if any(videos) or any(files):
                messages.error(request, "Video upload is not available for Basic plan.")
            for i in range(1, 11):
                clear_video_slot(i)
        else:
            for i in range(1, 11):
                if i <= video_limit:
                    set_video_slot(i, srcs[i - 1], videos[i - 1], files[i - 1])
                else:
                    clear_video_slot(i)

            extra_used = any(
                (videos[i] or files[i]) for i in range(video_limit, 10)
            )
            if extra_used:
                limit_label = {1: 'Standard', 3: 'Premium', 10: 'Platinum'}.get(video_limit, 'Your')
                messages.error(request, f"{limit_label} plan allows only {video_limit} video{'s' if video_limit != 1 else ''}.")
        booth.project_1_title = request.POST.get('project_1_title', '').strip()
        booth.project_1_location = request.POST.get('project_1_location', '').strip()
        booth.review_1_name = request.POST.get('review_1_name', '').strip()
        booth.review_1_text = request.POST.get('review_1_text', '').strip()
        booth.review_2_name = request.POST.get('review_2_name', '').strip()
        booth.review_2_text = request.POST.get('review_2_text', '').strip()
        booth.why_choose_items = request.POST.get('why_choose_items', '').strip()
        booth.lead_form_title = request.POST.get('lead_form_title', '').strip()
        booth.lead_form_subtitle = request.POST.get('lead_form_subtitle', '').strip()
        booth.seller_address = request.POST.get('seller_address', '').strip()
        phone_inputs = []
        for idx in range(1, 6):
            value = request.POST.get(f'seller_phone_{idx}', '').strip()
            if value:
                phone_inputs.append(value)
        if not phone_inputs:
            fallback_phone = request.POST.get('seller_phone', '').strip()
            phone_inputs = _split_phone_numbers(fallback_phone)
        booth.seller_phone = '\n'.join(phone_inputs[:5])
        booth.seller_email = request.POST.get('seller_email', '').strip()
        booth.seller_website_url = request.POST.get('seller_website_url', '').strip()
        booth.seller_tiktok_url = request.POST.get('seller_tiktok_url', '').strip()
        booth.seller_viber_url = request.POST.get('seller_viber_url', '').strip()
        booth.seller_telegram_url = request.POST.get('seller_telegram_url', '').strip()
        booth.seller_youtube_url = request.POST.get('seller_youtube_url', '').strip()
        booth.seller_facebook_url = request.POST.get('seller_facebook_url', '').strip()
        booth.seller_messenger_url = request.POST.get('seller_messenger_url', '').strip()
        booth.seller_whatsapp_url = request.POST.get('seller_whatsapp_url', '').strip()

        requested_featured = request.POST.get('featured_placement', 'none')
        if requested_featured == 'top_sponsored' and not request.user.can_use_featured_placement_top():
            messages.error(request, "Top Sponsored is only available for Platinum plan.")
            requested_featured = 'priority' if request.user.can_use_featured_placement_priority() else 'none'
        elif requested_featured == 'priority' and not request.user.can_use_featured_placement_priority():
            messages.error(request, "Priority placement requires Premium or higher plan.")
            requested_featured = 'none'

        booth.featured_placement = requested_featured

        if request.FILES.get('company_logo'):
            booth.company_logo = request.FILES['company_logo']
        if request.user.video_upload_limit() > 0 and request.FILES.get('video_thumbnail'):
            booth.video_thumbnail = request.FILES['video_thumbnail']
        if request.FILES.get('project_1_image'):
            booth.project_1_image = request.FILES['project_1_image']
        if request.FILES.get('project_2_image'):
            booth.project_2_image = request.FILES['project_2_image']
        if request.FILES.get('project_3_image'):
            booth.project_3_image = request.FILES['project_3_image']
        if request.FILES.get('homepage_banner'):
            booth.homepage_banner = request.FILES['homepage_banner']

        if request.user.has_plan_level('basic'):
            missing = []
            if not booth.company_logo:
                missing.append("Company Logo")
            if not booth.homepage_banner:
                missing.append("Cover Photo")
            if missing:
                messages.error(request, f"Required for paid plans: {', '.join(missing)}.")
                return redirect('dashboard_booth')

        booth.save()
        messages.success(request, "Digital Booth settings saved.")
        if submit_action == 'save_and_visit':
            return redirect('exhibitor_detail', user_id=request.user.id)
        return redirect('dashboard_booth')

    phone_slots = _split_phone_numbers(booth.seller_phone)
    while len(phone_slots) < 5:
        phone_slots.append('')

    focus = (request.GET.get('focus') or '').strip().lower()
    if focus not in {'booth', 'video'}:
        focus = ''

    return render(request, 'core/digital_booth.html', {
        'booth': booth,
        'seller_phone_slots': phone_slots,
        'focus_mode': focus,
        'plan_name': request.user.get_level_name(),
        'feature_access': {
            'direct_message': request.user.can_access_meet(),
            'featured_listing': request.user.can_use_featured_listing(),
            'featured_priority': request.user.can_use_featured_placement_priority(),
            'featured_top_sponsored': request.user.can_use_featured_placement_top(),
            'video_form': request.user.can_use_video_introduction(),
            'video_upload_limit': request.user.video_upload_limit(),
            'homepage_banner': request.user.can_use_homepage_banner(),
            'analytics_dashboard': request.user.can_access_analytics_dashboard(),
            'verified_badge': request.user.can_show_verified_badge(),
            'photo_gallery': request.user.can_use_gallery(),
            'custom_landing_page': request.user.can_use_custom_landing_page(),
            'priority_lead_notification': request.user.can_use_priority_lead_notification(),
            'account_manager': request.user.has_account_manager(),
        }
    })

@login_required
def manage_users(request):
    """Admin page to manage user account levels."""
    if request.user.role != 'admin':
        return redirect('home')
    all_users = User.objects.all().order_by('-date_joined')
    level_choices = User.LEVEL_CHOICES
    plan_settings = _get_plan_settings()
    default_duration_map = {
        'basic': plan_settings['basic'].duration_months,
        'standard': plan_settings['standard'].duration_months,
        'premium': plan_settings['premium'].duration_months,
        'platinum': plan_settings['platinum'].duration_months,
    }
    return render(request, 'core/manage_users.html', {
        'all_users': all_users,
        'level_choices': level_choices,
        'default_duration_map': default_duration_map,
    })

@require_POST
@login_required
def change_user_level(request):
    """AJAX POST — admin changes a user's account level."""
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    user_id = request.POST.get('user_id')
    new_level = request.POST.get('level')
    duration_months_raw = request.POST.get('duration_months', '').strip()

    valid_levels = [c[0] for c in User.LEVEL_CHOICES]
    if new_level not in valid_levels:
        return JsonResponse({'error': 'Invalid level'}, status=400)

    target_user = get_object_or_404(User, id=user_id)
    target_user.account_level = new_level

    # Set expiry based on selected duration; fallback to plan default duration.
    months = None
    if new_level != 'visitor':
        if duration_months_raw:
            try:
                months = max(1, min(120, int(duration_months_raw)))
            except ValueError:
                return JsonResponse({'error': 'Invalid duration'}, status=400)
        else:
            months = _get_default_duration_months(new_level)

    if months:
        target_user.level_expiry = _add_months(timezone.localdate(), months)
    else:
        target_user.level_expiry = None

    target_user.save()
    return JsonResponse({
        'success': True,
        'username': target_user.username,
        'level': new_level,
        'level_name': target_user.get_level_name(),
        'level_icon': target_user.get_level_icon(),
        'applied_duration_months': months,
        'expiry': str(target_user.level_expiry) if target_user.level_expiry else None,
    })


@require_POST
@login_required
def change_user_expiry(request):
    """AJAX POST — admin sets a user's plan expiry date."""
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    user_id = request.POST.get('user_id')
    expiry = request.POST.get('expiry', '').strip()
    target_user = get_object_or_404(User, id=user_id)

    if target_user.account_level == 'visitor' and expiry:
        return JsonResponse({'error': 'Visitor plan has no expiry date.'}, status=400)

    if not expiry:
        target_user.level_expiry = None
    else:
        from datetime import date
        try:
            target_user.level_expiry = date.fromisoformat(expiry)
        except ValueError:
            return JsonResponse({'error': 'Invalid date format'}, status=400)

    target_user.save()
    return JsonResponse({
        'success': True,
        'username': target_user.username,
        'expiry': str(target_user.level_expiry) if target_user.level_expiry else None,
    })

def index(request):
    return redirect('home')


def home(request):
    return video(request)


def videos(request):
    return video(request)


def exhibitors(request):
    return expo(request)


def products(request):
    return product(request)


def products_by_type(request, type_slug):
    return product(request, requested_type=(type_slug or '').strip().lower())


def legacy_home(request):
    return redirect('home')


def legacy_videos(request):
    return redirect('videos')


def legacy_exhibitors(request):
    return redirect('exhibitors')


def legacy_products(request):
    return redirect('products')


def legacy_pricing(request):
    return redirect('pricing')


def legacy_register(request):
    return redirect('register')


def legacy_login(request):
    return redirect('login')


def legacy_chat_list(request):
    return redirect('chat_list')


def legacy_chat_start(request, user_id):
    return redirect('chat_start', user_id=user_id)


def legacy_chat_room(request, conv_id):
    return redirect('chat_room', conv_id=conv_id)


def legacy_chat_send(request):
    return redirect('chat_send')


def legacy_chat_send_image(request):
    return redirect('chat_send_image')


def legacy_chat_messages(request, conv_id):
    return redirect('chat_messages', conv_id=conv_id)


def exhibitor_detail_legacy(request):
    requested_user_id = request.GET.get('u')
    if requested_user_id and str(requested_user_id).isdigit():
        return redirect('exhibitor_detail', user_id=int(requested_user_id))
    return redirect('exhibitors')


def product_detail_legacy(request):
    requested_user_id = request.GET.get('u')
    requested_slot = request.GET.get('p', '').strip()
    if requested_user_id and str(requested_user_id).isdigit() and requested_slot.isdigit():
        return redirect('product_detail', user_id=int(requested_user_id), slot=int(requested_slot))
    return redirect('products')

def video(request):
    booths = list(_get_public_booths()[:24])
    playable = []
    for booth in booths:
        booth.video_kind = ''
        booth.video_src = ''
        booth.video_embed_src = ''
        if booth.promo_video_source_1 == 'file' and booth.promo_video_file:
            booth.video_kind = 'file'
            booth.video_src = booth.promo_video_file.url
        elif booth.promo_video_url:
            embed = _to_embed_video_url(booth.promo_video_url)
            booth.video_kind = 'embed' if embed else 'link'
            booth.video_embed_src = embed
            booth.video_src = booth.promo_video_url
        if booth.video_kind:
            playable.append(booth)
    booths = playable
    liked_booth_ids = set()
    if request.user.is_authenticated:
        liked_booth_ids = set(
            BoothLike.objects.filter(user=request.user, booth__in=booths).values_list('booth_id', flat=True)
        )
    return render(request, 'core/index.html', {
        'video_booths': booths,
        'liked_booth_ids': liked_booth_ids,
    })


def about_view(request):
    plan_settings = _get_plan_settings()
    ordered_keys = ['basic', 'standard', 'premium', 'platinum']
    ordered_plans = []
    for key in ordered_keys:
        plan = plan_settings[key]
        ordered_plans.append({
            'key': key,
            'display_name': plan.display_name,
            'price_label': plan.price_label,
            'duration_months': plan.duration_months,
            'features': FIXED_PLAN_FEATURES.get(key, []),
        })
    return render(request, 'core/about.html', {
        'site_content': _get_site_content(),
        'plans': ordered_plans,
    })


def theme_config(request):
    return JsonResponse({
        'theme_black': THEME_DEFAULTS['theme_black'],
        'theme_white': THEME_DEFAULTS['theme_white'],
        'theme_surface': THEME_DEFAULTS['theme_surface'],
        'theme_primary': THEME_DEFAULTS['theme_primary'],
        'theme_deep': THEME_DEFAULTS['theme_deep'],
        'theme_accent': THEME_DEFAULTS['theme_accent'],
        'site_bg_mode': THEME_DEFAULTS['site_bg_mode'],
        'site_bg_color': THEME_DEFAULTS['site_bg_color'],
        'site_bg_url': '',
        'site_bg_media_url': '',
    })


def exhibitor_plan_system(request):
    return render(request, 'core/exhibitor_plan_system.html')

def expo(request):
    booths = _get_public_booths()[:24]
    liked_booth_ids = set()
    if request.user.is_authenticated:
        liked_booth_ids = set(
            BoothLike.objects.filter(user=request.user, booth__in=booths).values_list('booth_id', flat=True)
        )
    return render(request, 'core/expo.html', {
        'expo_booths': booths,
        'liked_booth_ids': liked_booth_ids,
    })

def product(request, requested_type=None):
    booths = list(_get_public_booths()[:200])
    booth_by_user = {b.user_id: b for b in booths}
    product_types = list(_get_product_types())
    type_by_slug = {pt.slug: pt for pt in product_types}
    product_groups = {pt.slug: {'title': pt.name, 'items': []} for pt in product_types}
    public_products = []

    products_qs = Product.objects.filter(
        user_id__in=booth_by_user.keys(),
        is_active=True,
    ).select_related('product_type', 'user').prefetch_related('media')

    for product_item in products_qs:
        booth = booth_by_user.get(product_item.user_id)
        type_key = product_item.product_type.slug if product_item.product_type else 'other_solar_products'
        if type_key not in product_groups:
            product_groups[type_key] = {'title': product_item.product_type.name if product_item.product_type else 'Other', 'items': []}
        image_url = ''
        for media in product_item.media.all():
            if media.media_type != 'image':
                continue
            if media.file:
                image_url = media.file.url
                break
            if media.url:
                image_url = media.url
                break
        image_url = image_url or _resolve_product_image_url(booth, 'product_detail_hero')
        item = {
            'id': product_item.id,
            'name': product_item.name,
            'price': product_item.price or '$--',
            'image_url': image_url,
            'user_id': product_item.user_id,
            'booth_id': booth.id if booth else None,
            'company': (booth.company_name if booth else '') or product_item.user.username,
            'type_key': type_key,
        }
        public_products.append(item)
        product_groups[type_key]['items'].append(item)

    if requested_type is None:
        requested_type = request.GET.get('type', '').strip().lower()
    active_type_label = ''
    if requested_type in type_by_slug:
        selected_group = product_groups.get(requested_type, {'title': type_by_slug[requested_type].name, 'items': []})
        visible_groups = {requested_type: selected_group} if selected_group['items'] else {}
        active_type_label = type_by_slug[requested_type].name
    else:
        visible_groups = {k: v for k, v in product_groups.items() if v['items']}

    liked_booth_ids = set()
    if request.user.is_authenticated:
        liked_booth_ids = set(
            BoothLike.objects.filter(user=request.user, booth_id__in=[p['booth_id'] for p in public_products if p['booth_id']]).values_list('booth_id', flat=True)
        )
    return render(request, 'core/product.html', {
        'public_products': public_products[:40],
        'product_groups': visible_groups,
        'active_type': requested_type,
        'active_type_label': active_type_label,
        'liked_booth_ids': liked_booth_ids,
    })

def register(request):
    if request.method == 'POST':
        username = request.POST.get('fullName')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, 'core/register.html')
            
        user = User.objects.create_user(username=username, email=email, password=password, role='visitor')
        # Ensure backend is set when multiple authentication backends are configured
        login(request, user, backend='core.backends.MultiFieldBackend')
        return redirect('home')
    return render(request, 'core/register.html')

def login_view(request):
    if request.method == 'POST':
        login_id = request.POST.get('login_id')
        password = request.POST.get('password')
        
        user = authenticate(request, username=login_id, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid credentials. Please try again.")
            
    return render(request, 'core/login.html')

def exhibitor_detail(request, user_id=None):
    requested_user_id = user_id or request.GET.get('u')
    public_booths = _get_public_booths()
    booth = None
    if request.user.is_authenticated and request.user.can_access_exhibitor_features() and not requested_user_id:
        booth = DigitalBoothProfile.objects.filter(user=request.user).first()
    if not booth and requested_user_id:
        booth = public_booths.filter(user_id=requested_user_id).first()
    if not booth:
        booth = public_booths.first() or DigitalBoothProfile.objects.first()
    if booth:
        for field, default_value in DEFAULT_BOOTH_VALUES.items():
            if not getattr(booth, field):
                setattr(booth, field, default_value)
    is_liked = False
    if request.user.is_authenticated and booth:
        is_liked = BoothLike.objects.filter(user=request.user, booth=booth).exists()
    if request.user.is_authenticated and request.user.can_access_meet() and booth and booth.user_id != request.user.id:
        meet_action_url = reverse('chat_start', args=[booth.user_id])
    elif request.user.is_authenticated and request.user.can_access_meet():
        meet_action_url = reverse('chat_list')
    else:
        meet_action_url = reverse('login')

    booth_cover_url = ''
    if booth:
        if booth.homepage_banner:
            booth_cover_url = booth.homepage_banner.url
        elif booth.project_1_image:
            booth_cover_url = booth.project_1_image.url
        elif booth.video_thumbnail:
            booth_cover_url = booth.video_thumbnail.url
        elif booth.company_logo:
            booth_cover_url = booth.company_logo.url
    if not booth_cover_url:
        booth_cover_url = "data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='960' height='540' viewBox='0 0 960 540'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23A078F8'/%3E%3Cstop offset='100%25' stop-color='%238850F8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='960' height='540' rx='36' fill='url(%23g)'/%3E%3Cpath d='M170 360h620' stroke='%23ffffff' stroke-width='16' stroke-linecap='round'/%3E%3Cpath d='M280 300l200-160 200 160' stroke='%23ffffff' stroke-width='16' stroke-linecap='round' stroke-linejoin='round' fill='none'/%3E%3C/svg%3E"

    products = []
    product_type_counts = {}
    if booth:
        products_qs = Product.objects.filter(user=booth.user, is_active=True).select_related('product_type').prefetch_related('media').order_by('-id')
        for item in products_qs:
            image_url = ''
            image_media = None
            for media in item.media.all():
                if media.media_type != 'image':
                    continue
                if media.file:
                    image_media = media
                    image_url = media.file.url
                    break
                if media.url:
                    image_media = media
                    image_url = media.url
                    break
            type_name = item.product_type.name if item.product_type else 'General'
            type_slug = item.product_type.slug if item.product_type else 'general'
            product_type_counts[type_slug] = {
                'name': type_name,
                'count': product_type_counts.get(type_slug, {}).get('count', 0) + 1,
            }
            products.append({
                'id': item.id,
                'name': item.name,
                'price': item.price,
                'type_name': type_name,
                'type_slug': type_slug,
                'image_url': image_url,
                'benefit': item.description or item.key_attributes or item.product_information or '',
            })

    product_categories = [{'slug': 'all', 'name': 'All', 'count': len(products)}]
    for slug, meta in product_type_counts.items():
        product_categories.append({'slug': slug, 'name': meta['name'], 'count': meta['count']})

    gallery_images = []
    if booth:
        for img in [
            booth.homepage_banner,
            booth.project_1_image,
            booth.project_2_image,
            booth.project_3_image,
            booth.product_1_image,
            booth.product_2_image,
            booth.product_3_image,
        ]:
            if img and hasattr(img, 'url') and img.url not in gallery_images:
                gallery_images.append(img.url)

    promo_videos = []
    if booth:
        for idx in range(1, 11):
            source = getattr(booth, f'promo_video_source_{idx}', 'link')
            file_obj = getattr(booth, f'promo_video_file_{idx}', None)
            url_raw = getattr(booth, f'promo_video_url_{idx}', '') or ''
            if source == 'file' and file_obj:
                promo_videos.append({'kind': 'file', 'src': file_obj.url})
                continue
            if url_raw:
                embed = _to_embed_video_url(url_raw)
                if embed:
                    promo_videos.append({'kind': 'embed', 'src': embed})
                else:
                    promo_videos.append({'kind': 'link', 'src': url_raw})

    intro_video = promo_videos[0] if promo_videos else None

    catalog_url = ''
    if booth:
        catalog_file = getattr(booth, 'catalog_file', None)
        if catalog_file and hasattr(catalog_file, 'url'):
            catalog_url = catalog_file.url
        else:
            catalog_url = getattr(booth, 'catalog_url', '') or ''

    special_offers = []
    if booth:
        special_offers = [s.strip() for s in (getattr(booth, 'special_offers', '') or '').splitlines() if s.strip()]
    has_video_feature = bool(booth and booth.user.can_use_video_introduction())

    return render(request, 'core/exhibitor_detail.html', {
        'booth': booth,
        'certifications': [s.strip() for s in (booth.certifications or '').splitlines() if s.strip()] if booth else [],
        'why_choose_items': [s.strip() for s in (booth.why_choose_items or '').splitlines() if s.strip()] if booth else [],
        'partner_tag': 'Premium Partner' if booth and booth.featured_placement in ('priority', 'top_sponsored') else 'Standard Partner',
        'show_verified': booth.user.can_show_verified_badge() if booth else False,
        'meet_action_url': meet_action_url,
        'is_liked': is_liked,
        'booth_cover_url': booth_cover_url,
        'products': products,
        'product_categories': product_categories,
        'gallery_images': gallery_images,
        'promo_videos': promo_videos,
        'intro_video': intro_video,
        'has_video_feature': has_video_feature,
        'catalog_url': catalog_url,
        'special_offers': special_offers,
    })

def product_detail(request, user_id=None, slot=None):
    requested_user_id = user_id or request.GET.get('u')
    requested_slot = str(slot) if slot is not None else request.GET.get('p', '').strip()
    public_booths = _get_public_booths()
    booth = None
    if request.user.is_authenticated and request.user.can_access_product_features() and not requested_user_id:
        booth = DigitalBoothProfile.objects.filter(user=request.user).first()
    if not booth and requested_user_id:
        booth = public_booths.filter(user_id=requested_user_id).first()
    if not booth:
        booth = public_booths.first() or DigitalBoothProfile.objects.first()
    if booth:
        for field, default_value in DEFAULT_PRODUCT_DETAIL_VALUES.items():
            if not getattr(booth, field):
                setattr(booth, field, default_value)
    colors = []
    if booth and booth.product_detail_color_1:
        colors.append(booth.product_detail_color_1)
    if booth and booth.product_detail_color_2:
        colors.append(booth.product_detail_color_2)
    if not colors:
        colors = ['#a078f8', '#a078f8']
    is_liked = False
    if request.user.is_authenticated and booth:
        is_liked = BoothLike.objects.filter(user=request.user, booth=booth).exists()
    selected_product_name = ''
    selected_product_price = ''
    selected_image_field = ''
    if requested_slot == '1':
        selected_product_name = booth.product_1_name if booth else ''
        selected_product_price = booth.product_1_price if booth else ''
        selected_image_field = 'product_1_image'
    elif requested_slot == '2':
        selected_product_name = booth.product_2_name if booth else ''
        selected_product_price = booth.product_2_price if booth else ''
        selected_image_field = 'product_2_image'
    elif requested_slot == '3':
        selected_product_name = booth.product_3_name if booth else ''
        selected_product_price = booth.product_3_price if booth else ''
        selected_image_field = 'product_3_image'

    if booth and selected_image_field:
        hero_image_url = _resolve_product_image_url(booth, selected_image_field)
    elif booth:
        hero_image_url = _resolve_product_image_url(booth, 'product_detail_hero')
    else:
        hero_image_url = "data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='640' viewBox='0 0 640 640'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23A078F8'/%3E%3Cstop offset='100%25' stop-color='%238850F8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='640' height='640' rx='48' fill='url(%23g)'/%3E%3Cg fill='none' stroke='%23ffffff' stroke-width='18' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M180 390h280'/%3E%3Cpath d='M220 320l100-170 100 170'/%3E%3Cpath d='M290 262h60'/%3E%3C/g%3E%3C/svg%3E"
    return render(request, 'core/product_detail.html', {
        'booth': booth,
        'product_colors': colors,
        'is_liked': is_liked,
        'hero_image_url': hero_image_url,
        'selected_product_name': selected_product_name,
        'selected_product_price': selected_product_price or (booth.product_detail_price if booth else ''),
    })


def product_item_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    booth = DigitalBoothProfile.objects.filter(user=product.user).first()
    image_media = list(product.media.filter(media_type='image').order_by('sort_order', 'id'))
    video_media = list(product.media.filter(media_type='video').order_by('sort_order', 'id'))

    video_items = []
    for media in video_media:
        if media.source == 'file' and media.file:
            video_items.append({'kind': 'file', 'src': media.file.url})
        elif media.url:
            embed = _to_embed_video_url(media.url)
            if embed:
                video_items.append({'kind': 'embed', 'src': embed})
            else:
                video_items.append({'kind': 'link', 'src': media.url})

    if image_media:
        if image_media[0].file:
            hero_image_url = image_media[0].file.url
        elif image_media[0].url:
            hero_image_url = image_media[0].url
        else:
            hero_image_url = _resolve_product_image_url(booth, 'product_detail_hero')
    else:
        hero_image_url = _resolve_product_image_url(booth, 'product_detail_hero')
    is_liked = False
    if request.user.is_authenticated and booth:
        is_liked = BoothLike.objects.filter(user=request.user, booth=booth).exists()

    product_colors = []
    if booth and booth.product_detail_color_1:
        product_colors.append(booth.product_detail_color_1)
    if booth and booth.product_detail_color_2:
        product_colors.append(booth.product_detail_color_2)
    if not product_colors:
        product_colors = ['#a078f8', '#a078f8']

    return render(request, 'core/product_detail.html', {
        'product': product,
        'booth': booth,
        'product_images': image_media,
        'product_videos': video_items,
        'product_colors': product_colors,
        'is_liked': is_liked,
        'hero_image_url': hero_image_url,
        'selected_product_name': product.name,
        'selected_product_price': product.price or (booth.product_detail_price if booth else ''),
    })


def custom_404(request, exception=None):
    booths = _get_public_booths()[:4]
    chat_url = reverse('chat_list') if request.user.is_authenticated else reverse('login')
    return render(request, '404.html', {
        'featured_booths': booths,
        'chat_url': chat_url,
    }, status=404)


@require_POST
def track_event(request):
    try:
        body = (request.body or b'').decode('utf-8', errors='ignore')
    except Exception:
        body = ''
    logger = logging.getLogger('expo.tracking')
    logger.info('track_event path=%s body=%s', request.path, body[:512])
    return HttpResponse(status=204)


@login_required
def product_detail_setup_view(request):
    if not request.user.can_access_product_features():
        return _deny_feature_access(request, 'basic')
    if request.user.role == 'admin':
        messages.info(request, "Product detail setup form is for plan users.")
        return redirect('dashboard')

    booth, _ = DigitalBoothProfile.objects.get_or_create(user=request.user)
    for field, default_value in DEFAULT_PRODUCT_DETAIL_VALUES.items():
        if not getattr(booth, field):
            setattr(booth, field, default_value)

    if request.method == 'POST':
        for field in DEFAULT_PRODUCT_DETAIL_VALUES.keys():
            setattr(booth, field, request.POST.get(field, '').strip())
        if request.FILES.get('product_detail_hero'):
            booth.product_detail_hero = request.FILES['product_detail_hero']
        booth.save()
        messages.success(request, "Product detail data saved.")
        return redirect('dashboard_product_detail')

    return render(request, 'core/product_detail_form.html', {'booth': booth})
