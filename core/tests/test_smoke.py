from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from core.models import BoothLike, DigitalBoothProfile, Product, User


class SmokeTests(TestCase):
    def test_home_page_returns_200(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_about_page_returns_200(self):
        response = self.client.get(reverse("about"))
        self.assertEqual(response.status_code, 200)

    def test_unknown_path_returns_custom_404(self):
        response = self.client.get("/this-path-does-not-exist/")
        self.assertEqual(response.status_code, 404)

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_profile_page_for_authenticated_user(self):
        user = User.objects.create_user(
            username="smoke_user",
            email="smoke@example.com",
            password="smoke-pass-123",
            role="visitor",
        )
        self.client.login(username="smoke_user", password="smoke-pass-123")
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)

    def test_products_by_type_route_returns_200(self):
        response = self.client.get(reverse("products_by_type", args=["charge_controllers"]))
        self.assertEqual(response.status_code, 200)

    def test_send_admin_message_requires_login(self):
        response = self.client.post(reverse("chat_admin_message"), {"text": "hello"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_send_admin_message_authenticated_success(self):
        User.objects.create_superuser(
            username="admin_smoke",
            email="admin_smoke@example.com",
            password="admin-pass-123",
            role="admin",
        )
        user = User.objects.create_user(
            username="sender_smoke",
            email="sender_smoke@example.com",
            password="sender-pass-123",
            role="visitor",
        )
        self.client.login(username="sender_smoke", password="sender-pass-123")
        response = self.client.post(reverse("chat_admin_message"), {"text": "Need help"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("success"), True)

    def test_chat_page_shows_liked_products(self):
        viewer = User.objects.create_user(
            username="viewer_likes",
            email="viewer_likes@example.com",
            password="viewer-pass-123",
            role="visitor",
            account_level="basic",
            level_expiry=timezone.localdate(),
        )
        exhibitor = User.objects.create_user(
            username="booth_owner",
            email="booth_owner@example.com",
            password="owner-pass-123",
            role="visitor",
            account_level="basic",
            level_expiry=timezone.localdate(),
        )
        booth = DigitalBoothProfile.objects.create(user=exhibitor, company_name="Booth A")
        Product.objects.create(user=exhibitor, booth=booth, name="Solar Controller X", price="$99")
        BoothLike.objects.create(user=viewer, booth=booth)

        self.client.login(username="viewer_likes", password="viewer-pass-123")
        response = self.client.get(reverse("chat_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Liked Products")
        self.assertContains(response, "Solar Controller X")

    def test_theme_config_endpoint_returns_palette(self):
        response = self.client.get(reverse("theme_config"))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        for key in [
            "theme_black",
            "theme_white",
            "theme_surface",
            "theme_primary",
            "theme_deep",
            "theme_accent",
            "site_bg_mode",
            "site_bg_color",
        ]:
            self.assertIn(key, payload)
