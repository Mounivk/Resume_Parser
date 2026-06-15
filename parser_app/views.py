from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import RegisterForm, ResumeUploadForm
from .models import Candidate
from .resume_extractor import parse_resume


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('upload')
    else:
        form = RegisterForm()
    return render(request, 'parser_app/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('upload')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'parser_app/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def upload_view(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['resume_file']

            candidate = Candidate(user=request.user, resume_file=uploaded_file)
            candidate.save()

            file_path = candidate.resume_file.path

            try:
                data = parse_resume(file_path)
            except Exception as e:
                candidate.delete()
                messages.error(request, f"Error processing file: {e}")
                return redirect('upload')

            candidate.name = data["name"]
            candidate.email = data["email"]
            candidate.phone = data["phone"]
            candidate.skills = data["skills"]
            candidate.education = data["education"]
            candidate.experience_years = data["experience_years"]
            candidate.experience_months = data["experience_months"]  
            candidate.raw_text = data["raw_text"]
            candidate.save()

            return redirect('result', pk=candidate.id)
    else:
        form = ResumeUploadForm()

    history = Candidate.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'parser_app/upload.html', {'form': form, 'history': history})


@login_required
def result_view(request, pk):
    candidate = Candidate.objects.get(id=pk, user=request.user)
    skills_list = [s.strip() for s in (candidate.skills or "").split(",") if s.strip()]
    return render(request, 'parser_app/result.html', {
        'candidate': candidate,
        'skills_list': skills_list
    })
    
    
@login_required
def delete_candidate_view(request, pk):
    candidate = Candidate.objects.get(id=pk, user=request.user)
    if candidate.resume_file:
        candidate.resume_file.delete(save=False)
    candidate.delete()
    messages.success(request, "Resume deleted successfully.")
    return redirect('upload')