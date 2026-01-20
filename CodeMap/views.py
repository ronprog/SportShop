from django.shortcuts import render
from django.core.paginator import Paginator
from CodeMap.models import Question, Review , Tag ,QuestionLike, ReviewLike
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse_lazy,reverse
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from CodeMap.models import User,Profile
from django.contrib.auth.password_validation import validate_password
class RegisterForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
    
    def clean_email(self):
        email = self.cleaned_data.get("email")
        
     
        if not email:
            raise forms.ValidationError("Email is required.")
        
       
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        
        return email
    class Meta:
        model = User
        fields = ["username","email","password1", "password2"]
   


def signup(request, *args, **kwargs):
    form = RegisterForm()
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            
            
            Profile.objects.create(user=user)
            
            login(request, user)
            return redirect('settings')  
    
    return render(request, "signup.html", context={"popular_tags": popular_tags(), "form": form})



class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile 
        fields = ['avatar']  


@login_required
def sett(request):
    user = request.user
    profile = user.profile
    
    if request.method == "POST":
        user_form = UserForm(request.POST, instance=user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()  
            return redirect('settings')
    else:
        user_form = UserForm(instance=user)
        profile_form = ProfileForm(instance=profile)
    
    return render(request, "settings.html", {
        'user_form': user_form,
        'profile_form': profile_form,
     "popular_tags": popular_tags()})

def log_in(request , *args, **kwargs):
    form = AuthenticationForm(request = request)
    if request.method == "POST":
        form =  AuthenticationForm(request , request.POST)


        if form.is_valid():

            login(request , form.get_user())
            
            return redirect('index')
    
    return render(request, "login.html" ,context={ "popular_tags" : popular_tags() , 'form':form} )

def log_out(request):
    logout(request)
    return redirect('index')


def popular_tags():

    
    return Tag.objects.annotate(num_questions=Count('question')).order_by('-num_questions')[:20]

def question(request, id):
    question_obj = get_object_or_404(Question, id=id)
    
    reviews_list = Review.objects.filter(question=question_obj)
    reviews_with_reaction = []
    
    for review in reviews_list:
        user_reaction = 0
        if request.user.is_authenticated:
            try:
                like = ReviewLike.objects.get(user=request.user, review=review)
                user_reaction = like.value
            except ReviewLike.DoesNotExist:
                pass
        reviews_with_reaction.append({
            'obj': review,
            'user_reaction': user_reaction
        })
    
    user_reaction_question = 0
    if request.user.is_authenticated:
        try:
            like = QuestionLike.objects.get(user=request.user, question=question_obj)
            user_reaction_question = like.value
        except QuestionLike.DoesNotExist:
            pass
    
    if request.method == 'POST':
        print(f"=== DEBUG: POST запрос ===")
        print(f"Пользователь: {request.user}")
        print(f"Аутентифицирован: {request.user.is_authenticated}")
        print(f"POST данные ключи: {list(request.POST.keys())}")
        print(f"FILES данные ключи: {list(request.FILES.keys())}")
        
        if request.user.is_authenticated:
            if 'content' in request.POST:  
                content = request.POST.get('content')
                image = request.FILES.get('image')  
                
                print(f"=== DEBUG: Данные формы ===")
                print(f"Содержание: {content}")
                print(f"Изображение получено: {image is not None}")
                if image:
                    print(f"Детали изображения:")
                    print(f"  Имя: {image.name}")
                    print(f"  Размер: {image.size}")
                    print(f"  Content-type: {image.content_type}")
                
                if content:
                    try:
                        
                        review = Review(
                            content=content,
                            author=request.user,
                            question=question_obj
                        )
                        
                      
                        review.save()
                        print(f"Отзыв создан с ID: {review.id}")
                        
                       
                        if image:
                            print(f"Сохраняю изображение...")
                        
                            review.image.save(
                                image.name,  
                                image,       
                                save=True    
                            )
                            print(f"Изображение сохранено как: {review.image.name}")
                            print(f"Путь: {review.image.path if hasattr(review.image, 'path') else 'нет пути'}")
                        else:
                            print(f"Изображение не было загружено")
                        
                       
                        review.save()
                        
                        print(f"Итоговый отзыв:")
                        print(f"  ID: {review.id}")
                        print(f"  Картинка в БД: {review.image}")
                        print(f"  Имя файла: {review.image.name if review.image else 'нет'}")
                        
                    except Exception as e:
                        print(f"=== DEBUG: ОШИБКА ===")
                        print(f"Ошибка: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        
            elif 'review_id' in request.POST and 'mark_correct' in request.POST:  
                review_id = request.POST.get('review_id')
                mark_value = request.POST.get('mark_correct')
                review = get_object_or_404(Review, id=review_id)
                if request.user == question_obj.author:
                    review.is_correct = (mark_value == '1')
                    review.save()
        
        return redirect('question', id=id)
    
    context = {
        'question': question_obj,
        'reviews': reviews_with_reaction,
        'user_reaction_question': user_reaction_question,
        'popular_tags': popular_tags(),
    }
    
    return render(request, 'question.html', context)
def index(request ):
    questions = Question.objects.all().order_by('-created_date')  
    paginator = Paginator(questions, per_page=4 ) 

    try:
        
        
        page = request.GET.get("page",1)
        question_page = paginator.page(page)
        return render(request, "index.html", context={"questions_page" : question_page, "popular_tags" : popular_tags()})
    except:
        raise Http404('')
    



def hot(request ):
    
    questions = Question.objects.all().order_by('-rating')  
    paginator = Paginator(questions, per_page=3 ) 
    try:
            
        page = request.GET.get("page",1)
        question_page = paginator.page(page)

        
        return render(request, "hot.html", context={"questions_page" : question_page, "popular_tags" : popular_tags()})
    except:
        raise Http404('')
def tag(request, *args, **kwargs):
    tag_name = kwargs.get('tag')
    
   
    questions = Question.objects.filter(tags__name=tag_name).order_by('-rating')
    
    paginator = Paginator(questions, per_page=3) 
    
    try:
        page = request.GET.get("page", 1)
        question_page = paginator.page(page)
    

    
        return render(request, "tag.html", context={
            "questions_page": question_page, 
            "tag": tag_name, 
            "popular_tags": popular_tags()
        })
    except:
        raise Http404()


@login_required
def ask(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        tags_input = request.POST.get('tags', '')
        image = request.FILES.get('image')
        
   
        price_str = request.POST.get('price', '0')
        old_price_str = request.POST.get('old_price', '')
        quantity_str = request.POST.get('quantity', '1')
        in_stock = request.POST.get('in_stock') == 'on'
        
        if not title or not content:
            return render(request, 'ask.html', {
                'error': 'Название и описание товара обязательны',
                'popular_tags': popular_tags()
            })
        
        try:
         
            price = Decimal(price_str) if price_str and price_str.strip() else Decimal('0')
            old_price = Decimal(old_price_str) if old_price_str and old_price_str.strip() else None
            quantity = int(quantity_str) if quantity_str else 1
            
           
            question = Question.objects.create(
                title=title,
                content=content,
                author=request.user,
                image=image,
                price=price,
                old_price=old_price,
                quantity=quantity,
                in_stock=in_stock
            )
            
            if tags_input:
                tags = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                for tag_name in tags[:3]:
                    tag_obj, created = Tag.objects.get_or_create(name=tag_name.lower())
                    question.tags.add(tag_obj)
            
            return redirect('question', id=question.id)
            
        except Exception as e:
            return render(request, 'ask.html', {
                'error': f'Ошибка: {str(e)}',
                'popular_tags': popular_tags()
            })
    
    return render(request, 'ask.html', {
        'popular_tags': popular_tags()
    })
def custom_404(request, exception):
    context = {
        'error_message': 'Страница не найдена',
        'exception': str(exception)
    }
    return render(request, '404.html', context, status=404)

def custom_500(request):
    return render(request, '500.html', status=500)



def custom_400(request, exception):
    return render(request, '400.html', status=400)





@login_required
def like_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    
    
    try:
        like = QuestionLike.objects.get(user=request.user, question=question)
        
        like.delete()
    except QuestionLike.DoesNotExist:
       
        QuestionLike.objects.create(
            user=request.user,
            question=question,
            value=1
        )
    
    question.update_rating()
    return redirect('question', id=question_id)


@login_required
def like_review(request, review_id): 
    review_obj = get_object_or_404(Review, id=review_id)  
    
    try:
        like = ReviewLike.objects.get(user=request.user, review=review_obj)
        like.delete() 
    except ReviewLike.DoesNotExist:
        ReviewLike.objects.create(
            user=request.user,
            review=review_obj,
            value=1
        )
    
    review_obj.update_rating()
    return redirect('question', id=review_obj.question.id)


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse



from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from .models import CartItem, Question
from django.db.models import Sum, F, DecimalField
from decimal import Decimal

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Question, id=product_id)
    
  
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    return redirect('question', id=product_id)
@login_required
def remove_from_cart(request, product_id):
    product = get_object_or_404(Question, id=product_id)
    
    try:
        cart_item = CartItem.objects.get(user=request.user, product=product)
        cart_item.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            cart_total = CartItem.objects.filter(user=request.user).aggregate(
                total_items=Sum('quantity')
            )['total_items'] or 0
            
            return JsonResponse({
                'success': True,
                'message': 'Товар удален из корзины',
                'cart_total': cart_total
            })
    except CartItem.DoesNotExist:
        pass
    
    return redirect('cart_detail')

from django.shortcuts import render
from django.core.paginator import Paginator
from CodeMap.models import Question, Review, Tag, QuestionLike, ReviewLike, Order, CartItem  # Добавьте Order, CartItem
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404, JsonResponse  # Добавьте JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse_lazy, reverse
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from CodeMap.models import User, Profile
from django.contrib.auth.password_validation import validate_password
from django.views.decorators.http import require_POST  # ← ДОБАВЬТЕ ЭТО
from django.views.decorators.csrf import csrf_exempt  # ← ДОБАВЬТЕ ЭТО (опционально)
from django.contrib import messages
import json
from decimal import Decimal
from django.db.models import Q, Sum  # Добавьте Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CartItem, Question
from django.db.models import Sum
from decimal import Decimal

@login_required
def update_cart_quantity(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Question, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        
        try:
            cart_item = CartItem.objects.get(user=request.user, product=product)
            cart_item.quantity = quantity
            cart_item.save()
        except CartItem.DoesNotExist:
            if quantity > 0:
                cart_item = CartItem.objects.create(
                    user=request.user,
                    product=product,
                    quantity=quantity
                )
        
    
        cart_total = CartItem.objects.filter(user=request.user).aggregate(
            total_items=Sum('quantity')
        )['total_items'] or 0
        
        cart_total_price = Decimal('0')
        cart_items = CartItem.objects.filter(user=request.user).select_related('product')
        for item in cart_items:
            if item.product.price:
                cart_total_price += item.product.price * item.quantity
        
        item_total_price = cart_item.product.price * cart_item.quantity if cart_item.product.price else Decimal('0')
        
        return JsonResponse({
            'success': True,
            'quantity': quantity,
            'item_total': str(item_total_price),
            'cart_total': cart_total,
            'cart_total_price': str(cart_total_price)
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})
@login_required
def cart_detail(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('product')
    
   
    total_price = Decimal('0')
    total_items = 0
    
    for item in cart_items:
        
        item_total = item.total_price 
        total_price += item_total if item_total else Decimal('0')
        total_items += item.quantity
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'total_items': total_items,
    }
    
    return render(request, 'cart_detail.html', context)
@login_required
def clear_cart(request):
    CartItem.objects.filter(user=request.user).delete()
    return redirect('cart_detail')

def get_cart_summary(request):
    if request.user.is_authenticated:
        cart_items = CartItem.objects.filter(user=request.user)
        total_items = cart_items.aggregate(total=Sum('quantity'))['total'] or 0
        total_price = Decimal('0')
        
        for item in cart_items:
            if item.product.price:
                total_price += item.product.price * item.quantity
    else:
        total_items = 0
        total_price = Decimal('0')
    
    return {
        'cart_total_items': total_items,
        'cart_total_price': total_price
    }

from django.db.models import Q

def search(request):
    query = request.GET.get('q', '')
    
    if query:
      
        questions = Question.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__name__icontains=query)
        ).distinct().order_by('-created_date')
    else:
        questions = Question.objects.none()
    
    
    paginator = Paginator(questions, per_page=10)
    page = request.GET.get('page', 1)
    
    try:
        questions_page = paginator.page(page)
    except:
        questions_page = paginator.page(1)
    
    context = {
        'questions_page': questions_page,
        'query': query,
        'popular_tags': popular_tags(),
    }
    
    return render(request, 'search_results.html', context)



from django.contrib import messages
import json
from decimal import Decimal


@login_required
@require_POST
def checkout(request):
    
    try:
        cart_items = CartItem.objects.filter(user=request.user).select_related('product')
        
        if not cart_items:
            return JsonResponse({
                'success': False,
                'error': 'Ваша корзина пуста!'
            })
        
        shipping_address = request.POST.get('shipping_address', '').strip()
        contact_phone = request.POST.get('contact_phone', '').strip()
        notes = request.POST.get('notes', '').strip()
        
        if not shipping_address:
            return JsonResponse({
                'success': False,
                'error': 'Укажите адрес доставки'
            })
        
        if not contact_phone:
            return JsonResponse({
                'success': False,
                'error': 'Укажите контактный телефон'
            })
        
        out_of_stock_items = []
        for item in cart_items:
            if item.product.quantity < item.quantity:
                out_of_stock_items.append(f"{item.product.title} (требуется: {item.quantity}, в наличии: {item.product.quantity})")
        
        if out_of_stock_items:
            return JsonResponse({
                'success': False,
                'error': f"Недостаточно товаров на складе:<br>{'<br>'.join(out_of_stock_items)}"
            })
        
        total_amount = Decimal('0')
        order_items = []
        
        for item in cart_items:
            item_total = item.product.price * item.quantity
            total_amount += item_total
            
            order_items.append({
                'product_id': item.product.id,
                'product_title': item.product.title,
                'product_image': item.product.image.url if item.product.image else None,
                'quantity': item.quantity,
                'price': str(item.product.price),
                'total': str(item_total),
            })
        
       
        order = Order.objects.create(
            user=request.user,
            items_data=json.dumps(order_items, ensure_ascii=False),  
            total_amount=total_amount,
            shipping_address=shipping_address,
            contact_phone=contact_phone,
            notes=notes
        )
        
      
        for item in cart_items:
            product = item.product
            product.quantity -= item.quantity
            if product.quantity <= 0:
                product.quantity = 0
                product.in_stock = False
            product.save()
        
        # Очищаем корзину
        deleted_count, _ = CartItem.objects.filter(user=request.user).delete()
        
        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'order_number': f"#{order.id}",
            'total_amount': str(total_amount),
            'items_count': len(order_items),
            'message': f'✅ Заказ #{order.id} успешно оформлен!'
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': f'❌ Ошибка при оформлении заказа: {str(e)}'
        })
@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Используем items_data
    try:
        items = json.loads(order.items_data) if order.items_data else []
    except:
        items = []
    
    context = {
        'order': order,
        'items': items,
    }
    
    return render(request, 'order_detail.html', context)

@login_required
def user_orders(request):
    """Список заказов пользователя"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    orders_with_items = []
    for order in orders:
        try:
            items = json.loads(order.items_data) if order.items_data else []
        except:
            items = []
        orders_with_items.append({
            'order': order,
            'items': items[:3],  
            'items_count': len(items)
        })
    
    context = {
        'orders': orders_with_items,
    }
    
    return render(request, 'user_orders.html', context)
@login_required
def clear_cart_after_order(request, order_id):
  
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    deleted_count, _ = CartItem.objects.filter(user=request.user).delete()
    
    messages.success(request, f"Корзина очищена ({deleted_count} товаров)")
    return redirect('order_detail', order_id=order_id)