from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import FacePrediction

@admin.register(FacePrediction)
class FacePredictionAdmin(admin.ModelAdmin):
    # ✅ What to display in the admin list
    list_display = [
        'image_thumbnail', 
        'face_shape', 
        'user_ip', 
        'timestamp', 
        'view_full_image'
    ]
    
    # ✅ Add filters to the right sidebar
    list_filter = ['face_shape', 'timestamp']
    
    # ✅ Add search functionality
    search_fields = ['face_shape', 'user_ip']
    
    # ✅ Order by newest first
    ordering = ['-timestamp']
    
    # ✅ How many items per page
    list_per_page = 20
    
    # ✅ Fields to show when viewing/editing individual records
    fields = ['photo', 'face_shape', 'user_ip', 'timestamp']
    
    # ✅ Make timestamp read-only
    readonly_fields = ['timestamp']
    
    def image_thumbnail(self, obj):
        """Display small thumbnail in the list view"""
        if obj.photo:
            return format_html(
                '<img src="{}" width="50" height="50" style="border-radius: 5px; object-fit: cover;" />',
                obj.photo.url
            )
        return "No Image"
    image_thumbnail.short_description = "Photo"
    
    def view_full_image(self, obj):
        """Add a link to view full-size image"""
        if obj.photo:
            return format_html(
                '<a href="{}" target="_blank" style="color: #007cba; text-decoration: none;">🔍 View Full</a>',
                obj.photo.url
            )
        return "No Image"
    view_full_image.short_description = "Full Image"
    
    def get_readonly_fields(self, request, obj=None):
        """Make fields read-only when editing existing records"""
        if obj:  # Editing existing object
            return self.readonly_fields + ['photo', 'face_shape', 'user_ip']
        return self.readonly_fields