from django.contrib import admin
import os
from django import forms
from django.utils.html import format_html
from .models import ContactUs, Blog, Service, ClientTestimonial, PricePlan, Gallery, SEO, BlogCategory, NewsletterSubscription,Banner,Consultation, MajorClient


@admin.register(SEO)
class SEOAdmin(admin.ModelAdmin):
    list_display = ('page_slug', 'meta_title', 'canonical_url')
    search_fields = ('page_slug', 'meta_title')


@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'phone', 'message')
    search_fields = ('first_name', 'last_name', 'email')

class ServiceAdminForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ServiceAdminForm, self).__init__(*args, **kwargs)
        if 'image' in self.fields:
            self.fields['image'].help_text = '📌 Accepted formats: JPG, PNG. Recommended size: 321x321px. Max size: 100kb.'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    form = ServiceAdminForm
    list_display = ('title', 'short_description', 'created_at', 'created_by', 'price')
    search_fields = ('title', 'short_description', 'created_by__username')
    list_filter = ('created_at',)

@admin.register(ClientTestimonial)
class ClientTestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'rating', 'message', 'image')  # Display these fields in the admin panel
    search_fields = ('name', 'message')  # Make the name and message searchable
    list_filter = ('rating',)  # Optionally, you can filter by rating

@admin.register(PricePlan)
class PricePlanAdmin(admin.ModelAdmin):
    list_display = ('title', 'short_description', 'created_at', 'created_by')  # Fields to display in the list view
    search_fields = ('title', 'short_description')  # Add search functionality for these fields
    list_filter = ('created_at',)  # Add filter options (e.g., by creation date)

class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'status', 'is_active', 'is_deleted', 'created_at', 'created_by')
    list_filter = ('status', 'is_active', 'is_deleted', 'category')
    search_fields = ('title', 'slug', 'meta_title', 'meta_description')  # Extended for SEO search
    prepopulated_fields = {'slug': ('title',)}

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'short_description', 'description', 'category', 'status', 'created_by')
        }),

        ('Images', {
            'fields': ('image', 'banner_image')
        }),

        ('SEO Settings', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords', 'canonical_url', 'meta_image'),
            'classes': ('collapse',)  # Optional: collapsible section
        }),

        ('Advanced Options', {
            'fields': ('is_active', 'is_deleted'),
            'classes': ('collapse',)
        }),
    )

admin.site.register(Blog, BlogAdmin)

admin.site.register(BlogCategory)

#Banner admin
class BannerAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'created_at', 'desktop_file_type', 'mobile_file_type']
    list_filter = ['is_active', 'created_at']
    readonly_fields = ['desktop_file_preview', 'mobile_file_preview']

    def desktop_file_type(self, obj):
        return obj.get_file_type(obj.desktop_file)
    
    desktop_file_type.short_description = 'Desktop Type'

    def mobile_file_type(self, obj):
        return obj.get_file_type(obj.mobile_file)

    mobile_file_type.short_description = 'Mobile Type'

    def desktop_file_preview(self, obj):
        ext = os.path.splitext(obj.desktop_file.name)[1].lower()
        if ext == '.mp4':
            return f'<video width="200" autoplay loop muted><source src="{obj.desktop_file.url}" type="video/mp4"></video>'

        return f'<img src="{obj.desktop_file.url}" width="200" />'

    desktop_file_preview.allow_tags = True
    desktop_file_preview.short_description = 'Desktop Preview'

    def mobile_file_preview(self, obj):
        ext = os.path.splitext(obj.mobile_file.name)[1].lower()
        if ext == '.mp4':
            return f'<video width="200" autoplay loop muted><source src="{obj.mobile_file.url}" type="video/mp4"></video>'

        return f'<img src="{obj.mobile_file.url}" width="200" />'
    
    mobile_file_preview.allow_tags = True
    mobile_file_preview.short_description = 'Mobile Preview'

    class Media:
        css = {
            'all': ('admin/css/custom.css',)  # Optional: your custom styling
        }

admin.site.register(Banner, BannerAdmin)


#Gallery admin
class GalleryAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'is_active',
        'created_at',
        'desktop_file',
        'desktop_file_type',
        'mobile_file_type',
    ]
    list_filter = ['is_active', 'created_at']
    readonly_fields = ['desktop_file_preview', 'mobile_file_preview']

    def desktop_file_type(self, obj):
        return obj.get_file_type(obj.desktop_file)

    desktop_file_type.short_description = 'Desktop Type'

    def mobile_file_type(self, obj):
        return obj.get_file_type(obj.mobile_file)

    mobile_file_type.short_description = 'Mobile Type'

    def desktop_file(self, obj):
        if obj and obj.thumb_image:
            return format_html(
                '<img src="{}" width="70" height="70" '
                'style="object-fit:cover;border-radius:5px;">',
                obj.thumb_image.url,
            )
        return 'Thumbnail will generate automatically'

    desktop_file.short_description = 'Desktop Thumbnail'

    def desktop_file_preview(self, obj):
        if not obj or not obj.desktop_file:
            return 'No desktop file uploaded'

        ext = os.path.splitext(obj.desktop_file.name)[1].lower()
        if ext == '.mp4':
            return format_html(
                '<video width="70" autoplay loop muted '
                'style="max-width:70px;height:auto;border-radius:5px;">'
                '<source src="{}" type="video/mp4"></video>',
                obj.desktop_file.url,
            )

        return format_html(
            '<img src="{}" width="70" '
            'style="max-width:70px;height:auto;border-radius:5px;">',
            obj.desktop_file.url,
        )

    desktop_file_preview.short_description = 'Desktop Preview'

    def mobile_file_preview(self, obj):
        if not obj or not obj.mobile_file:
            return 'No mobile file uploaded'

        ext = os.path.splitext(obj.mobile_file.name)[1].lower()
        if ext == '.mp4':
            return format_html(
                '<video width="70" autoplay loop muted '
                'style="max-width:70px;height:auto;border-radius:5px;">'
                '<source src="{}" type="video/mp4"></video>',
                obj.mobile_file.url,
            )

        return format_html(
            '<img src="{}" width="70" '
            'style="max-width:70px;height:auto;border-radius:5px;">',
            obj.mobile_file.url,
        )

    mobile_file_preview.short_description = 'Mobile Preview'

    class Media:
        css = {
            'all': ('admin/css/custom.css',)
        }


admin.site.register(Gallery, GalleryAdmin)


#consultation
@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'created_at')


#Major Clients
@admin.register(MajorClient)
class MajorClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'logo_preview', 'website_url', 'is_active', 'is_visible_home_page', 'is_deleted')
    search_fields = ('name', 'website_url')
    list_filter = ('is_active', 'is_visible_home_page', 'is_deleted')

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:contain;" />', obj.logo.url)
        return "-"

    logo_preview.short_description = 'Logo'

