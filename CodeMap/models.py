
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    ROLE_CHOICES = [
        ('client', 'Клиент'),
        ('employee', 'Сотрудник'),
        ('warehouse_manager', 'Заведующий складом'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    registration_date = models.DateTimeField(auto_now_add=True)
    rating = models.IntegerField(default=0)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    @property
    def is_client(self):
        return self.role == 'client'
    
    @property
    def is_employee(self):
        return self.role == 'employee'
    
    @property
    def is_warehouse_manager(self):
        return self.role == 'warehouse_manager'
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class QuestionManager(models.Manager):
    def new_questions(self):
        return self.order_by('-created_date')
    
    def best_questions(self):
        return self.order_by('-rating')
    
    def by_tag(self, tag_name):
        return self.filter(tags__name=tag_name).order_by('-rating')






from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Question(models.Model):
    image = models.ImageField(upload_to='goods_icons/', blank=True, null=True)
    title = models.CharField(max_length=255)
    content = models.TextField()
    quantity_updated = models.BooleanField(default=False, verbose_name="Количество обновлено")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_date = models.DateTimeField(auto_now_add=True)
    rating = models.IntegerField(default=0)
    tags = models.ManyToManyField(Tag, blank=True)
    

    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0.00)]
    )
    old_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True
    )
    in_stock = models.BooleanField(default=True)
    quantity = models.PositiveIntegerField(default=0)  # Количество на складе
    
    objects = QuestionManager()
    
    def __str__(self):
        return "Товары"
    
    def get_absolute_url(self):
        return f"/question/{self.pk}/"
    
    def update_rating(self):
        likes = QuestionLike.objects.filter(question=self)
        self.rating = sum(like.value for like in likes)
        self.save()
    
    def reviews_count(self):
        return self.reviews.count()
    
 
    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            discount = ((self.old_price - self.price) / self.old_price) * 100
            return int(discount)
        return 0
    
   
    @property
    def available(self):
        return self.in_stock and self.quantity > 0
    
    class Meta:
        ordering = ['-created_date']
class ReviewManager(models.Manager):
    def for_question(self, question):
        return self.filter(question=question).order_by('-rating', '-created_date')

class Review(models.Model):
    image = models.ImageField(upload_to='reviews_icons/', blank=True, null=True)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='reviews')
    created_date = models.DateTimeField(auto_now_add=True)
    is_correct = models.BooleanField(default=False)
    rating = models.IntegerField(default=0)
    
    objects = ReviewManager()
    
    def __str__(self):
        return f"Review to {self.question.title}"
    
    def update_rating(self):
        likes = ReviewLike.objects.filter(review=self)
        self.rating = sum(like.value for like in likes)
        self.save()
    
    class Meta:
        ordering = ['-rating', '-created_date']


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Question, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'product']
    
    def __str__(self):
        return f"{self.user.username}: {self.quantity} x {self.product.title}"
    
    @property
    def total_price(self):
        return self.product.price * self.quantity if self.product.price else Decimal('0')

class QuestionLike(models.Model):
    LIKE = 1
    DISLIKE = -1
    VALUE_CHOICES = [
        (LIKE, 'Like'),
        (DISLIKE, 'Dislike'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    value = models.SmallIntegerField(choices=VALUE_CHOICES)
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'question']
    
    def __str__(self):
        action = "liked" if self.value == self.LIKE else "disliked"
        return f"{self.user.username} {action} {self.question.title}"

class ReviewLike(models.Model):
    LIKE = 1
    DISLIKE = -1
    VALUE_CHOICES = [
        (LIKE, 'Like'),
        (DISLIKE, 'Dislike'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    review = models.ForeignKey(Review, on_delete=models.CASCADE)
    value = models.SmallIntegerField(choices=VALUE_CHOICES)
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'review']
    
    def __str__(self):
        action = "liked" if self.value == self.LIKE else "disliked"
        return f"{self.user.username} {action} review {self.review.id}"
    

class Supplier(models.Model):
    
    name = models.CharField(max_length=200, verbose_name="Название компании")
    contact_person = models.CharField(max_length=100, verbose_name="Контактное лицо")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    address = models.TextField(verbose_name="Адрес")
    rating = models.IntegerField(default=0, verbose_name="Рейтинг")
    is_active = models.BooleanField(default=True, verbose_name="Активный")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"


class Supply(models.Model):
    """Модель поставки товара на склад"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('ordered', 'Заказана'),
        ('delivered', 'Доставлена'),
        ('cancelled', 'Отменена'),
    ]
    
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, verbose_name="Поставщик")
    product = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(verbose_name="Количество")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Общая стоимость")
    order_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата заказа")
    expected_delivery = models.DateField(verbose_name="Ожидаемая доставка")
    actual_delivery = models.DateField(null=True, blank=True, verbose_name="Фактическая доставка")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    notes = models.TextField(blank=True, verbose_name="Примечания")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Создано")
    
    def save(self, *args, **kwargs):
        
        self.total_price = self.quantity * self.unit_price
        
      
        if self.status == 'delivered' and not self.product.quantity_updated:
            self.product.quantity += self.quantity
            self.product.save()
            self.product.quantity_updated = True
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Поставка #{self.id} - {self.product.title}"
    
    class Meta:
        ordering = ['-order_date']
        verbose_name = "Поставка"
        verbose_name_plural = "Поставки"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'В обработке'),
        ('confirmed', 'Подтвержден'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменен'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Клиент")
    
   
    items_data = models.TextField(
        verbose_name="Товары (JSON)",
        default='[]'
    )
    
    total_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Общая сумма",
        default=0.00
    )
    
    shipping_address = models.TextField(verbose_name="Адрес доставки")
    contact_phone = models.CharField(max_length=20, verbose_name="Контактный телефон")
    
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending', 
        verbose_name="Статус"
    )
    
    notes = models.TextField(blank=True, verbose_name="Примечания")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    def __str__(self):
        return f"Заказ #{self.id}"
    
    def get_items_list(self):
  
        import json
        try:
            return json.loads(self.items_data)
        except:
            return []
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"