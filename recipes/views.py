from django.shortcuts import render

# Create your views here.

def recipe_list(request):
    return render(request, 'recipes/recipe_list.html')


def recipe_create(request):
    return render(request, 'recipes/recipe_create.html')


def recipe_detail(request, slug):
    return render(request, 'recipes/recipe_detail.html', {'slug': slug})
