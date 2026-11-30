from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from books.models import BookListing, BorrowInquiry
from books.validators import validate_isbn


class Command(BaseCommand):
    help = 'Seed realistic academic books and sample resident accounts.'

    def handle(self, *args, **options):
        admin_user, a_created = User.objects.get_or_create(
            username='admin',
            defaults={
                'first_name': 'Library',
                'last_name': 'Admin',
                'email': 'admin@housing.edu',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if a_created:
            admin_user.set_password('AdminPass123!')
            admin_user.save()

        u1, c1 = User.objects.get_or_create(
            username='kavya_b',
            defaults={'first_name': 'Kavya', 'last_name': 'Bhat', 'email': 'kavya.b@housing.edu'},
        )
        if c1:
            u1.set_password('HubPass123!')
            u1.save()
        u1.resident_profile.hostel_block = 'Block B, Room 212'
        u1.resident_profile.save()

        u2, c2 = User.objects.get_or_create(
            username='aditya_m',
            defaults={'first_name': 'Aditya', 'last_name': 'Mishra', 'email': 'aditya.m@housing.edu'},
        )
        if c2:
            u2.set_password('HubPass123!')
            u2.save()
        u2.resident_profile.hostel_block = 'Block D, Room 104'
        u2.resident_profile.save()

        books_data = [
            ('Designing Data-Intensive Applications', 'Martin Kleppmann', '9781449373320', 'cs', 1, 1, 'like_new', 'available', 'Block B Common Room', 'Clean copy with zero markings. Great for distributed systems prep.'),
            ('Introduction to Algorithms (CLRS)', 'Thomas H. Cormen, Charles E. Leiserson', '9780262033848', 'cs', 3, 2, 'good', 'available', 'Block D, Room 104', 'Two copies available for semester-long borrowing or swap.'),
            ('The C Programming Language', 'Brian W. Kernighan, Dennis M. Ritchie', '9780131103627', 'cs', 2, 1, 'good', 'available', 'Block B, Room 212', 'Classic ANSI C reference manual.'),
            ('Clean Code', 'Robert C. Martin', '9780132350884', 'cs', 1, 1, 'like_new', 'reserved', 'Block B, Room 212', 'Currently held for a resident until Friday evening.'),
            ('Computer Networking: A Top-Down Approach', 'James F. Kurose, Keith W. Ross', '9780133594140', 'cs', 6, 1, 'fair', 'available', 'Block D, Room 104', 'Cover edges slightly worn, all chapters intact.'),
            ('Pattern Recognition and Machine Learning', 'Christopher M. Bishop', '9780387310732', 'ai', 1, 1, 'like_new', 'available', 'Block B, Room 212', 'Hardcover copy; open to swapping for Reinforcement Learning (Sutton & Barto).'),
            ('Deep Learning', 'Ian Goodfellow, Yoshua Bengio, Aaron Courville', '9780262035613', 'ai', 1, 1, 'good', 'borrowed', 'Block D, Room 104', 'Checked out until end of month.'),
            ('Database System Concepts', 'Abraham Silberschatz, Henry F. Korth', '9780073523323', 'cs', 6, 1, 'good', 'available', 'Block B, Room 212', 'Helpful for SQL normalization and transaction concurrency chapters.'),
            ('Operating System Concepts', 'Abraham Silberschatz, Peter B. Galvin', '9781119456339', 'cs', 10, 1, 'like_new', 'available', 'Block D, Room 104', 'Includes scheduling and virtual memory problem sets.'),
            ('Linear Algebra Done Right', 'Sheldon Axler', '9783319110790', 'math', 3, 1, 'like_new', 'available', 'Block B, Room 212', 'Useful bridge text for ML theory.'),
            ('Probability and Statistics for Engineering', 'Jay L. Devore', '9780538733526', 'math', 8, 2, 'good', 'available', 'Block D, Room 104', 'Includes printed formula sheet.'),
            ('GATE Computer Science Solved Papers', 'Made Easy Editorial', '9789390122028', 'exam', 5, 1, 'fair', 'available', 'Block B Common Room', 'Light pencil ticks on a few practice sets.'),
            ('Artificial Intelligence: A Modern Approach', 'Stuart Russell, Peter Norvig', '9780136042594', 'ai', 3, 1, 'good', 'reserved', 'Block D, Room 104', 'Reserved for mid-sem exam week.'),
            ('Structure and Interpretation of Computer Programs', 'Harold Abelson, Gerald Jay Sussman', '0262011530', 'cs', 2, 1, 'good', 'available', 'Block B, Room 212', 'Original MIT Press edition.'),
        ]

        added = 0
        for idx, row in enumerate(books_data):
            title, author, isbn, subj, ed, copies, cond, avail, pickup, notes = row
            validate_isbn(isbn)
            _, created = BookListing.objects.get_or_create(
                title=title,
                defaults={
                    'author': author,
                    'isbn': isbn,
                    'subject': subj,
                    'edition': ed,
                    'copy_count': copies,
                    'condition': cond,
                    'availability': avail,
                    'pickup_note': pickup,
                    'notes': notes,
                    'owner': u1 if idx % 2 == 0 else u2,
                },
            )
            if created:
                added += 1

        first_book = BookListing.objects.filter(availability='available').first()
        if first_book and not first_book.inquiries.exists():
            BorrowInquiry.objects.create(
                book=first_book,
                requester=u2 if first_book.owner != u2 else u1,
                requester_name='Aditya Mishra',
                requester_email='aditya.m@housing.edu',
                hostel_unit='Block D-104',
                exchange_type='borrow',
                borrow_days=14,
                message='Could I borrow this for two weeks while preparing my seminar presentation?',
            )

        self.stdout.write(self.style.SUCCESS(f'Seed complete ({added} new books added).'))
