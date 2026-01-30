from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Room, Message
from collections import OrderedDict  
import os
from django.utils.timezone import localtime

@login_required(login_url='login')
def home(request):
    rooms=Room.objects.filter(
        users=request.user
    ).order_by('-updated_at')
    recent_chats=[]
    for room in rooms:
        if room.is_group:
            recent_chats.append({
                'room_id':room.id,
                'name':room.name,  #group name
                'is_group':True
            })
        else: #PRIVATE 
            other_user=room.users.exclude(id=request.user.id).first()
            if other_user:
                recent_chats.append({
                    'room_id':room.id,
                    'name':other_user.username,  #person name
                    'is_group':False
                })  
    chatted_user_ids=[]  # users not chatted with
    for room in rooms:
        if not room.is_group:
            other=room.users.exclude(id=request.user.id).first()
            if other:
                chatted_user_ids.append(other.id)
    users=User.objects.exclude(
        id=request.user.id
    ).exclude(
        id__in=chatted_user_ids
    ).order_by('username')
    return render(request, 'chat/home.html', {
        'recent_chats':recent_chats,
        'users':users
    })


@login_required
def room(request, room_id):
    room=get_object_or_404(Room, id=room_id)
    if request.method=="POST":
        content=request.POST.get("message")
        file=request.FILES.get("file")
        if content or file:
            Message.objects.create(
                room=room,
                sender=request.user,
                content=content,
                file=file
            )
        return redirect("room", room_id=room.id)
    messages=Message.objects.filter(room=room).order_by("timestamp")
    grouped_messages = OrderedDict()
    for msg in messages:
        date = localtime(msg.timestamp).date()
        grouped_messages.setdefault(date, [])
        msg.is_image = False # image detection
        if msg.file:
            ext = os.path.splitext(msg.file.name)[1].lower()
            if ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
                msg.is_image = True
        grouped_messages[date].append(msg)      
        if msg.sender!=request.user:  # read mark
            msg.read_by.add(request.user)
    return render(request, "chat/room.html", {
        "room":room,
        "grouped_messages":grouped_messages
    })


@login_required
def start_chat(request, user_id):
    other_user=User.objects.get(id=user_id)
    room=Room.objects.filter(
        is_group=False,
        users=request.user 
    ).filter(
        users=other_user 
    ).first()
    if not room:
        room=Room.objects.create(
            name=f"{request.user.username}_{other_user.username}",
            is_group=False
        )
        room.users.add(request.user, other_user) 
    return redirect('room', room_id=room.id)


@login_required
def send_message(request, room_id):
    if request.method=="POST":
        content=request.POST.get("content")
        room=get_object_or_404(Room, id=room_id)
        Message.objects.create(
            room=room,
            sender=request.user,
            content=content
        )
    return redirect('room', room_id=room_id)


@login_required
def groups(request):
    groups=Room.objects.filter(
        users=request.user,
        is_group=True
    ).order_by("-updated_at")
    return render(request,"chat/groups.html", {
        "groups": groups
    })


@login_required
def create_group(request):
    users=User.objects.exclude(id=request.user.id)
    if request.method=="POST":
        name=request.POST.get("name")
        member_ids=request.POST.getlist("members")
        group=Room.objects.create(
            name=name,
            is_group=True,
            admin=request.user 
        )
        group.users.add(request.user)
        group.users.add(*User.objects.filter(id__in=member_ids))
        return redirect("room", room_id=group.id)
    return render(request,"chat/create_group.html", {
        "users": users
    })


@login_required
def group_info(request, room_id):
    room = get_object_or_404(Room, id=room_id, is_group=True)
    if request.method=="POST" and room.admin != request.user:
        return redirect("group_info", room_id=room.id)
    if request.method=="POST":
        username=request.POST.get("username")
        try:
            user=User.objects.get(username=username)
            if user not in room.users.all():
                room.users.add(user)
        except User.DoesNotExist:
            pass 
    members=room.users.all()
    return render(request,"chat/group_info.html", {
        "room": room,
        "members": members
    })


@login_required
def add_member(request, room_id):
    room = get_object_or_404(Room, id=room_id, admin=request.user)
    username = request.POST.get("username")
    try:
        user = User.objects.get(username=username)
        room.users.add(user)
    except User.DoesNotExist:
        pass
    return redirect("group_info", room_id=room.id)


@login_required
def remove_member(request, room_id, user_id):
    room=get_object_or_404(Room, id=room_id, is_group=True)
    user=get_object_or_404(User, id=user_id)
    if room.admin==request.user and user != room.admin:
        room.users.remove(user)
    return redirect("group_info", room_id=room.id)

