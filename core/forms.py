from django import forms
from django.contrib.auth.models import User
from .models import Candidate, School, OfferLetter

# Helper CSS class for sleek Tailwind form inputs
INPUT_CSS = (
    "w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-slate-800 "
    "shadow-sm transition focus:border-brand-600 focus:bg-white focus:outline-none "
    "focus:ring-2 focus:ring-brand-600/10 placeholder-slate-400 text-sm"
)

# ==========================================
# 1. TEACHER (CANDIDATE) SIGNUP FORM
# ==========================================
class CandidateSignUpForm(forms.ModelForm):
    """
    Form for registering a new Teacher.
    Includes custom password credentials inputs and demo video upload.
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS, 'placeholder': 'Minimum 8 characters'})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS, 'placeholder': 'Confirm password'})
    )

    class Meta:
        model = Candidate
        fields = [
            'full_name', 
            'email', 
            'phone_number', 
            'subject_specialization', 
            'years_of_experience',
            'qualification',
            'age',
            'resume',
            'demo_video'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'Full name'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CSS, 'placeholder': 'you@email.com'}),
            'phone_number': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': '+91 XXXXX XXXXX'}),
            'subject_specialization': forms.Select(attrs={'class': INPUT_CSS}),
            'years_of_experience': forms.NumberInput(attrs={'class': INPUT_CSS, 'min': 0, 'max': 50, 'placeholder': 'Experience (years)'}),
            'qualification': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. B.Ed, M.Sc in Mathematics'}),
            'age': forms.NumberInput(attrs={'class': INPUT_CSS, 'min': 18, 'max': 100, 'placeholder': 'Age'}),
            'resume': forms.FileInput(attrs={'class': INPUT_CSS, 'accept': '.pdf,.doc,.docx'}),
            'demo_video': forms.FileInput(attrs={'class': INPUT_CSS, 'accept': 'video/*'}),
        }

    def clean_email(self):
        # Ensure email is not already taken by another user
        email = self.cleaned_data.get('email')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        # Validate that both passwords match perfectly
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        
        if password and len(password) < 8:
            self.add_error('password', "Password must be at least 8 characters long.")

        return cleaned_data


# ==========================================
# 2. SCHOOL RECRUITER SIGNUP FORM
# ==========================================
class SchoolSignUpForm(forms.ModelForm):
    """
    Form for registering a new School recruitment coordinator.
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS, 'placeholder': 'Minimum 8 characters'})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS, 'placeholder': 'Confirm password'})
    )

    class Meta:
        model = School
        fields = ['school_name', 'contact_person', 'email', 'phone_number', 'location']
        widgets = {
            'school_name': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'School/institution name'}),
            'contact_person': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'Coordinator name'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CSS, 'placeholder': 'recruitment@school.com'}),
            'phone_number': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': '+91 XXXXX XXXXX'}),
            'location': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'City, Karnataka'}),
        }

    def clean_email(self):
        # Ensure email is not already taken by another user
        email = self.cleaned_data.get('email')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        # Validate that both passwords match perfectly
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")

        if password and len(password) < 8:
            self.add_error('password', "Password must be at least 8 characters long.")

        return cleaned_data


# ==========================================
# 3. OFFER LETTER UPLOAD FORM
# ==========================================
class OfferLetterUploadForm(forms.ModelForm):
    """
    Form for uploading a candidate offer letter PDF from recruiter schools.
    """
    class Meta:
        model = OfferLetter
        fields = ['letter_file']
        widgets = {
            'letter_file': forms.FileInput(attrs={'class': INPUT_CSS, 'accept': '.pdf,.doc,.docx'}),
        }


# ==========================================
# 4. RESUME UPDATE FORM
# ==========================================
class ResumeUpdateForm(forms.ModelForm):
    """
    Form for updating/editing the candidate's CV on the dashboard.
    """
    class Meta:
        model = Candidate
        fields = ['resume']
        widgets = {
            'resume': forms.FileInput(attrs={'class': INPUT_CSS, 'accept': '.pdf,.doc,.docx'}),
        }


# ==========================================
# 5. PAYMENT SCREENSHOT UPLOAD FORM
# ==========================================
class PaymentScreenshotForm(forms.ModelForm):
    """
    Form for uploading candidate manual payment transaction screenshots.
    """
    class Meta:
        model = Candidate
        fields = ['payment_screenshot']
        widgets = {
            'payment_screenshot': forms.FileInput(attrs={'class': INPUT_CSS, 'accept': 'image/*'}),
        }

