# QA Checklist

## Smoke Tests
- Run: `python3 manage.py test core.tests.test_smoke`
- Expected: all tests pass.

## Manual Mobile Audit
- Test widths: `320px`, `375px`, `390px`, `430px`.
- Pages:
  - `/`
  - `/exhibitors/`
  - `/products/`
  - `/products/type/charge_controllers/`
  - `/exhibitors/<id>/`
  - `/chat/<conv_id>/`
  - `/dashboard/` (admin and plan user)
- Verify:
  - No horizontal scroll.
  - Top action buttons do not overlap content.
  - Bottom nav remains tappable and labels readable.
  - `X Back` buttons use consistent size.

## Function Check
- Create product and verify success toast/message appears.
- Click `See More` and confirm route is `/products/type/<slug>/`.
- Contact admin popup sends message and creates conversation.

## Performance / Lighthouse
- Run Lighthouse on:
  - Home `/`
  - Products `/products/`
  - Exhibitor detail `/exhibitors/<id>/`
- Target:
  - Performance >= 85
  - Accessibility >= 85
  - Best Practices >= 85
  - SEO >= 85

