from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import CandidateSignUpForm, SchoolSignUpForm, OfferLetterUploadForm, ResumeUpdateForm, PaymentScreenshotForm
from .models import Candidate, PaymentTransaction, SuccessStory, School, Interview, OfferLetter


# ==========================================
# 1. LANDING & STATIC INFORMATION VIEWS
# ==========================================
@require_GET
def landing_page(request):
    """Renders the main public landing page with success story cards."""
    success_stories = SuccessStory.objects.filter(is_published=True)
    return render(request, 'index.html', {
        'success_stories': success_stories,
        'registration_fee': settings.REGISTRATION_FEE,
    })


@require_GET
def terms(request):
    """Renders the public Terms & Conditions policy page."""
    return render(request, 'legal/terms.html')


@require_GET
def refund_policy(request):
    """Renders the public Refund Policy page."""
    return render(request, 'legal/refund.html')


@require_GET
def register_page(request):
    """Legacy registration redirecting directly to the Teacher Signup portal."""
    return redirect('core:candidate_signup')


# ==========================================
# 2. SECURE AUTHENTICATION FLOWS (LOGIN/LOGOUT)
# ==========================================
def login_view(request):
    """
    Unified sign-in portal for both Candidates and Schools.
    On authentication success, dynamically routes based on user profile type.
    """
    if request.user.is_authenticated:
        # If already signed in, bypass the login screen
        if hasattr(request.user, 'school_profile'):
            return redirect('core:school_dashboard')
        elif hasattr(request.user, 'candidate_profile'):
            return redirect('core:candidate_dashboard')
        return redirect('core:home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Signed in as {user.email}")
                
                # Check user profile and redirect appropriately
                if hasattr(user, 'school_profile'):
                    return redirect('core:school_dashboard')
                elif hasattr(user, 'candidate_profile'):
                    return redirect('core:candidate_dashboard')
                elif user.is_superuser:
                    return redirect('admin:index')
                return redirect('core:home')
        else:
            messages.error(request, "Invalid email address or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """Cleans up the active session and logs out the user."""
    auth_logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('core:home')


# ==========================================
# 3. REGISTRATION PORTALS (SIGNUP VIEWS)
# ==========================================
def candidate_signup(request):
    """
    Teacher Candidate Registration.
    Creates a new Django auth User and connects a corresponding Candidate record.
    """
    if request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        form = CandidateSignUpForm(request.POST, request.FILES)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            
            # 1. Create standard Django user (Email is used as username)
            user = User.objects.create_user(username=email, email=email, password=password)
            
            # 2. Bind candidate details to User record
            candidate = form.save(commit=False)
            candidate.user = user
            candidate.payment_status = False
            candidate.status = 'registered'
            candidate.save()

            # 3. Automatically sign in candidate
            auth_login(request, user)
            messages.success(request, "Registration successful! Welcome to Teach Connect.")
            return redirect('core:candidate_dashboard')
        else:
            messages.error(request, "Please fix the form errors below.")
    else:
        form = CandidateSignUpForm()

    return render(request, 'signup_candidate.html', {'form': form})


def school_signup(request):
    """
    Recruiting School Registration.
    Creates a new Django auth User and connects a corresponding School record.
    """
    if request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        form = SchoolSignUpForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            
            # 1. Create standard Django user
            user = User.objects.create_user(username=email, email=email, password=password)

            # 2. Bind School details to User record
            school = form.save(commit=False)
            school.user = user
            school.save()

            # 3. Automatically sign in school
            auth_login(request, user)
            messages.success(request, "School recruiter account registered successfully!")
            return redirect('core:school_dashboard')
        else:
            messages.error(request, "Please fix the form errors below.")
    else:
        form = SchoolSignUpForm()

    return render(request, 'signup_school.html', {'form': form})


# ==========================================
# 4. PRIVATE DASHBOARD HANDLERS
# ==========================================
@login_required
def candidate_dashboard(request):
    """Displays the teacher candidate's verification timeline and offers."""
    try:
        candidate = request.user.candidate_profile
    except Candidate.DoesNotExist:
        messages.error(request, "Access Denied. Teacher profile required.")
        return redirect('core:home')

    interviews = candidate.interviews.all()
    offers = candidate.offers.all()
    
    return render(request, 'candidate_dashboard.html', {
        'candidate': candidate,
        'interviews': interviews,
        'offers': offers,
        'resume_form': ResumeUpdateForm(instance=candidate),
        'payment_form': PaymentScreenshotForm(instance=candidate),
    })


@login_required
def school_dashboard(request):
    """
    Displays the directory of verified, paid teachers to recruiters.
    Supports queries by keyword, subject specialization, and minimum experience.
    """
    try:
        school = request.user.school_profile
    except School.DoesNotExist:
        messages.error(request, "Access Denied. School recruitment profile required.")
        return redirect('core:home')

    # Get only teachers with confirmed payments
    candidates = Candidate.objects.filter(payment_status=True)

    # Simple Search & Filters
    subject_filter = request.GET.get('subject', '')
    min_experience = request.GET.get('min_experience', '')
    search_query = request.GET.get('q', '')

    if subject_filter:
        candidates = candidates.filter(subject_specialization=subject_filter)
    
    if min_experience:
        try:
            candidates = candidates.filter(years_of_experience__gte=int(min_experience))
        except ValueError:
            pass

    if search_query:
        candidates = candidates.filter(
            Q(full_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )

    # Fetch interviews and offer letters for this school to bind to candidate instances
    school_interviews = school.interviews.all()
    interviews_dict = {i.candidate_id: i for i in school_interviews}

    school_offers = school.offers.all()
    offers_dict = {o.candidate_id: o for o in school_offers}

    for candidate in candidates:
        candidate.my_interview = interviews_dict.get(candidate.id)
        candidate.my_offer = offers_dict.get(candidate.id)

    return render(request, 'school_dashboard.html', {
        'school': school,
        'candidates': candidates,
        'subject_choices': Candidate.SUBJECT_CHOICES,
        'selected_subject': subject_filter,
        'selected_min_experience': min_experience,
        'search_query': search_query,
        'offer_form': OfferLetterUploadForm(),
    })


@login_required
@require_POST
def request_interview(request, candidate_id):
    """Creates an interview request for a teacher candidate from a school recruiter."""
    try:
        school = request.user.school_profile
    except School.DoesNotExist:
        messages.error(request, "Access Denied. Recruiter school account required.")
        return redirect('core:home')

    candidate = get_object_or_404(Candidate, pk=candidate_id)
    
    # Create or retrieve existing interview
    interview, created = Interview.objects.get_or_create(
        candidate=candidate,
        school=school,
        defaults={'status': 'requested'}
    )
    
    if created:
        messages.success(request, f"Interview requested for {candidate.full_name}! Our staff will schedule the Google Meet.")
    else:
        messages.info(request, "Interview has already been requested.")

    return redirect('core:school_dashboard')


@login_required
@require_POST
def upload_offer(request, candidate_id):
    """Handles uploading an offer letter PDF for a specific candidate."""
    try:
        school = request.user.school_profile
    except School.DoesNotExist:
        messages.error(request, "Access Denied. Recruiter school account required.")
        return redirect('core:home')

    candidate = get_object_or_404(Candidate, pk=candidate_id)
    form = OfferLetterUploadForm(request.POST, request.FILES)
    
    if form.is_valid():
        offer = form.save(commit=False)
        offer.candidate = candidate
        offer.school = school
        offer.save()
        
        # Mark candidate status as 'placed'
        candidate.status = 'placed'
        candidate.save()
        
        messages.success(request, f"Offer letter successfully uploaded for {candidate.full_name}!")
    else:
        messages.error(request, "Failed to upload offer letter. Please make sure you selected a valid PDF/Word document.")

    return redirect('core:school_dashboard')


def candidate_process(request):
    """Renders the detailed explanation page for Teacher Candidate recruitment process."""
    return render(request, 'process_candidate.html')


def school_process(request):
    """Renders the detailed explanation page for Recruiter School recruitment process."""
    return render(request, 'process_school.html')


@login_required
@require_POST
def update_resume(request):
    """Handles updating/editing candidate resume from the dashboard, resetting staff review state."""
    try:
        candidate = request.user.candidate_profile
    except Candidate.DoesNotExist:
        messages.error(request, "Access Denied.")
        return redirect('core:home')

    form = ResumeUpdateForm(request.POST, request.FILES, instance=candidate)
    if form.is_valid():
        # Reset staff review since a new resume is uploaded
        candidate.anonymized_resume = None
        form.save()
        messages.success(request, "Resume updated successfully! Our staff will review and anonymize it shortly.")
    else:
        messages.error(request, "Failed to update resume. Please upload a valid PDF/Word document.")

    return redirect('core:candidate_dashboard')


@login_required
@require_POST
def upload_payment(request):
    """Handles uploading payment screenshots for candidates."""
    try:
        candidate = request.user.candidate_profile
    except Candidate.DoesNotExist:
        messages.error(request, "Access Denied.")
        return redirect('core:home')

    form = PaymentScreenshotForm(request.POST, request.FILES, instance=candidate)
    if form.is_valid():
        form.save()
        messages.success(request, "Payment screenshot uploaded successfully! Teach Connect staff will review and confirm your payment shortly.")
    else:
        messages.error(request, "Failed to upload payment screenshot. Please upload a valid image file.")

    return redirect('core:candidate_dashboard')

