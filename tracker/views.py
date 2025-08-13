from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Count
from .models import MoodEntry, JournalEntry, ChatMessage, Achievement, UserProfile
from .forms import MoodForm, JournalForm, ChatForm, UserProfileForm
import random
import plotly.graph_objs as go
import plotly.offline as opy
import pandas as pd

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    # Custom greeting based on time of day
    now = datetime.now()
    if now.hour < 12:
        greeting = "Good morning"
    elif 12 <= now.hour < 18:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"
    
    # Get recent mood entries
    recent_moods = MoodEntry.objects.filter(user=request.user)[:5]
    
    # Get recent journal entries
    recent_journals = JournalEntry.objects.filter(user=request.user)[:3]
    
    # Get mood stats for the past week
    week_ago = timezone.now().date() - timedelta(days=7)
    mood_counts = MoodEntry.objects.filter(
        user=request.user, 
        date__gte=week_ago
    ).values('mood').annotate(count=Count('mood'))
    
    # Create a simple mood chart
    mood_data = {item['mood']: item['count'] for item in mood_counts}
    moods = list(mood_data.keys())
    counts = list(mood_data.values())
    
    fig = go.Figure(data=[go.Bar(x=moods, y=counts, marker_color=['#FF9AA2', '#FFB7B2', '#FFDAC1', '#E2F0CB', '#B5EAD7', '#C7CEEA'])])
    fig.update_layout(
        title="Your Mood This Week",
        xaxis_title="Mood",
        yaxis_title="Days",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#555')
    )
    chart = opy.plot(fig, auto_open=False, output_type='div')
    
    # Get achievements
    achievements = Achievement.objects.filter(user=request.user)[:3]
    
    # Check for new achievements
    check_achievements(request.user)
    
    context = {
        'greeting': greeting,
        'recent_moods': recent_moods,
        'recent_journals': recent_journals,
        'chart': chart,
        'achievements': achievements,
    }
    return render(request, 'tracker/dashboard.html', context)

@login_required
def log_mood(request):
    if request.method == 'POST':
        form = MoodForm(request.POST)
        if form.is_valid():
            mood_entry = form.save(commit=False)
            mood_entry.user = request.user
            mood_entry.save()
            return redirect('dashboard')
    else:
        form = MoodForm()
    
    # Check if user already logged mood today
    today = timezone.now().date()
    existing_mood = MoodEntry.objects.filter(user=request.user, date=today).first()
    
    context = {
        'form': form,
        'existing_mood': existing_mood,
    }
    return render(request, 'tracker/mood_log.html', context)

@login_required
def journal(request):
    if request.method == 'POST':
        form = JournalForm(request.POST)
        if form.is_valid():
            journal_entry = form.save(commit=False)
            journal_entry.user = request.user
            journal_entry.save()
            return redirect('journal')
    else:
        form = JournalForm()
    
    # Get user's journal entries
    entries = JournalEntry.objects.filter(user=request.user).order_by('-date')
    
    context = {
        'form': form,
        'entries': entries,
    }
    return render(request, 'tracker/journal.html', context)

@login_required
def calendar_view(request):
    # Get all mood entries for the user
    moods = MoodEntry.objects.filter(user=request.user)
    
    # Create a dictionary with dates as keys and moods as values
    mood_dict = {}
    for mood in moods:
        mood_dict[mood.date] = mood.mood
    
    # Get current month and year
    now = timezone.now()
    year = request.GET.get('year', now.year)
    month = request.GET.get('month', now.month)
    
    # Create a calendar
    cal = calendar.monthcalendar(int(year), int(month))
    
    context = {
        'calendar': cal,
        'mood_dict': mood_dict,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[int(month)],
    }
    return render(request, 'tracker/calendar.html', context)

@login_required
def chatbot(request):
    if request.method == 'POST':
        form = ChatForm(request.POST)
        if form.is_valid():
            user_message = form.cleaned_data['message']
            
            # Simple chatbot responses
            responses = [
                "I'm here for you. Tell me more about how you're feeling.",
                "That sounds really tough. Remember, it's okay to feel this way.",
                "Have you tried taking a few deep breaths? It can help calm your mind.",
                "You're doing great by expressing your feelings. What's on your mind today?",
                "Remember to be kind to yourself. What would you tell a friend in this situation?",
                "It's important to take care of yourself. Have you had something to drink today?",
                "Thank you for sharing that with me. You're not alone in this.",
                "Would you like to try a simple mindfulness exercise together?",
            ]
            
            bot_response = random.choice(responses)
            
            # Save the conversation
            chat = ChatMessage.objects.create(
                user=request.user,
                message=user_message,
                response=bot_response
            )
            
            return redirect('chatbot')
    else:
        form = ChatForm()
    
    # Get conversation history
    messages = ChatMessage.objects.filter(user=request.user)[:10]
    
    context = {
        'form': form,
        'messages': messages,
    }
    return render(request, 'tracker/chatbot.html', context)

@login_required
def profile(request):
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    
    # Get user stats
    mood_entries = MoodEntry.objects.filter(user=request.user).count()
    journal_entries = JournalEntry.objects.filter(user=request.user).count()
    achievements = Achievement.objects.filter(user=request.user).count()
    
    # Get current streak
    today = timezone.now().date()
    streak = 0
    check_date = today
    while True:
        if MoodEntry.objects.filter(user=request.user, date=check_date).exists():
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break
    
    context = {
        'form': form,
        'mood_entries': mood_entries,
        'journal_entries': journal_entries,
        'achievements': achievements,
        'streak': streak,
    }
    return render(request, 'tracker/profile.html', context)

@login_required
def achievements(request):
    user_achievements = Achievement.objects.filter(user=request.user)
    
    context = {
        'achievements': user_achievements,
    }
    return render(request, 'tracker/achievements.html', context)

def check_achievements(user):
    # Check for first mood entry
    if MoodEntry.objects.filter(user=user).count() == 1:
        Achievement.objects.get_or_create(
            user=user,
            title="First Step",
            description="Logged your first mood!",
            icon="🌟"
        )
    
    # Check for 7-day streak
    today = timezone.now().date()
    streak = 0
    check_date = today
    while True:
        if MoodEntry.objects.filter(user=user, date=check_date).exists():
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break
    
    if streak >= 7:
        Achievement.objects.get_or_create(
            user=user,
            title="Week Warrior",
            description="Logged your mood for 7 days in a row!",
            icon="🔥"
        )
    
    # Check for journal entries
    if JournalEntry.objects.filter(user=user).count() >= 5:
        Achievement.objects.get_or_create(
            user=user,
            title="Thoughtful Thinker",
            description="Wrote 5 journal entries!",
            icon="📝"
        )
    
    # Check for variety of moods
    unique_moods = MoodEntry.objects.filter(user=user).values('mood').distinct().count()
    if unique_moods >= 5:
        Achievement.objects.get_or_create(
            user=user,
            title="Emotional Explorer",
            description="Experienced 5 different moods!",
            icon="🌈"
        )



def test_static(request):
    return render(request, 'tracker/test_static.html')