from django.shortcuts import render, redirect, get_object_or_404
from .models import ContactUs, Blog, Inquiry, Service, ClientTestimonial, PricePlan, NewsletterSubscription, BlogCategory, Banner, Consultation, MajorClient, Gallery
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.core.mail import send_mail
from django.core.mail.message import BadHeaderError
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
import logging
from django.shortcuts import redirect, render
from django.urls import reverse

logger = logging.getLogger(__name__)


# Home
def home(request):
    client_test_monials = ClientTestimonial.objects.all().order_by('id')  
    banners = Banner.objects.filter(is_active=True)
    service_list = Service.objects.all().order_by('id')
    major_clients = MajorClient.objects.filter(is_visible_home_page=True).order_by('id')
    galleries = Gallery.objects.filter(is_active=True).order_by('-created_at')[:4]
  # Assuming you have a MajorClient model    

    context = {
        'client_test_monials': client_test_monials,
        'banners': banners,
        'service_list': service_list,
        'major_clients': major_clients,
        'galleries': galleries
    }

    return render(request, 'home/index.html', context)


# Gallery
def gallery(request):
    galleries = Gallery.objects.filter(is_active=True).order_by('-created_at')
    thumbnail_galleries = galleries
    
    context = {
            'thumbnail_galleries': thumbnail_galleries,
            'galleries': galleries,
        }
    return render(request, 'gallery/gallery.html', context)


# About us
# def about_us(request):
#     galleries = About.objects.filter()
    
#     context = {
#             'about': About,
#         }
#     return render(request, 'gallery/gallery.html', context)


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

            subject = 'New Contact Form Submission'
            body = f""" New message received:
            Name: {first_name} {last_name}
            Email: {email}
            Phone: {phone}
            Service: {service.title}
            Message: {message}
            """
            # Admin email (replace with your desired recipient)
            admin_email = 'monirul89@gmail.com'

            try:
                print("DEFAULT_FROM_EMAIL: ", settings.DEFAULT_FROM_EMAIL)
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
        return redirect('contact_us')  

    return render(request, 'pages/contact_us.html')

# Contact Us

# def contact_us(request):
#     if request.method == 'POST':

#         first_name = request.POST.get('first_name')
#         last_name = request.POST.get('last_name')
#         email = request.POST.get('email')
#         phone = request.POST.get('phone', '')  # Optional field
#         message = request.POST.get('message')

#         contact = ContactUs(first_name=first_name, last_name=last_name, email=email, phone=phone, message=message)

#         contact.save()

#         messages.success(request, 'Your message has been sent successfully!')
#         referer_url = request.META.get('HTTP_REFERER', 'contact_us') 

#         return redirect(referer_url)    

#     return render(request, 'pages/contact_us.html')


# newsltter subscription
def news_letter(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        newsletter = NewsletterSubscription(email=email)
        newsletter.save()
        messages.success(request, 'You have successfully subscribed to the newsletter!')
        return redirect(request.META.get('HTTP_REFERER', '/')) 

# Blog detail


def blog_detail(request, category_slug, slug):
    category = get_object_or_404(BlogCategory, slug=category_slug)
    blog = get_object_or_404(Blog, slug=slug, category=category)
    similar_blogs = Blog.objects.filter(category=category).exclude(id=blog.id)[:3]    

    return render(request, 'pages/blogs_details.html', {'blog': blog, 'similar_blogs': similar_blogs}) 


# consultation
def submit_consultation(request): 
  if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        messages = request.POST.get('message')

        # Save the consultation entry
        Consultation.objects.create(name=name, email=email, phone=phone, messages=messages)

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


# Service detail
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
    if request.method != "POST":
        return redirect(f"{reverse('home')}#contact")

    name = request.POST.get("name")
    phone = request.POST.get("phone")
    email = request.POST.get("email")
    service = request.POST.get("service")
    message_text = request.POST.get("message")

    # Basic server-side validation
    if not all([name, phone, email, service, message_text]):
        messages.error(request, "Please fill in all required fields.")
        return redirect(request.META.get("HTTP_REFERER", "/"))

    # 1. Save to Database
    inquiry = Inquiry.objects.create(
        name=name,
        phone=phone,
        email=email,
        service=service,
        message=message_text,
    )

    service_display = inquiry.get_service_display()
    admin_recipients = ["mo7rul@gmail.com"]
    from_addr = settings.DEFAULT_FROM_EMAIL

    admin_subject = f"New Inquiry: {service_display} from {name}"
    admin_plain_body = (
        f"Name: {name}\n"
        f"Phone: {phone}\n"
        f"Email: {email}\n"
        f"Service: {service_display}\n"
        f"Message: {message_text}"
    )

    user_subject = f"Thank you, {name}!"
    user_plain_body = (
        f"Thank you, {name}! Your registration for {service_display} has been "
        f"successfully submitted. We will contact you soon."
    )

    email_context = {
        "name": name,
        "phone": phone,
        "email": email,
        "service": service_display,
        "message": message_text,
        "inquiry": inquiry,
    }

    admin_html_message = render_to_string("emails/inquiry_admin.html", email_context)
    user_html_message = render_to_string("emails/inquiry_user.html", email_context)
    
    print("DEBUG FORM DATA:", {
            "name": name,
            "phone": phone,
            "email": email,
            "service": service_display,
            "message": message_text,
        })
    print("DEBUG ADMIN HTML:", admin_html_message)

    try:
        admin_sent = send_mail(
            subject=admin_subject,
            message=admin_plain_body,
            from_email=from_addr,
            recipient_list=admin_recipients,
            html_message=admin_html_message,
            fail_silently=False,
        )

        user_sent = send_mail(
            subject=user_subject,
            message=user_plain_body,
            from_email=from_addr,
            recipient_list=[email],
            html_message=user_html_message,
            fail_silently=False,
        )

    except Exception as e:
        logger.exception("Failed to send GSSL website inquiry email.")
        messages.error(request, f"Error: {e}")
    else:
        if user_sent or admin_sent:
            messages.success(request, "Thank you. Your inquiry has been sent.")
        else:
            messages.error(request, "Email backend did not send the message.")

    return redirect(f"{reverse('home')}#contact")

# def mail_send_b(request):
#     name = request.POST.get("name")
#     phone = request.POST.get("phone")
#     email = request.POST.get("email")
#     service = request.POST.get("service")
#     message = request.POST.get("message")    

#     if request.method == "POST":
#         name = request.POST.get("name")
#         phone = request.POST.get("phone")
#         email = request.POST.get("email")
#         service = request.POST.get("service")
#         message_text = request.POST.get("message")
        
#     if not all([name, phone, email, service, message_text]):
#         messages.error(request, "Please fill in all required fields.")
#         return redirect(request.META.get("HTTP_REFERER", "/"))

#     # 1. Save to Database
#     inquiry = Inquiry.objects.create(
#         name=name,
#         phone=phone,
#         email=email,
#         service=service,
#         message=message_text,
#     )

#     subject = f"New Inquiry: {inquiry.get_service_display()} from {name}"

#     try:

#         sent_count = send_mail(
#             subject=subject,
#             message=name + "\n" + phone + "\n" + email + "\n" + service + "\n" + message,
#             from_email="monirul89@gmail.com",
#             recipient_list=["mo7rul@gmail.com", "monir7team@gmail.com", ],
#             fail_silently=False,
#         )

#         sent_count = send_mail(
#             subject=f"Thank you, {name}!",
#             message=f'Thank you, {name}! Your registration for {service} has been' + ' successfully submitted. We will contact you soon.',
#             from_email="monirul89@gmail.com",
#             recipient_list=[email],
#             fail_silently=False,
#         )

#     except Exception as e:
#         logger.exception("Failed to send GSSL website inquiry email.")
#         messages.error(request, f"Error: {e}")
#     else:
#         if sent_count:
#             messages.success(request, "Thank you. Your inquiry has been sent.")
#         else:
#             messages.error(request, "Email backend did not send the message.")

#     return redirect(f"{reverse('home')}#contact")

