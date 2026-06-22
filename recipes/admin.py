# recipes/admin.py
from django.contrib import admin
from .models import Category, Tag, Recipe, Rating, Comment, Favorite

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    ordering = ['name']

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'difficulty', 
                    'cooking_time', 'created_at', 'is_published', 'views']
    list_filter = ['difficulty', 'is_published', 'category', 'tags', 'created_at']
    search_fields = ['title', 'description', 'ingredients', 'instructions']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['views', 'created_at', 'updated_at']
    autocomplete_fields = ['author', 'category', 'tags']
    list_editable = ['is_published']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'image')
        }),
        ('Recipe Details', {
            'fields': ('ingredients', 'instructions', 'cooking_time', 
                      'servings', 'difficulty')
        }),
        ('Categories & Tags', {
            'fields': ('category', 'tags')
        }),
        ('Author & Publishing', {
            'fields': ('author', 'is_published')
        }),
        ('Metadata', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)  # Collapsible section
        }),
    )

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['recipe__title', 'user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'user', 'content_preview', 'created_at', 'is_approved']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['content', 'user__username', 'recipe__title']
    actions = ['approve_comments']
    
    def content_preview(self, obj):
        """Show truncated content in list view"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

    def approve_comments(self, request, queryset):
        """Admin action to approve multiple comments"""
        queryset.update(is_approved=True)
    approve_comments.short_description = "Approve selected comments"

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipe', 'added_at']
    search_fields = ['user__username', 'recipe__title']
    readonly_fields = ['added_at']