from django.urls import path
from .views import *
urlpatterns =[
    path('home/',home,name='home'),
    path('room/<int:room_id>/',room,name='room'),
    path('start-chat/<int:user_id>/',start_chat,name='start_chat'),
    path("groups/",groups,name="groups"),
    path("groups/create/", create_group,name="create_group"),
    path("group/<int:room_id>/",group_info,name="group_info"),
    path("group/<int:room_id>/add/",add_member,name="add_member"),
path("group/<int:room_id>/remove/<int:user_id>/",remove_member,name="remove_member"),



]