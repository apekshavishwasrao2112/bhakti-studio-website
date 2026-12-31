from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from .admin import DemoAdmin
from .forms import DemoAdminForm
from .models import Demo, extract_youtube_video_id, validate_youtube_url


class DemoAdminAndPlaybackTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser(
            username="demo-admin-test",
            email="demo-admin-test@example.invalid",
            password="test-password-for-suite",
        )
        self.client.force_login(user)

    def test_demo_model_is_registered_with_management_fields(self):
        self.assertTrue(admin.site.is_registered(Demo))
        self.assertEqual(
            set(DemoAdmin.list_display),
            {"id", "title", "video_url", "language", "category", "is_new", "created_at"},
        )

    def test_admin_changelist_includes_all_existing_demos(self):
        response = self.client.get(reverse("admin:demos_demo_changelist"))
        self.assertEqual(response.status_code, 200)
        changelist = response.context["cl"]
        self.assertEqual(changelist.result_count, 57)
        self.assertEqual(len(changelist.result_list), 57)

    def test_admin_add_form_loads_dependent_category_script(self):
        response = self.client.get(reverse("admin:demos_demo_add"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "demos/admin/demo_form_v2.js")

    def test_add_form_language_and_category_choices(self):
        form = DemoAdminForm(data={"language": "hindi"})
        self.assertEqual(
            list(form.fields["category"].choices),
            [("", "Select category"), ("general", "Hindi Demos")],
        )

        form = DemoAdminForm(data={"language": "marathi"})
        self.assertEqual(
            [value for value, _label in form.fields["category"].choices],
            ["", "election", "campaign", "loudspeaker", "production", "events"],
        )

        legacy_demo = Demo.objects.create(
            title="Legacy social category",
            video_url="https://youtu.be/adnn8VATD98",
            language="marathi",
            category="social",
        )
        form = DemoAdminForm(instance=legacy_demo)
        self.assertEqual(form.fields["category"].choices[-1][0], "social")

    def test_youtube_url_forms_extract_canonical_video_ids(self):
        supported_urls = (
            "https://www.youtube.com/watch?v=adnn8VATD98&list=PL123",
            "https://youtu.be/adnn8VATD98?t=42",
            "https://www.youtube.com/embed/adnn8VATD98?start=10",
        )
        for url in supported_urls:
            with self.subTest(url=url):
                self.assertEqual(extract_youtube_video_id(url), "adnn8VATD98")

        with self.assertRaises(ValidationError):
            validate_youtube_url(
                "https://youtube.com.attacker.invalid/watch?v=adnn8VATD98"
            )

    def test_admin_can_add_edit_delete_and_publish_demo_to_its_page(self):
        initial_count = Demo.objects.count()
        list_response = self.client.get(
            reverse("admin:demos_demo_changelist"),
            {"q": "दादा... नगरीची शान"},
        )
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, "दादा... नगरीची शान")

        add_url = reverse("admin:demos_demo_add")
        response = self.client.post(add_url, {
            "title": "Temporary Admin Demo",
            "video_url": "https://youtu.be/adnn8VATD98",
            "language": "marathi",
            "category": "events",
            "is_new": "on",
            "_save": "Save",
        })
        self.assertEqual(response.status_code, 302)
        demo = Demo.objects.get(title="Temporary Admin Demo")
        self.assertEqual(Demo.objects.count(), initial_count + 1)

        response = self.client.get(reverse("events"))
        self.assertContains(response, "Temporary Admin Demo")
        self.assertContains(response, "adnn8VATD98")

        response = self.client.post(reverse("admin:demos_demo_change", args=[demo.pk]), {
            "title": "Edited Admin Demo",
            "video_url": "https://www.youtube.com/embed/adnn8VATD98",
            "language": "marathi",
            "category": "events",
            "is_new": "on",
            "_save": "Save",
        })
        self.assertEqual(response.status_code, 302)
        demo.refresh_from_db()
        self.assertEqual(demo.title, "Edited Admin Demo")
        self.assertContains(self.client.get(reverse("events")), "Edited Admin Demo")

        response = self.client.post(
            reverse("admin:demos_demo_delete", args=[demo.pk]),
            {"post": "yes"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Demo.objects.filter(pk=demo.pk).exists())
        self.assertEqual(Demo.objects.count(), initial_count)

    def test_existing_database_demos_render_in_language_and_category_pages(self):
        examples = (
            ("election", "दादा... नगरीची शान", "adnn8VATD98"),
            ("campaign", "01 निवडणूक प्रचार गीत | Voice Over Marathi", "WpRxb9VyZk4"),
            ("production", "01 | Bhakti Studio", "IeDWsEAgL_s"),
            ("events", "नवरदेव शोभे एक नंबर | Bhakti Studio |", "88rnudItsX8"),
            ("loudspeaker", "PCMC । प्रभाग २० । BJP । BHAKTISTUDIO ।", "Uu3B4x3Aazw"),
            ("hindi", "Hindi Demo 01 | Bhakti Studio", "1fug0kSvCko"),
        )
        for page_name, title, video_id in examples:
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, title)
                self.assertContains(response, video_id)

    def test_admin_added_language_and_category_demos_render_on_public_pages(self):
        pages = {
            "hindi": ("general", "hindi"),
            "election": ("election", "marathi"),
            "campaign": ("campaign", "marathi"),
            "loudspeaker": ("loudspeaker", "marathi"),
            "production": ("production", "marathi"),
            "events": ("events", "marathi"),
        }
        created_titles = []

        for index, (page_name, (category, language)) in enumerate(pages.items(), start=1):
            title = f"Admin integration demo {index}"
            video_id = f"Q{index:010d}"
            response = self.client.post(reverse("admin:demos_demo_add"), {
                "title": title,
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "language": language,
                "category": category,
                "_save": "Save",
            })
            self.assertEqual(
                response.status_code,
                302,
                getattr(response, "context", {}).get("adminform").form.errors
                if getattr(response, "context", None)
                else response.content.decode()[:1000],
            )
            created_titles.append(title)

            page_response = self.client.get(reverse(page_name))
            self.assertContains(page_response, title)
            self.assertContains(page_response, video_id)

        self.assertEqual(Demo.objects.filter(title__in=created_titles).count(), 6)
