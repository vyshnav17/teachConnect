from django.db import models
from django.contrib.auth.models import User

# ==========================================
# 1. TEACHER (CANDIDATE) PROFILE MODEL
# ==========================================
class Candidate(models.Model):
    """
    Represents a teacher candidate profile.
    Linked 1-to-1 with Django's built-in User model for secure authentication.
    """
    SUBJECT_CHOICES = [
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('english', 'English'),
        ('social_studies', 'Social Studies'),
        ('kannada', 'Kannada'),
        ('hindi', 'Hindi'),
        ('physical_education', 'Physical Education'),
        ('computer_science', 'Computer Science'),
        ('primary', 'Primary (All Subjects)'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('registered', 'Account Registered'),
        ('interviewed', 'Online Interview'),
        ('placed', 'Job Offer & Placement'),
    ]

    # Authenticaton & Identification
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='candidate_profile', 
        null=True, 
        blank=True
    )
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)

    # Professional Details
    subject_specialization = models.CharField(max_length=50, choices=SUBJECT_CHOICES)
    years_of_experience = models.PositiveIntegerField()
    qualification = models.CharField(max_length=200, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)

    # Demo Screening Video & Resume
    resume = models.FileField(upload_to='resumes/', null=True, blank=False)
    demo_video = models.FileField(upload_to='demo_videos/', null=True, blank=False)
    anonymized_resume = models.FileField(upload_to='anonymized_resumes/', null=True, blank=True)

    # Hiring & Payment Progression Flags
    payment_status = models.BooleanField(default=False)
    payment_screenshot = models.ImageField(upload_to='payment_screenshots/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='registered')
    registration_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registration_date']

    def __str__(self):
        return f'{self.full_name} ({self.get_subject_specialization_display()})'


# ==========================================
# 2. SCHOOL PROFILE MODEL
# ==========================================
class School(models.Model):
    """
    Represents a hiring school/organization recruiter profile.
    Linked 1-to-1 with Django's built-in User model for secure authentication.
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='school_profile'
    )
    school_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    location = models.CharField(max_length=200)
    registration_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registration_date']

    def __str__(self):
        return self.school_name


# ==========================================
# 3. SUCCESS STORIES MODEL (LANDING PAGE)
# ==========================================
class SuccessStory(models.Model):
    """
    Testimonials/Success stories of candidates displayed on the homepage.
    """
    candidate_name = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    school_location = models.CharField(max_length=200)
    photo = models.ImageField(upload_to='success_stories/')
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ['-id']
        verbose_name_plural = 'Success stories'

    def __str__(self):
        return f'{self.candidate_name} — {self.school_location}'


# ==========================================
# 4. PAYMENT TRANSACTION LOGS MODEL
# ==========================================
class PaymentTransaction(models.Model):
    """
    Tracks Razorpay payments initiated/completed by candidates.
    """
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('pending', 'Pending'),
    ]

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    transaction_id = models.CharField(max_length=100, blank=True)
    razorpay_order_id = models.CharField(max_length=100, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.candidate.full_name} — {self.status} (₹{self.amount})'


# ==========================================
# 5. GOOGLE MEET INTERVIEWS MODEL
# ==========================================
class Interview(models.Model):
    """
    Represents an interview scheduled by Teach Connect staff.
    """
    STATUS_CHOICES = [
        ('requested', 'Interview Requested'),
        ('scheduled', 'Google Meet Scheduled'),
        ('completed', 'Interview Completed'),
    ]

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='interviews')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='interviews')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    meeting_link = models.URLField(blank=True, default='')
    scheduled_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_time', '-created_at']

    def __str__(self):
        return f'{self.candidate.full_name} with {self.school.school_name} — {self.status}'


# ==========================================
# 6. OFFER LETTERS MODEL
# ==========================================
class OfferLetter(models.Model):
    """
    Stores offer letter PDF documents uploaded by recruiter schools.
    """
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='offers')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='offers')
    letter_file = models.FileField(upload_to='offer_letters/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'Offer Letter to {self.candidate.full_name} from {self.school.school_name}'
