from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BookListing, BorrowInquiry


class BookExchangeTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner_u',
            email='owner@housing.edu',
            password='Password123!',
        )
        self.borrower = User.objects.create_user(
            username='borrower_u',
            email='borrower@housing.edu',
            password='Password123!',
        )

    def _make_book(self, idx=1):
        return BookListing.objects.create(
            title=f'Textbook #{idx}',
            author='Author Name',
            isbn='9781449373320',
            subject='cs',
            edition=1,
            copy_count=1,
            condition='good',
            availability='available',
            owner=self.owner,
        )

    def test_book_crud_and_owner_permission_checks(self):
        self.client.force_login(self.owner)
        create_resp = self.client.post(
            reverse('books:create'),
            {
                'title': 'Operating Systems Three Easy Pieces',
                'author': 'Remzi Arpaci-Dusseau',
                'isbn': '978-0-262-03384-8',
                'subject': 'cs',
                'edition': 1,
                'copy_count': 2,
                'condition': 'like_new',
                'availability': 'available',
                'pickup_note': 'Block C-201',
                'notes': 'Great condition paperback.',
            },
        )
        book = BookListing.objects.get(title='Operating Systems Three Easy Pieces')
        self.assertRedirects(create_resp, reverse('books:detail', args=[book.pk]))
        self.assertEqual(book.isbn, '9780262033848')

        # Non-owner cannot edit or delete
        self.client.force_login(self.borrower)
        self.assertEqual(
            self.client.post(reverse('books:update', args=[book.pk]), {'title': 'Hijack'}).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse('books:delete', args=[book.pk])).status_code,
            403,
        )

        # Borrower can submit validated inquiry
        inq_resp = self.client.post(
            reverse('books:detail', args=[book.pk]),
            {
                'requester_name': 'Borrower User',
                'requester_email': 'borrower@housing.edu',
                'hostel_unit': 'Block A-110',
                'exchange_type': 'borrow',
                'borrow_days': 10,
                'message': 'Can I pick this up after evening classes?',
            },
        )
        self.assertRedirects(inq_resp, reverse('books:detail', args=[book.pk]))
        self.assertTrue(BorrowInquiry.objects.filter(book=book).exists())

        # Owner updates status and deletes
        self.client.force_login(self.owner)
        upd_resp = self.client.post(
            reverse('books:update', args=[book.pk]),
            {
                'title': 'Operating Systems Three Easy Pieces',
                'author': 'Remzi Arpaci-Dusseau',
                'isbn': '0262033844',
                'subject': 'cs',
                'edition': 2,
                'copy_count': 2,
                'condition': 'good',
                'availability': 'reserved',
                'pickup_note': 'Block C-201',
                'notes': 'Reserved for borrower.',
            },
        )
        self.assertRedirects(upd_resp, reverse('books:detail', args=[book.pk]))
        book.refresh_from_db()
        self.assertEqual(book.availability, 'reserved')

        del_resp = self.client.post(reverse('books:delete', args=[book.pk]))
        self.assertRedirects(del_resp, reverse('books:catalog'))
        self.assertFalse(BookListing.objects.filter(pk=book.pk).exists())

    def test_book_form_rejects_bad_isbn_edition_copies_and_status(self):
        self.client.force_login(self.owner)
        resp = self.client.post(
            reverse('books:create'),
            {
                'title': 'A',
                'author': ' ',
                'isbn': '9781449373329',  # bad check digit
                'subject': 'cs',
                'edition': 99,
                'copy_count': 0,
                'condition': 'good',
                'availability': 'lost',
            },
        )
        self.assertEqual(resp.status_code, 200)
        form = resp.context['form']
        self.assertIn('title', form.errors)
        self.assertIn('author', form.errors)
        self.assertIn('isbn', form.errors)
        self.assertIn('edition', form.errors)
        self.assertIn('copy_count', form.errors)
        self.assertIn('availability', form.errors)

    def test_catalog_pagination_and_edge_cases(self):
        for i in range(1, 9):
            self._make_book(idx=i)

        p1 = self.client.get(reverse('books:catalog'))
        self.assertEqual(len(p1.context['books']), 6)

        p2 = self.client.get(reverse('books:catalog') + '?page=2')
        self.assertEqual(len(p2.context['books']), 2)

        bad_page = self.client.get(reverse('books:catalog') + '?page=xyz')
        self.assertEqual(bad_page.context['page_obj'].number, 1)
        self.assertIsNotNone(bad_page.context['page_notice'])

        oob_page = self.client.get(reverse('books:catalog') + '?page=50')
        self.assertEqual(oob_page.context['page_obj'].number, 2)
        self.assertIsNotNone(oob_page.context['page_notice'])
