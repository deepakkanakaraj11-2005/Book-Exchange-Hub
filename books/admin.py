from django.contrib import admin

from .models import BookListing, BorrowInquiry


@admin.register(BookListing)
class BookListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'edition', 'copy_count', 'availability', 'owner')
    list_filter = ('availability', 'subject', 'condition')
    search_fields = ('title', 'author', 'isbn', 'owner__username')


@admin.register(BorrowInquiry)
class BorrowInquiryAdmin(admin.ModelAdmin):
    list_display = ('book', 'requester_name', 'exchange_type', 'borrow_days', 'status', 'created_at')
    list_filter = ('status', 'exchange_type')
