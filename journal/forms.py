from django import forms
from django.contrib.auth.forms import (
    UserCreationForm, AuthenticationForm, PasswordChangeForm,
    PasswordResetForm, SetPasswordForm,
)
from .models import User, Manuscript, Review, Volume, Issue
from .orcid import normalize_orcid, validate_orcid

_LOGIN_INPUT = (
    'w-full px-4 py-3 border border-slate-300 rounded-lg shadow-sm '
    'focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary '
    'text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white '
    'transition-all duration-200'
)

class OrcidField(forms.CharField):
    """Accepts a bare ORCID or a pasted orcid.org link."""

    def __init__(self, **kwargs):
        kwargs.setdefault('label', 'ORCID')
        kwargs.setdefault('help_text', 'Format: XXXX-XXXX-XXXX-XXXX')
        super().__init__(required=False, empty_value=None, validators=[validate_orcid], **kwargs)

    def to_python(self, value):
        value = super().to_python(value)
        return normalize_orcid(value) if value else value

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class ResearcherRegistrationForm(UserCreationForm):
    orcid = OrcidField()

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'affiliation', 'orcid']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'email' in self.fields:
            self.fields['email'].required = True
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            if User.objects.filter(email__iexact=email).exists():
                raise forms.ValidationError("An account is already registered with this email address. Please log in instead.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_researcher = True
        if commit:
            user.save()
        return user

class ManuscriptForm(forms.ModelForm):
    class Meta:
        model = Manuscript
        fields = ['title', 'abstract', 'file', 'keywords', 'co_authors', 'affiliations', 'response_to_reviewers']
        widgets = {
            'abstract': forms.Textarea(attrs={'rows': 12}),
            'affiliations': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class PaymentProofForm(forms.Form):
    MAX_SIZE = 5 * 1024 * 1024
    # Allowed extensions and the leading bytes a genuine file must have.
    SIGNATURES = {
        'pdf': b'%PDF',
        'jpg': b'\xff\xd8\xff',
        'jpeg': b'\xff\xd8\xff',
        'png': b'\x89PNG\r\n\x1a\n',
    }

    payment_proof = forms.FileField(error_messages={'required': 'Please choose a file to upload.'})

    def clean_payment_proof(self):
        proof = self.cleaned_data['payment_proof']
        extension = proof.name.rsplit('.', 1)[-1].lower()
        signature = self.SIGNATURES.get(extension)
        header = proof.read(8)
        proof.seek(0)
        if signature is None or not header.startswith(signature):
            raise forms.ValidationError("Please upload your receipt as a PDF, JPG or PNG file.")
        if proof.size > self.MAX_SIZE:
            raise forms.ValidationError("The file is too large. The maximum size is 5 MB.")
        return proof

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['comments', 'recommendation']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class VolumeForm(forms.ModelForm):
    class Meta:
        model = Volume
        fields = ['number', 'year']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class IssueForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ['volume', 'number', 'publication_date']
        widgets = {
            'publication_date': forms.DateInput(attrs={'type': 'date'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Username or Email'
        for field in self.fields.values():
            field.widget.attrs.update({'class': _LOGIN_INPUT})


class CustomPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': _LOGIN_INPUT})


class CustomSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': _LOGIN_INPUT})

class UserProfileForm(forms.ModelForm):
    orcid = OrcidField()

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'affiliation', 'orcid', 'avatar']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })

class DoiDetailsForm(forms.Form):
    """The per-article details sent to Crossref, which live on three models."""

    title = forms.CharField(max_length=255, label='Article title')
    first_name = forms.CharField(max_length=150, required=False, label="Main author's first name(s)")
    last_name = forms.CharField(max_length=150, label="Main author's surname")
    affiliation = forms.CharField(max_length=255, required=False, label="Main author's affiliation")
    orcid = OrcidField(label="Main author's ORCID")
    co_authors = forms.CharField(
        max_length=500, required=False, label='Co-authors', help_text='Full names, separated by commas')
    affiliations = forms.CharField(
        required=False, label="Co-authors' affiliations", widget=forms.Textarea(attrs={'rows': 2}))
    page_start = forms.IntegerField(required=False, min_value=1, label='First page')
    page_end = forms.IntegerField(required=False, min_value=1, label='Last page')

    def __init__(self, *args, article, **kwargs):
        self.manuscript = article.manuscript
        self.author = article.manuscript.author
        # Which object each field is stored on.
        self.targets = {
            'title': self.manuscript, 'co_authors': self.manuscript, 'affiliations': self.manuscript,
            'first_name': self.author, 'last_name': self.author, 'affiliation': self.author, 'orcid': self.author,
            'page_start': article, 'page_end': article,
        }
        kwargs['initial'] = {name: getattr(target, name) for name, target in self.targets.items()}
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get('page_start'), cleaned.get('page_end')
        if end and not start:
            self.add_error('page_start', 'Enter the first page as well.')
        elif start and end and end < start:
            self.add_error('page_end', 'The last page cannot be before the first page.')
        return cleaned

    def save(self):
        """Save changed fields only. Returns {object: [changed labels]}."""
        changed = {}
        for name, target in self.targets.items():
            if name in self.changed_data:
                setattr(target, name, self.cleaned_data[name])
                changed.setdefault(target, []).append(name)
        for target, names in changed.items():
            target.save(update_fields=names)
        return changed

class RevisionForm(forms.ModelForm):
    class Meta:
        model = Manuscript
        fields = ['title', 'abstract', 'keywords', 'file', 'response_to_reviewers']
        widgets = {
            'abstract': forms.Textarea(attrs={'rows': 8}),
            'response_to_reviewers': forms.Textarea(attrs={'rows': 10, 'placeholder': 'Enter your detailed response to the reviewers here...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-3 border border-slate-300 rounded shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary text-sm dark:bg-card-dark dark:border-slate-600 dark:text-white transition-all duration-200'
            })
