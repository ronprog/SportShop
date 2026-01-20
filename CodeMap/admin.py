# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Profile, Question, Review, CartItem, Supplier, Supply, Order

# Расширяем UserAdmin для отображения профиля
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Профиль'
    fk_name = 'user'

class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_select_related = ('profile',)
    
    def get_role(self, instance):
        return instance.profile.get_role_display()
    get_role.short_description = 'Роль'
    
    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super(CustomUserAdmin, self).get_inline_instances(request, obj)

# Регистрируем модели с разграничением прав
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'quantity', 'in_stock', 'author', 'created_date')
    list_filter = ('in_stock', 'created_date', 'tags')
    search_fields = ('title', 'content')
    fieldsets = (
        (None, {
            'fields': ('title', 'content', 'image', 'author', 'tags')
        }),
        ('Цена и наличие', {
            'fields': ('price', 'old_price', 'quantity', 'in_stock')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Фильтруем по ролям
        if request.user.profile.is_client:
            return qs.filter(author=request.user)
        return qs
    
    def get_readonly_fields(self, request, obj=None):
        # Клиенты не могут менять некоторые поля
        if request.user.profile.is_client:
            return ('author', 'quantity', 'in_stock')
        return super().get_readonly_fields(request, obj)

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_person', 'email', 'phone', 'rating', 'is_active')
    list_filter = ('is_active', 'rating')
    search_fields = ('name', 'contact_person', 'email')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Только заведующие складом видят поставщиков
        if not request.user.profile.is_warehouse_manager:
            return qs.none()
        return qs

@admin.register(Supply)
class SupplyAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'supplier', 'quantity', 'total_price', 'status', 'order_date')
    list_filter = ('status', 'order_date', 'supplier')
    search_fields = ('product__title', 'supplier__name')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Только заведующие складом видят поставки
        if not request.user.profile.is_warehouse_manager:
            return qs.none()
        return qs

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'shipping_address')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Клиенты видят только свои заказы
        if request.user.profile.is_client:
            return qs.filter(user=request.user)
        return qs

# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Регистрируем остальные модели
admin.site.register(Review)
admin.site.register(CartItem)