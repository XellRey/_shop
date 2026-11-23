from django.shortcuts import render, redirect
from account.forms import RegisterForm
from django.contrib.auth import login

# Create your views here.

def register(request):
    if request.user.is_authenticated:
        return redirect('shop:index')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('shop:index')
    else:
        form = RegisterForm()

    return render(request, 'account/register.html', {'form': form})