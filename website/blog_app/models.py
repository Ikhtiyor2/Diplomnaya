from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.template.defaultfilters import slugify




class Category(models.Model):
    name = models.CharField(max_length=40, unique=True, verbose_name='Название')
    slug = models.SlugField(verbose_name='Слаг', 
        help_text='Данное поле заполняется автоматически'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Product(models.Model):
    title = models.CharField(max_length=150, verbose_name='Название')
    slug = models.SlugField(verbose_name='Слаг', null=True, blank=True)
    short_description = models.TextField(verbose_name='Краткое описание')
    full_description = models.TextField(verbose_name='Полное описание',
        null=True, blank=True)
    preview = models.ImageField(upload_to='products/previews/', 
        null=True, blank=True, verbose_name='Превью')
    views = models.PositiveIntegerField(default=0, verbose_name='Кол-во просмотров')  # 27737
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='Дата обновления', auto_now=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, 
       related_name='products', verbose_name='Категория')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='products', verbose_name='Автор')
    
    price = models.PositiveIntegerField(
        default=0,
        verbose_name='Цена в $'
    )
    
    def save(self, *args, **kwargs):
        
        
        if not self.slug:
            self.slug = slugify(self.title)
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'slug': self.slug})
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        

class ProductImage(models.Model)    :
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    photo = models.ImageField(upload_to='products/gallery/', verbose_name='Фото')
    
    class Meta:
        verbose_name = 'Галлерея товара'
        verbose_name_plural = 'Галлерея товаров'
        

class Comment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    text = models.TextField(verbose_name='Текст')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.author} - {self.product}'
        
    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
    
    
class ProductCountView(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    user = models.ForeignKey(User, on_delete=models.CASCADE,
    verbose_name='Пользователь')
    






class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart #{self.pk} - {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"
