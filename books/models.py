from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .validators import validate_isbn


class BookListing(models.Model):
    SUBJECT_CHOICES = [
        ('cs', 'Computer Science & Systems'),
        ('ai', 'AI, ML & Data Science'),
        ('math', 'Mathematics & Theory'),
        ('exam', 'Exam Guides & Prep'),
        ('other', 'General Reference'),
    ]

    STATUS_AVAILABLE = 'available'
    STATUS_RESERVED = 'reserved'
    STATUS_BORROWED = 'borrowed'

    AVAILABILITY_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_RESERVED, 'Reserved'),
        (STATUS_BORROWED, 'Borrowed'),
    ]

    CONDITION_CHOICES = [
        ('like_new', 'Like New'),
        ('good', 'Good (Light Highlights)'),
        ('fair', 'Fair (Readable Wear)'),
    ]

    title = models.CharField(max_length=180)
    author = models.CharField(max_length=140)
    isbn = models.CharField(max_length=20, validators=[validate_isbn])
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES, default='cs')
    edition = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )
    copy_count = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default=STATUS_AVAILABLE,
    )
    pickup_note = models.CharField(
        max_length=140,
        blank=True,
        help_text='Optional block or common room handoff detail.',
    )
    notes = models.TextField(blank=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='book_listings',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} — {self.author}'


class BorrowInquiry(models.Model):
    EXCHANGE_CHOICES = [
        ('borrow', 'Borrow & Return'),
        ('swap', 'Temporary Book Swap'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]

    book = models.ForeignKey(
        BookListing,
        on_delete=models.CASCADE,
        related_name='inquiries',
    )
    requester = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_inquiries',
    )
    requester_name = models.CharField(max_length=120)
    requester_email = models.EmailField()
    hostel_unit = models.CharField(max_length=60, help_text='e.g. Block B-308')
    exchange_type = models.CharField(max_length=20, choices=EXCHANGE_CHOICES, default='borrow')
    borrow_days = models.PositiveIntegerField(
        default=14,
        validators=[MinValueValidator(1), MaxValueValidator(30)],
    )
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.requester_name} requested "{self.book.title}"'
