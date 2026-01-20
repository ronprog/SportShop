
from django.contrib import admin
from django.urls import path
from CodeMap.views import  question,index ,hot, tag,log_in , signup,ask ,sett ,like_question ,like_review, log_out, add_to_cart, cart_detail, remove_from_cart,update_cart_quantity,clear_cart,search,checkout,order_detail,user_orders,clear_cart_after_order

from django.conf import settings
from django.conf.urls.static import static


urlpatterns1 = [

    path("question/<int:id>/", question, name='question'),
    path("", index, name = "index"),
    path("hot/", hot, name = "hot"),
    path("tag/<str:tag>/", tag, name = "tag"),
    path("login/", log_in , name = "log_in"),
    path("logout/", log_out , name = "log_out"),
    path("signup/", signup, name = "signup"),
    path("ask/", ask, name = "ask"),
    path("settings/", sett, name = "settings"),
    path("question/<int:question_id>/like/", like_question, name="like_question"),
     path('like/review/<int:review_id>/', like_review, name='like_review'),

    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:product_id>/', update_cart_quantity, name='update_cart_quantity'),
    path('cart/clear/', clear_cart, name='clear_cart'),
    path('search/', search, name='search'),

    path('cart/checkout/', checkout, name='checkout'),
    path('orders/<int:order_id>/', order_detail, name='order_detail'),
    path('orders/', user_orders, name='user_orders'),
  
   
    path('orders/clear-cart/<int:order_id>/', clear_cart_after_order, name='clear_cart_after_order'),
   
] 

