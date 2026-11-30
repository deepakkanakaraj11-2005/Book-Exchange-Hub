from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookListingForm, BorrowInquiryForm
from .models import BookListing, BorrowInquiry


def _is_owner_or_staff(user, book):
    return user.is_authenticated and (book.owner_id == user.id or user.is_staff)


def catalog_view(request):
    query = request.GET.get('q', '').strip()
    subject = request.GET.get('subject', '').strip()
    availability = request.GET.get('availability', '').strip()

    books_qs = BookListing.objects.select_related('owner', 'owner__resident_profile').all()
    if query:
        books_qs = books_qs.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Q(isbn__icontains=query)
            | Q(notes__icontains=query)
        )
    if subject in dict(BookListing.SUBJECT_CHOICES):
        books_qs = books_qs.filter(subject=subject)
    if availability in dict(BookListing.AVAILABILITY_CHOICES):
        books_qs = books_qs.filter(availability=availability)

    paginator = Paginator(books_qs, 6)
    raw_page = request.GET.get('page', '1')
    page_notice = None

    try:
        page_num = int(raw_page)
        if page_num < 1:
            page_notice = 'Page number cannot be less than 1. Showing page 1.'
            page_obj = paginator.page(1)
        else:
            page_obj = paginator.page(page_num)
    except (ValueError, TypeError, PageNotAnInteger):
        if raw_page != '1':
            page_notice = f'Invalid page "{raw_page}". Showing page 1.'
        page_obj = paginator.page(1)
    except EmptyPage:
        last_page = paginator.num_pages
        page_notice = f'Page {raw_page} is out of range. Showing page {last_page}.'
        page_obj = paginator.page(last_page)

    available_count = BookListing.objects.filter(availability=BookListing.STATUS_AVAILABLE).count()
    total_count = BookListing.objects.count()

    return render(
        request,
        'books/catalog.html',
        {
            'page_obj': page_obj,
            'books': page_obj.object_list,
            'query': query,
            'selected_subject': subject,
            'selected_availability': availability,
            'subject_choices': BookListing.SUBJECT_CHOICES,
            'availability_choices': BookListing.AVAILABILITY_CHOICES,
            'page_notice': page_notice,
            'available_count': available_count,
            'total_count': total_count,
        },
    )


def book_detail(request, pk):
    book = get_object_or_404(
        BookListing.objects.select_related('owner', 'owner__resident_profile'),
        pk=pk,
    )
    can_manage = _is_owner_or_staff(request.user, book)

    initial = {}
    if request.user.is_authenticated:
        profile = getattr(request.user, 'resident_profile', None)
        initial = {
            'requester_name': request.user.get_full_name() or request.user.username,
            'requester_email': request.user.email,
            'hostel_unit': profile.hostel_block if profile else '',
        }

    if request.method == 'POST':
        if request.user.is_authenticated and book.owner_id == request.user.id:
            messages.error(request, 'You cannot submit a borrow request for your own listing.')
            return redirect('books:detail', pk=book.pk)

        if book.availability == BookListing.STATUS_BORROWED:
            messages.error(request, 'This book is currently borrowed and not accepting requests.')
            return redirect('books:detail', pk=book.pk)

        inquiry_form = BorrowInquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry = inquiry_form.save(commit=False)
            inquiry.book = book
            if request.user.is_authenticated:
                inquiry.requester = request.user
            inquiry.save()
            messages.success(request, 'Your borrow/swap inquiry has been sent to the owner.')
            return redirect('books:detail', pk=book.pk)
    else:
        inquiry_form = BorrowInquiryForm(initial=initial)

    inquiries = book.inquiries.all() if can_manage else []
    return render(
        request,
        'books/book_detail.html',
        {
            'book': book,
            'can_manage': can_manage,
            'inquiry_form': inquiry_form,
            'inquiries': inquiries,
        },
    )


@login_required
def book_create(request):
    if request.method == 'POST':
        form = BookListingForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, f'"{book.title}" has been added to the community hub.')
            return redirect('books:detail', pk=book.pk)
    else:
        profile = getattr(request.user, 'resident_profile', None)
        initial = {'pickup_note': profile.hostel_block} if profile else {}
        form = BookListingForm(initial=initial)

    return render(request, 'books/book_form.html', {'form': form, 'is_edit': False})


@login_required
def book_update(request, pk):
    book = get_object_or_404(BookListing, pk=pk)
    if not _is_owner_or_staff(request.user, book):
        raise PermissionDenied('Only the listing owner can edit this book entry.')

    if request.method == 'POST':
        form = BookListingForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated listing for "{book.title}".')
            return redirect('books:detail', pk=book.pk)
    else:
        form = BookListingForm(instance=book)

    return render(
        request,
        'books/book_form.html',
        {'form': form, 'book': book, 'is_edit': True},
    )


@login_required
def book_delete(request, pk):
    book = get_object_or_404(BookListing, pk=pk)
    if not _is_owner_or_staff(request.user, book):
        raise PermissionDenied('Only the listing owner can delete this book entry.')

    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Removed "{title}" from the exchange catalog.')
        return redirect('books:catalog')

    return render(request, 'books/book_confirm_delete.html', {'book': book})


@login_required
@require_POST
def update_inquiry_status(request, pk, inquiry_id):
    book = get_object_or_404(BookListing, pk=pk)
    if not _is_owner_or_staff(request.user, book):
        raise PermissionDenied('Only the listing owner can respond to inquiries.')

    inquiry = get_object_or_404(BorrowInquiry, pk=inquiry_id, book=book)
    action = request.POST.get('action')
    if action == 'accept':
        inquiry.status = 'accepted'
        inquiry.save(update_fields=['status'])
        if book.availability == BookListing.STATUS_AVAILABLE:
            book.availability = BookListing.STATUS_RESERVED
            book.save(update_fields=['availability'])
        messages.success(request, f'Accepted inquiry from {inquiry.requester_name}. Book marked Reserved.')
    elif action == 'decline':
        inquiry.status = 'declined'
        inquiry.save(update_fields=['status'])
        messages.info(request, f'Declined inquiry from {inquiry.requester_name}.')

    return redirect('books:detail', pk=book.pk)


@login_required
def my_listings(request):
    books = BookListing.objects.filter(owner=request.user).order_by('-updated_at')
    return render(request, 'books/my_listings.html', {'books': books})
