# accounts/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse

from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm

def register(request):
    """
    Handle user registration
    """
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Log the user in immediately after registration
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user)
            
            messages.success(request, f'Account created for {username}! Welcome to RecipeHub! 🎉')
            return redirect('recipes:recipe_list')
    else:
        form = UserRegisterForm()
    
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile(request):
    """
    Display user profile with their recipes and statistics
    """
    user = request.user
    recipes = user.recipes.all()
    favorites = user.favorites.all()
    comments = user.comments.all()
    
    context = {
        'user': user,
        'recipes': recipes,
        'favorites': favorites,
        'comments': comments,
        'total_recipes': recipes.count(),
        'total_favorites': favorites.count(),
        'total_comments': comments.count(),
    }
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    """
    Edit user profile - both user and profile fields
    """
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated! ✅')
            return redirect('accounts:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'u_form': u_form,
        'p_form': p_form,
    }
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def delete_account(request):
    """
    Delete user account with confirmation
    """
    if request.method == 'POST':
        user = request.user
        username = user.username
        user.delete()
        messages.warning(request, f'Account "{username}" has been deleted. We\'re sorry to see you go! 😢')
        return redirect('recipes:recipe_list')
    
    return render(request, 'accounts/delete_account.html')