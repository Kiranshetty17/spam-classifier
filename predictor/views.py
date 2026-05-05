import joblib
from pathlib import Path
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Prediction

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / 'model.pkl'
VECTORIZER_PATH = BASE_DIR / 'vectorizer.pkl'
model = None
vectorizer = None

def _load_model_files():
    global model, vectorizer
    if model is None or vectorizer is None:
        if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
            raise FileNotFoundError(
                f"Missing model files. Expected: {MODEL_PATH} and {VECTORIZER_PATH}"
            )
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)


def home(request):
    return render(request, 'home.html')


def register_view(request):
    next_url = request.POST.get('next') or request.GET.get('next') or '/'
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect(next_url)
    return render(request, 'register.html', {'form': form, 'next': next_url})


def login_view(request):
    next_url = request.POST.get('next') or request.GET.get('next') or '/'
    form = AuthenticationForm(request, data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user())
        return redirect(next_url)
    return render(request, 'login.html', {'form': form, 'next': next_url})


def logout_view(request):
    logout(request)
    return redirect('/')


@login_required
def predict_view(request):
    if request.method == 'POST':
        text = request.POST.get('text')

        try:
            _load_model_files()
        except FileNotFoundError as exc:
            return render(request, 'predict.html', {'error': str(exc)})

        vec = vectorizer.transform([text])
        pred = model.predict(vec)[0]
        result = "Spam" if pred == 1 else "Not Spam"

        Prediction.objects.create(
            user=request.user,
            text=text,
            result=result
        )

        return render(request, 'result.html', {'result': result, 'text': text})

    return render(request, 'predict.html')


@login_required
def history_view(request):
    data = Prediction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'history.html', {'data': data})
