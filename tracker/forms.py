from django import forms
from .models import MoodEntry, JournalEntry, ChatMessage, UserProfile

class MoodForm(forms.ModelForm):
    class Meta:
        model = MoodEntry
        fields = ['mood', 'note']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What made you feel this way?'}),
        }

class JournalForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Entry title'}),
            'content': forms.Textarea(attrs={'rows': 8, 'placeholder': 'Write your thoughts here...'}),
        }

class ChatForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Type your message here...'}),
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'favorite_quote', 'reminder_time', 'theme_color']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'reminder_time': forms.TimeInput(attrs={'type': 'time'}),
        }