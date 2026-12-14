from django.db import models
from django.utils.text import slugify
from django.core.exceptions import ValidationError
import re
from django.contrib.auth.models import User
from django.conf import settings
from django.utils import timezone
import os

# from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField
from django.core.exceptions import ValidationError
import json
from django.db import models


class Article(models.Model):
    title = models.CharField('Title', max_length=200)
    # text = CKEditor5Field('Text', config_name='extends')
    text = RichTextUploadingField()


# Service Model
class Service(models.Model):
    title = models.CharField(max_length=200)
    short_description = models.CharField(max_length=300, blank=True, null=True)
    # description = RichTextField()  # CKEditor field for rich text input
    # description = CKEditor5Field('Content', config_name='default')
    description = RichTextUploadingField()
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Added price field
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="totaltech_services",
    )

    is_active = models.BooleanField(default=True)  
    is_deleted = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    slug = models.SlugField(max_length=255, unique=True, blank=True)  # SEO-friendly URL
    # SEO fields
    meta_title = models.CharField(max_length=70, blank=True, null=True)
    meta_description = models.CharField(max_length=160, blank=True, null=True)
    meta_keywords = models.CharField(max_length=255, blank=True, null=True)  # Optional
    canonical_url = models.URLField(blank=True, null=True)  # Optional
    meta_image = models.ImageField(upload_to='service_seo_images/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super(Service, self).save(*args, **kwargs)
        
    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


class ContactUs(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    service = models.ForeignKey(Service, on_delete=models.CASCADE, null=True, blank=True)  # Link to User model

    def clean(self):
        # Validate phone number format (optional pattern)
        if self.phone and not re.match(r'^\+?1?\d{9,15}$', self.phone):
            raise ValidationError({'phone': 'Phone number must be in the format: "+999999999". Up to 15 digits allowed.'})

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"


# Newsltter subsciption
class NewsletterSubscription(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True) 
    is_deleted = models.BooleanField(default=False) 

    def __str__(self):
        return self.email


class BlogCategory(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.CharField(max_length=500, blank=True, null=True)
    is_active = models.BooleanField(default=True)  # Indicates if the blog is active
    is_deleted = models.BooleanField(default=False) 

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)


# Blog Model
class Blog(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True) 
    short_description = models.CharField(max_length=300, blank=True, null=True)
    # description = RichTextField()  # CKEditor field for rich text input
    # description = CKEditor5Field('Content', config_name='default')
    description = RichTextUploadingField()
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    banner_image = models.ImageField(upload_to='blog_banners/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="totaltech_blogs",
    )

    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[('draft', 'Draft'), ('published', 'Published')], default='draft')
    is_active = models.BooleanField(default=True)  # Indicates if the blog is active
    is_deleted = models.BooleanField(default=False) 
       # SEO fields

    meta_title = models.CharField(max_length=70, blank=True, null=True)
    meta_description = models.CharField(max_length=160, blank=True, null=True)
    meta_keywords = models.CharField(max_length=255, blank=True, null=True)  # Optional
    canonical_url = models.URLField(blank=True, null=True)  # Optional
    meta_image = models.ImageField(upload_to='blog_seo_images/', blank=True, null=True)
    # Method to generate slug from title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']  


# Client testimonials
class ClientTestimonial(models.Model):
    name = models.CharField(max_length=200)  # Field for the client's name
    message = models.TextField()  # Field for the client's message
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])  # Rating between 1 and 5
    image = models.ImageField(upload_to='client_images/', blank=True, null=True)  # Field for the client's image

    def __str__(self):

        return self.name

    class Meta:
        ordering = ['-rating']  # Optional: order testimonials by rating


# Price Plan
class PricePlan(models.Model):
    title = models.CharField(max_length=200)
    short_description = models.CharField(max_length=300, blank=True, null=True)
    # description = RichTextField()  # CKEditor field for rich text input
    # description = CKEditor5Field('Content', config_name='default')
    description = RichTextUploadingField()
    image = models.FileField(upload_to='price_plan_images/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="totaltech_price_plans",
    )

    def __str__(self):

        return self.title

    class Meta:
        ordering = ['-created_at']
        

# Global SEO
class SEO(models.Model):
    page_slug = models.SlugField(unique=True)  # e.g., 'home', 'about', 'services'
    meta_title = models.CharField(max_length=70, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    meta_keywords = models.CharField(max_length=255, blank=True, null=True)
    canonical_url = models.URLField(blank=True, null=True)
    meta_image = models.ImageField(upload_to='seo_images/', blank=True, null=True)
    json_ld = models.TextField(blank=True, null=True, help_text="Paste valid JSON-LD structured data")

    def __str__(self):
        return self.page_slug    

    def clean(self):
        # Optional: validate that json_ld is proper JSON
        if self.json_ld:
            try:
                json.loads(self.json_ld)

            except ValueError:
                raise ValidationError({'json_ld': 'Invalid JSON format'})    


# Banner
ALLOWED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
ALLOWED_VIDEO_EXTENSIONS = ['.mp4']


def validate_banner_file(file):
    ext = os.path.splitext(file.name)[1].lower()
    
    if ext not in ALLOWED_IMAGE_EXTENSIONS + ALLOWED_VIDEO_EXTENSIONS:
        raise ValidationError('Unsupported file extension.')


class Banner(models.Model):
    title = models.CharField(max_length=100, blank=True)
    desktop_file = models.FileField(upload_to='banners/', validators=[validate_banner_file])
    mobile_file = models.FileField(upload_to='banners/', validators=[validate_banner_file])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_file_type(self, file_field):
        ext = os.path.splitext(file_field.name)[1].lower()
        if ext in ALLOWED_VIDEO_EXTENSIONS:
            return 'video'

        return 'image'

    def __str__(self):
        return self.title or "Banner"


class Gallery(models.Model):
    title = models.CharField(max_length=100, blank=True)
    desktop_file = models.FileField(upload_to='gallery/', validators=[validate_banner_file])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_file_type(self, file_field):
        if not file_field or not file_field.name:
            return ''
        ext = os.path.splitext(file_field.name)[1].lower()
        if ext in ALLOWED_VIDEO_EXTENSIONS:
            return 'video'
        return 'image'

    def __str__(self):
        return self.title or "Gallery"

    @property
    def status(self):
        return "active" if self.is_active else "inactive"
    

# Booking Slot
class Consultation(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)  # Automatically sets on creation

    def __str__(self):
        return f"{self.name} ({self.email})"    

# Major Clients


class MajorClient(models.Model):
    name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='major_clients/', blank=True, null=True)
    website_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_visible_home_page = models.BooleanField(default=True)  # Indicates if the client is active
    is_deleted = models.BooleanField(default=False) 

    def __str__(self):
        return self.name


# Inquiry
class Inquiry(models.Model):
    SERVICE_CHOICES = [
        ("corporate", "Corporate Security"),
        ("industrial", "Industrial Security"),
        ("commercial", "Commercial Security"),
        ("residential", "Residential Security"),
        ("event", "Event & Special Security"),
    ]

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    email = models.EmailField(max_length=100)
    service = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    message = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)


def __str__(self):
    return f"{self.name} - {self.get_service_display()} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
