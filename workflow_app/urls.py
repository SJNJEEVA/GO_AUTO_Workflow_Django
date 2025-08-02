from django.urls import path
from . import views
app_name = 'workflow_app'

urlpatterns = [
    path('',views.index,name='index'),
    path('thank',views.thank_page,name='thank')
    ]