from django import forms

from .models import BookListing, BorrowInquiry
from .validators import normalize_isbn, validate_isbn


class BookListingForm(forms.ModelForm):
    class Meta:
        model = BookListing
        fields = (
            'title',
            'author',
            'isbn',
            'subject',
            'edition',
            'copy_count',
            'condition',
            'availability',
            'pickup_note',
            'notes',
        )
        widgets = {
            'edition': forms.NumberInput(attrs={'min': '1', 'max': '50'}),
            'copy_count': forms.NumberInput(attrs={'min': '1', 'max': '100'}),
            'isbn': forms.TextInput(attrs={'placeholder': 'e.g. 978-0131103627 or 0262033844'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if len(title) < 2:
            raise forms.ValidationError('Book title must not be empty.')
        return title

    def clean_author(self):
        author = self.cleaned_data['author'].strip()
        if len(author) < 2:
            raise forms.ValidationError('Author name must not be empty.')
        return author

    def clean_isbn(self):
        raw = self.cleaned_data['isbn'].strip()
        validate_isbn(raw)
        return normalize_isbn(raw)

    def clean_edition(self):
        edition = self.cleaned_data['edition']
        if edition < 1 or edition > 50:
            raise forms.ValidationError('Edition must be between 1 and 50.')
        return edition

    def clean_copy_count(self):
        copies = self.cleaned_data['copy_count']
        if copies < 1 or copies > 100:
            raise forms.ValidationError('Copy count must be between 1 and 100.')
        return copies

    def clean_availability(self):
        status = self.cleaned_data['availability']
        valid_values = {choice[0] for choice in BookListing.AVAILABILITY_CHOICES}
        if status not in valid_values:
            raise forms.ValidationError('Select a valid availability status.')
        return status


class BorrowInquiryForm(forms.ModelForm):
    class Meta:
        model = BorrowInquiry
        fields = (
            'requester_name',
            'requester_email',
            'hostel_unit',
            'exchange_type',
            'borrow_days',
            'message',
        )
        widgets = {
            'borrow_days': forms.NumberInput(attrs={'min': '1', 'max': '30'}),
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Mention preferred handoff time or book you can offer in swap...'}),
        }

    def clean_requester_name(self):
        name = self.cleaned_data['requester_name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Please enter your name.')
        return name

    def clean_hostel_unit(self):
        unit = self.cleaned_data['hostel_unit'].strip()
        if len(unit) < 2:
            raise forms.ValidationError('Please enter your hostel block or room number.')
        return unit

    def clean_borrow_days(self):
        days = self.cleaned_data['borrow_days']
        if days < 1 or days > 30:
            raise forms.ValidationError('Borrow duration must be between 1 and 30 days.')
        return days

    def clean_message(self):
        msg = self.cleaned_data['message'].strip()
        if len(msg) < 10:
            raise forms.ValidationError('Please write a short note (at least 10 characters).')
        return msg
