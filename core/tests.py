from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from core.models import Candidate, School, Interview, OfferLetter

class TeachConnectFlowTests(TestCase):
    def setUp(self):
        # Create standard test candidate user and profile
        self.candidate_user = User.objects.create_user(
            username='candidate@test.com', 
            email='candidate@test.com', 
            password='testpassword123'
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            full_name='Test Candidate',
            email='candidate@test.com',
            phone_number='1234567890',
            subject_specialization='mathematics',
            years_of_experience=3,
            qualification='B.Ed, B.Sc',
            age=28,
            status='registered'
        )

        # Create standard test school user and profile
        self.school_user = User.objects.create_user(
            username='school@test.com', 
            email='school@test.com', 
            password='testpassword123'
        )
        self.school = School.objects.create(
            user=self.school_user,
            school_name='Test International School',
            contact_person='Principal John',
            email='school@test.com',
            phone_number='9876543210',
            location='Bengaluru'
        )

    def test_candidate_dashboard_loads_cleanly_for_logged_in_candidate(self):
        self.client.login(username='candidate@test.com', password='testpassword123')
        response = self.client.get(reverse('core:candidate_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello, Test Candidate!')
        self.assertContains(response, 'Account Registered')
        self.assertContains(response, 'Online Interview')
        self.assertContains(response, 'Job Offer &amp; Placement')
        # Check that there are no payment buttons or Razorpay script links
        self.assertNotContains(response, 'razorpay')
        self.assertNotContains(response, 'Proceed to Pay')

    def test_school_dashboard_loads_cleanly_for_logged_in_school(self):
        # Set payment_status = True so that the candidate is visible on the school dashboard
        self.candidate.payment_status = True
        self.candidate.save()

        self.client.login(username='school@test.com', password='testpassword123')
        
        # 1. Assert Reviewing CV state displays because anonymized_resume is empty initially
        response = self.client.get(reverse('core:school_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test International School')
        self.assertContains(response, 'Test Candidate')
        self.assertContains(response, 'Reviewing CV')
        
        # Contact details should not be visible to school recruiters
        self.assertNotContains(response, 'candidate@test.com')
        self.assertNotContains(response, '1234567890')

        # 2. Add an anonymized resume and assert that CV Download link becomes visible
        sample_anon = SimpleUploadedFile("anon_resume.pdf", b"clean_content", content_type="application/pdf")
        self.candidate.anonymized_resume = sample_anon
        self.candidate.save()
        
        response = self.client.get(reverse('core:school_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Download CV')
        self.assertNotContains(response, 'Reviewing CV')

    def test_candidate_registration_creates_profile(self):
        sample_resume = SimpleUploadedFile("resume.pdf", b"file_content", content_type="application/pdf")
        sample_video = SimpleUploadedFile("demo.mp4", b"video_content", content_type="video/mp4")
        signup_data = {
            'full_name': 'New Teacher',
            'email': 'newteacher@test.com',
            'phone_number': '1122334455',
            'subject_specialization': 'science',
            'years_of_experience': 5,
            'qualification': 'M.Sc, B.Ed',
            'age': 30,
            'resume': sample_resume,
            'demo_video': sample_video,
            'password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        response = self.client.post(reverse('core:candidate_signup'), data=signup_data)
        # Should redirect to the candidate dashboard
        self.assertRedirects(response, reverse('core:candidate_dashboard'))
        
        # Verify candidate created with 'registered' status
        new_candidate = Candidate.objects.get(email='newteacher@test.com')
        self.assertEqual(new_candidate.status, 'registered')
        self.assertEqual(new_candidate.user.username, 'newteacher@test.com')

    def test_interview_request_flow(self):
        # Set payment_status = True for realistic testing state
        self.candidate.payment_status = True
        self.candidate.save()

        self.client.login(username='school@test.com', password='testpassword123')
        response = self.client.post(reverse('core:request_interview', args=[self.candidate.id]))
        self.assertRedirects(response, reverse('core:school_dashboard'))
        
        # Verify Interview object was created with status 'requested'
        interview = Interview.objects.get(candidate=self.candidate, school=self.school)
        self.assertEqual(interview.status, 'requested')

    def test_resume_update_flow(self):
        self.client.login(username='candidate@test.com', password='testpassword123')
        
        # Populate anonymized_resume beforehand
        self.candidate.anonymized_resume = SimpleUploadedFile("vetted.pdf", b"vetted_data")
        self.candidate.save()
        
        new_resume = SimpleUploadedFile("new_cv.pdf", b"new_cv_content", content_type="application/pdf")
        response = self.client.post(reverse('core:update_resume'), data={'resume': new_resume})
        
        self.assertRedirects(response, reverse('core:candidate_dashboard'))
        
        # Refresh from DB
        self.candidate.refresh_from_db()
        self.assertIsNotNone(self.candidate.resume)
        # Verify anonymized_resume is reset since the new CV needs re-vetting by staff
        self.assertFalse(self.candidate.anonymized_resume)

    def test_school_dashboard_filters_unpaid_candidates(self):
        # Log in as school recruiter
        self.client.login(username='school@test.com', password='testpassword123')
        
        # Candidate has payment_status=False initially (as setup in setUp)
        self.assertFalse(self.candidate.payment_status)
        
        # Get school dashboard
        response = self.client.get(reverse('core:school_dashboard'))
        self.assertEqual(response.status_code, 200)
        
        # Unpaid candidate should be completely hidden from the school recruiter's list
        self.assertNotContains(response, 'Test Candidate')
        
        # Change payment_status to True
        self.candidate.payment_status = True
        self.candidate.save()
        
        # Now unpaid filter is passed, so the candidate should be visible
        response = self.client.get(reverse('core:school_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Candidate')

    def test_payment_screenshot_upload_flow(self):
        # Log in as candidate
        self.client.login(username='candidate@test.com', password='testpassword123')
        
        # Check initial state
        self.assertFalse(self.candidate.payment_screenshot)
        
        # Post a mock screenshot (valid 1x1 pixel transparent GIF)
        gif_bytes = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff'
            b'\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00'
            b'\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
        )
        sample_screenshot = SimpleUploadedFile("screenshot.gif", gif_bytes, content_type="image/gif")
        response = self.client.post(reverse('core:upload_payment'), data={'payment_screenshot': sample_screenshot})
        
        # Should redirect back to candidate dashboard
        self.assertRedirects(response, reverse('core:candidate_dashboard'))
        
        # Refresh and assert screenshot was saved
        self.candidate.refresh_from_db()
        self.assertTrue(self.candidate.payment_screenshot)
        self.assertFalse(self.candidate.payment_status)  # Still false until approved by admin

