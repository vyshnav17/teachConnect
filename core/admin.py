from django.contrib import admin

from .models import Candidate, School, PaymentTransaction, SuccessStory, Interview, OfferLetter


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = (
        'full_name',
        'email',
        'phone_number',
        'subject_specialization',
        'years_of_experience',
        'qualification',
        'age',
        'anonymized_resume',
        'payment_status',
        'payment_screenshot',
        'status',
        'registration_date',
    )
    search_fields = ('full_name', 'email', 'phone_number', 'qualification')
    list_filter = ('payment_status', 'status', 'subject_specialization', 'registration_date')
    readonly_fields = ('registration_date',)


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = (
        'school_name',
        'contact_person',
        'email',
        'phone_number',
        'location',
        'registration_date',
    )
    search_fields = ('school_name', 'contact_person', 'email', 'location')
    list_filter = ('location', 'registration_date')
    readonly_fields = ('registration_date',)


@admin.register(SuccessStory)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ('candidate_name', 'subject', 'school_location', 'is_published')
    list_filter = ('is_published', 'subject')
    search_fields = ('candidate_name', 'school_location')


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'transaction_id', 'amount', 'status', 'timestamp')
    list_filter = ('status', 'timestamp')
    search_fields = ('transaction_id', 'razorpay_order_id', 'candidate__full_name')
    readonly_fields = ('timestamp',)


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'school', 'status', 'scheduled_time', 'meeting_link')
    list_filter = ('status', 'scheduled_time')
    search_fields = ('candidate__full_name', 'school__school_name', 'meeting_link')


@admin.register(OfferLetter)
class OfferLetterAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'school', 'letter_file', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('candidate__full_name', 'school__school_name')
