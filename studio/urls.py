from django.urls import path
from django.contrib.auth.views import LoginView,LogoutView
from rental import views as v
urlpatterns=[
 path('login/',LoginView.as_view(template_name='login.html')),path('logout/',LogoutView.as_view()),path('signup/',v.signup),
 path('',v.page,{'section':'desk'}),path('gear/',v.page,{'section':'gear'}),path('history/',v.page,{'section':'history'}),
 path('healthz/',v.health),path('api/categories/',v.categories),path('api/gear/',v.gear),
 path('api/bookings/',v.bookings),path('api/bookings/<int:pk>/',v.detail)]
