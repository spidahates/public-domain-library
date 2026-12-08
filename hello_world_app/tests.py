from django.test import TestCase
from django.urls import reverse

from .models import Book, MediaItem


class MediaItemModelTests(TestCase):
    def test_media_item_defaults(self):
        item = MediaItem.objects.create(title="Nosferatu", creator="F. W. Murnau")
        self.assertEqual(item.media_type, MediaItem.MediaType.BOOK)
        self.assertFalse(item.pd_verified)

    def test_media_item_str_is_title(self):
        item = MediaItem.objects.create(title="Metropolis")
        self.assertEqual(str(item), "Metropolis")

    def test_book_str_is_title(self):
        book = Book.objects.create(title="Dracula", author="Bram Stoker")
        self.assertEqual(str(book), "Dracula")


class HomeViewTests(TestCase):
    def setUp(self):
        MediaItem.objects.create(
            title="Nosferatu", creator="F. W. Murnau",
            media_type=MediaItem.MediaType.MOVIE, year=1922, pd_verified=True,
        )
        MediaItem.objects.create(
            title="Dracula", creator="Bram Stoker",
            media_type=MediaItem.MediaType.BOOK, year=1897, pd_verified=True,
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_home_lists_all_items(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Nosferatu")
        self.assertContains(response, "Dracula")

    def test_home_search_by_title(self):
        response = self.client.get(reverse("home"), {"q": "Nosferatu"})
        self.assertContains(response, "Nosferatu")
        self.assertNotContains(response, "Dracula")

    def test_home_search_by_creator(self):
        response = self.client.get(reverse("home"), {"q": "Stoker"})
        self.assertContains(response, "Dracula")
        self.assertNotContains(response, "Nosferatu")

    def test_home_filter_by_type(self):
        response = self.client.get(reverse("home"), {"type": "movie"})
        self.assertContains(response, "Nosferatu")
        self.assertNotContains(response, "Dracula")


class MediaDetailViewTests(TestCase):
    def setUp(self):
        self.item = MediaItem.objects.create(
            title="Metropolis", creator="Fritz Lang",
            media_type=MediaItem.MediaType.MOVIE, year=1927,
        )

    def test_detail_page_loads(self):
        response = self.client.get(reverse("media_detail", args=[self.item.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Metropolis")

    def test_detail_missing_item_is_404(self):
        response = self.client.get(reverse("media_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)


class BookCatalogTests(TestCase):
    def test_catalog_page_loads(self):
        response = self.client.get(reverse("book_catalog"))
        self.assertEqual(response.status_code, 200)

    def test_add_book_through_form(self):
        response = self.client.post(reverse("book_catalog"), {
            "title": "Frankenstein",
            "author": "Mary Shelley",
            "description": "A gothic novel.",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Book.objects.filter(title="Frankenstein").exists())

    def test_add_book_missing_author_is_rejected(self):
        self.client.post(reverse("book_catalog"), {"title": "No Author Book"})
        self.assertFalse(Book.objects.filter(title="No Author Book").exists())

    def test_catalog_search_filters_books(self):
        Book.objects.create(title="Dracula", author="Bram Stoker")
        Book.objects.create(title="Frankenstein", author="Mary Shelley")
        response = self.client.get(reverse("book_catalog"), {"q": "Dracula"})
        self.assertContains(response, "Dracula")
        self.assertNotContains(response, "Frankenstein")
