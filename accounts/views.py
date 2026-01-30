from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Profile
from .forms import ProfileForm
from django.contrib.auth.decorators import login_required
def register(request):
    if request.method=="POST":
        
            username=request.POST['username']
            password=request.POST['password']
            if User.objects.filter(username=username).exists():
                 messages.error(request,"username already exits")
                 return redirect('register')
            user=User.objects.create_user(
                 username=username,
                 password=password
            )
            messages.success(request,"registration successfull.please login.")
            return redirect('login')
        
        
    return render(request,'accounts/register.html')
def login_view(request):
    if request.method=="POST":
        username=request.POST.get("username")
        password=request.POST.get("password")

        user=authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            profile, created=Profile.objects.get_or_create(user=user)
            profile.status="Online"
            profile.save()

            return redirect("home")

    return render(request,"accounts/login.html")
def logout_view(request):
    profile=request.user.profile
    profile.status="Offline"
    profile.save()

    logout(request)
    return redirect("login")
    
            

@login_required
def profile_view(request):
    profile=request.user.profile
    return render(request,"accounts/profile.html", {
        "profile": profile
    })
@login_required
def profile_update(request):
    profile=request.user.profile

    if request.method=='POST':
        form=ProfileForm(request.POST,request.FILES,instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form=ProfileForm(instance=profile)

    return render(request,"accounts/profile_update.html", {
        "form": form
    })


