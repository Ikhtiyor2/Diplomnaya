from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from . import models
from .forms import LoginForm, RegistrationForm, CommentForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from .models import Product, Cart, CartItem



def render_home_page(request):
    categories = [f'category-{i}' for i in range(1, 11)]
    products = models.Product.objects.all()
    
    paginator = Paginator(products, 4)  
    page = request.GET.get('page')
    products = paginator.get_page(page)
    
    context = {
        'categories': categories,
        'products': products
    }
    return render(request, 'blog_app/index.html', context)
    

def render_products_page(request):
    query_params = request.GET.get('category')
    page = request.GET.get('page')
    print(query_params)
    
    products = models.Product.objects.all()
    
    if query_params:
        products = products.filter(category__slug=query_params)
    
    paginator = Paginator(products, 4)  
    
    products = paginator.get_page(page)
    
    categories = models.Category.objects.all()
    context = {
        'products': products,
        'categories': categories,
        'slug': query_params
    }
    return render(request, 'blog_app/products.html', context)
    
def render_about_page(request):
    return render(request, 'blog_app/about.html')
    
    


def render_registration_page(request):
    if request.method == 'POST':
        form = RegistrationForm(data=request.POST)
        if form.is_valid():
            form.save()  # сохранение данных в форму
            messages.success(request, 'Регистрация прошла успешно')
            return redirect('login')
        else:
            for i in form:
                for e in i.errors:
                    print(e)
                # print(dir(i.errors), i.errors.data)
    else:
        form = RegistrationForm()
    context = {
        'form': form
    }
    return render(request, 'blog_app/registration.html', context)
    
def render_login_page(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()  
            if user is not None:
                login(request, user)
                messages.success(request, 'Вы успешно вошли в аккаунт')
                return redirect('home')
            else:
                messages.error(request, 'Пользователь не найден')
        else:

            messages.error(request, 'Неправильный логин или пароль')  
    else:
        form = LoginForm()
    
    context = {
        'form': form
    }
    return render(request, 'blog_app/login.html', context)
    

def render_product_detail_page(request, slug):
    product = models.Product.objects.get(slug=slug)
    comments = models.Comment.objects.filter(product=product)
    
    if request.method == 'POST':
        form = CommentForm(data=request.POST)
        if form.is_valid():
            form = form.save(commit=False)
            form.product = product
            form.author = request.user
            form.save()
            messages.success(request, 'комментарий успешно добавлен')
            return redirect('product_detail', slug=product.slug)
    else:
        form = CommentForm()
    
    if request.user.is_authenticated:
        is_viewed = models.ProductCountView.objects.filter(
            product=product,
            user=request.user
        ).exists()  
        
        if not is_viewed:
            obj = models.ProductCountView.objects.create(
                product=product,
                user=request.user
            )
            product.views += 1
            product.save()
  
    context = {
        'product': product,
        'comments': comments,
        'form': form,
        'total_comments': comments.count()
    }
    return render(request, 'blog_app/product_detail.html', context)
    

def user_logout(request):
    logout(request)
    return redirect('home')

    

def search(request):
    query = request.GET.get('q')
    products = models.Product.objects.filter(title__iregex=query)
    context = {
        'products': products,
        'total_products': products.count(),
        'query': query
    }
    return render(request, 'blog_app/search.html', context)



@login_required(login_url='login')
def profile_page(request):
    products = models.Product.objects.filter(author=request.user)
    total_comments = sum([product.comment_set.all().count() for product in products])
    total_views = sum([product.productcountview_set.all().count() for product in products])

    context = {
        'total_products': products.count(),
        'total_comments': total_comments,
        'total_views': total_views,
        'products': products
    }
    return render(request, 'blog_app/profile.html', context)











def add_to_favorites(request, pk):
    product = get_object_or_404(Product, pk=pk)
    favorites = request.session.get('favorites', [])

    if pk not in favorites:
        favorites.append(pk)
        messages.success(request, 'Товар добавлен в избранное.')
    else:
        favorites.remove(pk)
        messages.info(request, 'Товар удалён из избранного.')

    request.session['favorites'] = favorites
    messages.success(request, 'The product has been added to favorites.', extra_tags='addtf')
    return redirect('product_detail', slug=product.slug)



def favorites_view(request):
    favorites = request.session.get('favorites', [])
    products = Product.objects.filter(pk__in=favorites)
    return render(request, 'blog_app/favorites.html', {'products': products})


def remove_from_favorites(request, pk):
    favorites = request.session.get('favorites', [])
    if pk in favorites:
        favorites.remove(pk)
        request.session['favorites'] = favorites
        messages.info(request, 'Товар удалён из избранного.', extra_tags='remove_from_favorites')
    return redirect(request.META.get('HTTP_REFERER', '/'))



def get_or_create_cart(user):
    cart, created = Cart.objects.get_or_create(user=user)
    return cart


from django.contrib.auth.decorators import login_required


@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = get_or_create_cart(request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if not created:
        item.quantity += 1
        item.save()

    messages.success(request, 'The product has been added to the cart.', extra_tags='cart')
    return redirect(request.META.get('HTTP_REFERER', '/'))





@login_required
def cart_view(request):
    cart = get_or_create_cart(request.user)
    items = cart.items.select_related('product')
    total = sum(item.total_price() for item in items)
    return render(request, 'blog_app/cart.html', {'items': items, 'total': total})




@login_required
def update_cart_item(request, pk, action):
    cart = get_or_create_cart(request.user)
    try:
        item = CartItem.objects.get(cart=cart, product_id=pk)
    except CartItem.DoesNotExist:
        messages.error(request, "Товар не найден в корзине.")
        return redirect('cart_view')

    if action == 'increment':
        item.quantity += 1
        item.save()
        messages.success(request, "Количество увеличено.")
    elif action == 'decrement':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
            messages.success(request, "Количество уменьшено.")
        else:
            item.delete()
            messages.info(request, "Товар удалён из корзины.")

    return redirect('cart_view')



