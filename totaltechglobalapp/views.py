from django.shortcuts import render,redirect, get_object_or_404
from .models import ContactUs,Blog,Service,ClientTestimonial,PricePlan,NewsletterSubscription,BlogCategory,Banner,Consultation, MajorClient
from django.contrib import messages

from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.core.mail import send_mail, BadHeaderError
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage





# Create your views here.

# Home
def home_page(request):
    client_test_monials = ClientTestimonial.objects.all().order_by('id')  
    banners = Banner.objects.filter(is_active=True)
    service_list = Service.objects.all().order_by('id')
    major_clients = MajorClient.objects.filter(is_visible_home_page=True).order_by('id')
  # Assuming you have a MajorClient model
    
    context = {
        'client_test_monials': client_test_monials, 
        'banners': banners,
        'service_list': service_list,
        'major_clients': major_clients
    }
    return render(request, 'home/index.html', context)
    

# Our Services
def our_services(request):
    if request.method == 'POST':
        # Extract form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        message = request.POST.get('message')
        service_id = request.POST.get('service')

        missing_fields = []

        if not first_name:
            missing_fields.append('First Name')
        if not last_name:
            missing_fields.append('Last Name')
        if not email:
            missing_fields.append('Email')
        if not message:
            missing_fields.append('Message')
        if not service_id:
            missing_fields.append('Service')

        if missing_fields:
            error_message = "Please fill out the following required fields: " + ", ".join(missing_fields)
            messages.error(request, error_message)
            return redirect(request.META.get('HTTP_REFERER', 'contact_us'))

        try:
            service = Service.objects.get(id=service_id)
        except Service.DoesNotExist:
            messages.error(request, 'The selected service is not available.')
            return redirect(request.META.get('HTTP_REFERER', 'contact_us'))

        try:
            contact = ContactUs(
                first_name=first_name, 
                last_name=last_name, 
                email=email, 
                phone=phone, 
                message=message, 
                service=service
            )
            contact.save()

            # Compose email content
            subject = 'New Contact Form Submission'
            body = f"""
            New message received:
            Name: {first_name} {last_name}
            Email: {email}
            Phone: {phone}
            Service: {service.title}
            Message: {message}
            """

            # Admin email (replace with your desired recipient)
            admin_email = 'monirul89@gmail.com'

            try:
                # Send email to admin 
                print("DEFAULT_FROM_EMAIL: ", settings.DEFAULT_FROM_EMAIL)

                # Optional: Send confirmation email to user
                user_subject = "Thank you for contacting us"
                user_body = f"Hi {first_name},\n\nThank you for reaching out. We have received your message regarding '{service.title}' and will get back to you soon.\n\nBest regards,\nYour Company Team"
                send_mail(user_subject, user_body, settings.DEFAULT_FROM_EMAIL, [email])

            except BadHeaderError:
                messages.error(request, 'Invalid header found while sending email.')

            messages.success(request, 'Your message has been sent successfully!')

        except IntegrityError as e:
            messages.error(request, f'Error saving your data: {str(e)}')

        return redirect(request.META.get('HTTP_REFERER', 'contact_us'))

        # Fallback for GET request
        return redirect('contact_us')
    # Get all services from the database to display on the form
    services = Service.objects.all().order_by('id')
    return render(request, 'pages/our_services.html', {'services': services})
# Blogs
def blogs(request):

    blog_list = Blog.objects.filter(is_active=True, is_deleted=False).order_by('-created_at')

    return render(request, 'pages/blogs.html', {'blog_list': blog_list})


# Pricing
def pricing(request):
    
    price_plans = PricePlan.objects.all().order_by('created_at') 
    return render(request, 'pages/pricing.html', {'price_plans': price_plans})


# About Us
def about_us(request):
    
    return render(request, 'pages/about_us.html')


# Contact Us
def contact_us(request):
    if request.method == 'POST':
        # Extract form data from POST request
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')  # Optional field
        message = request.POST.get('message')

        # Create and save a new ContactUs instance
        contact = ContactUs(first_name=first_name, last_name=last_name, email=email, phone=phone, message=message)
        contact.save()

        # Add a success message
        messages.success(request, 'Your message has been sent successfully!')

        return redirect('contact_us')  # Redirect back to the contact page (or stay on the same page)
    
    return render(request, 'pages/contact_us.html')

#newsltter subscription
# Contact Us
def contact_us(request):
    if request.method == 'POST':
        # Extract form data from POST request
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')  # Optional field
        message = request.POST.get('message')

        # Create and save a new ContactUs instance
        contact = ContactUs(first_name=first_name, last_name=last_name, email=email, phone=phone, message=message)
        contact.save()
        messages.success(request, 'Your message has been sent successfully!')

        # Redirect back to the referring page (the page where the form was submitted)
        referer_url = request.META.get('HTTP_REFERER', 'contact_us')  # Default to 'contact_us' if no referer found
        return redirect(referer_url)
    
    return render(request, 'pages/contact_us.html')

#newsltter subscription
def news_letter(request):
    if request.method == 'POST':
        # Get the email from the form submission
        email = request.POST.get('email')

        # Save the email to the newsletter subscription model
        newsletter = NewsletterSubscription(email=email)
        newsletter.save()

        messages.success(request, 'You have successfully subscribed to the newsletter!')

        return redirect(request.META.get('HTTP_REFERER', '/')) 

#Blog detail
def blog_detail(request, category_slug, slug):
    category = get_object_or_404(BlogCategory, slug=category_slug)
    blog = get_object_or_404(Blog, slug=slug, category=category)
    # Fetch 3 random blogs from the same category, excluding the current blog
    similar_blogs = Blog.objects.filter(category=category).exclude(id=blog.id)[:3]
    
    return render(request, 'pages/blogs_details.html', {'blog': blog, 'similar_blogs': similar_blogs}) 
    
#consultation
def submit_consultation(request): 
  if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        messages= request.POST.get('message')

        # Save the consultation entry
        Consultation.objects.create(name=name, email=email, phone=phone,messages=messages)
        # Email details
        # subject = 'Consultation Request Received'
        # body = (
        #     f"Dear {name},\n\n"
        #     "Thank you for requesting a consultation. We will get back to you shortly.\n\n"
        #     "Details you submitted:\n"
        #     f"Name: {name}\n"
        #     f"Email: {email}\n"
        #     f"Phone: {phone}\n\n"
        #     "Best regards,\n"
        #     "Total Tech Global Team"
        # )

        # admin_email = 'monirul89@gmail.com'

        # try:
        #     # Send confirmation to user and CC to admin
        #     email_message = EmailMessage(
        #         subject=subject,
        #         body=body,
        #         from_email=settings.DEFAULT_FROM_EMAIL,
        #         to=[email],
        #         cc=[admin_email],
        #     )
        #     email_message.send(fail_silently=False)

        # except BadHeaderError:
        #     messages.error(request, 'Invalid header found while sending email.')
        #     return redirect('/')

        # messages.success(request, 'Your consultation request has been submitted successfully!')
        # return redirect('/')
       

#Service detail
def services_detail(request, slug):
    
    service = get_object_or_404(Service, slug=slug, is_active=True, is_deleted=False)
    
    similar_service = Service.objects.filter(
        is_active=True,
        is_deleted=False
    ).exclude(id=service.id).order_by('?')[:3]

    return render(request, 'pages/service_details.html', {
        'service': service,
        'similar_service': similar_service
    }) 
    
def mail_send_b(request):
    if request.method == 'POST':
        try:
            send_mail(
                subject='Test Email',
                message='Hello! This is an email from Django.',
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=['monirul89@gmail.com','mo7rul@gmail.com'],
                fail_silently=False,
            )

            messages.success(request, 'Email sent successfully!')

        except Exception as e:
            messages.error(request, f'Email sending failed: {e}')

        return redirect('home_page')

    return redirect('home_page')