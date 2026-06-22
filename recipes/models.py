# recipes/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator

class Category(models.Model):
    """Model for recipe categories like Breakfast, Lunch, Dinner"""
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    description = models.TextField(max_length=200, blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="FontAwesome icon class")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('recipes:category_detail', kwargs={'slug': self.slug})


class Tag(models.Model):
    """Model for recipe tags like Vegan, Gluten-Free, Quick"""
    name = models.CharField(max_length=30, unique=True)
    slug = models.SlugField(max_length=30, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('recipes:tag_detail', kwargs={'slug': self.slug})


class Recipe(models.Model):
    """Main Recipe model - the heart of our application"""
    
    # DIFFICULTY CHOICES
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    # Basic Information
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(max_length=500, help_text="Brief description of the recipe")
    
    # Recipe Content
    ingredients = models.TextField(help_text="List all ingredients with quantities")
    instructions = models.TextField(help_text="Step by step cooking instructions")
    cooking_time = models.PositiveIntegerField(help_text="Cooking time in minutes")
    servings = models.PositiveIntegerField(default=1, help_text="Number of servings")
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    
    # Media
    image = models.ImageField(upload_to='recipe_images/', blank=True, null=True)
    
    # Relationships
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='recipes')
    tags = models.ManyToManyField(Tag, blank=True, related_name='recipes')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']  # Newest first
        indexes = [
            models.Index(fields=['-created_at']),  # For faster queries
            models.Index(fields=['title']),
        ]

    def save(self, *args, **kwargs):
        """Auto-generate slug from title if not provided"""
        if not self.slug:
            self.slug = slugify(self.title)
            # Ensure unique slug
            original_slug = self.slug
            counter = 1
            while Recipe.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """URL to view this recipe"""
        return reverse('recipes:recipe_detail', kwargs={'slug': self.slug})
    
    def average_rating(self):
        """Calculate average rating for this recipe"""
        ratings = self.ratings.all()
        if ratings:
            total = sum(r.rating for r in ratings)
            return round(total / len(ratings), 1)
        return 0
    
    def total_ratings(self):
        """Count total ratings"""
        return self.ratings.count()
    
    def is_favorited_by(self, user):
        """Check if a user has favorited this recipe"""
        if user.is_authenticated:
            return self.favorites.filter(user=user).exists()
        return False
    
    def get_reading_time(self):
        """Estimate reading time in minutes"""
        total_words = len(self.ingredients.split()) + len(self.instructions.split())
        return max(1, total_words // 200)  # Average reading speed: 200 words/min


class Rating(models.Model):
    """Model for user ratings"""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['recipe', 'user']  # One rating per user per recipe
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.recipe.title}: {self.rating}★"


class Comment(models.Model):
    """Model for user comments"""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=True)  # For moderation

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username} - {self.recipe.title}: {self.content[:50]}..."


class Favorite(models.Model):
    """Model for user favorites"""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favorites')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['recipe', 'user']  # One favorite per user per recipe
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} ❤️ {self.recipe.title}"