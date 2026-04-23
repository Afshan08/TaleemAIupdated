from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.models import User
from datamanager.forms import SignupForm, LoginForm
from datamanager.models import UserProfile, MCQ, Syllabus, QuizResponse
from django.http import JsonResponse
from .agent import ReportGenerator, query_agent
import logging
import asyncio
from collections import defaultdict
logger = logging.getLogger(__name__)


def home(request):
    if request.user.is_authenticated:
        return render(request, 'home.html', {
            'user': request.user
        })
    else:
        return render(request, 'landing.html')


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data['role']
            UserProfile.objects.create(user=user, role=role)
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')  # Assuming a home view exists; adjust as needed
    else:
        form = SignupForm()
    return render(request, 'registration/signup.html', {'form': form})



def login_view(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user is not None:
                login(request, user)
                messages.success(request, 'Logged in successfully!')
                return redirect('home')  # Assuming a home view exists; adjust as needed
            else:
                messages.error(request, 'Invalid credentials.')
    else:
        form = LoginForm()
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')


def sending_report(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': "The user is not authenticated to get the report."})
    user_profile = UserProfile.objects.get(user=request.user)
    if user_profile.role != 'student':
        return JsonResponse({"error": 'Only students can generate reports.'})
        
    else:
    # Call the ReportGenerator agent asynchronously
        try:
            asyncio.run(ReportGenerator(request.user.id, mail_address=request.user.email))
        except Exception as e:
            return JsonResponse({"error": str(e)})
        JsonResponse({"success": "The report was generated and send"})
    return redirect('home')

def entry_test(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method == 'POST':
        question_ids = request.session.get("entry_test_questions", [])
        questions = MCQ.objects.filter(id__in=question_ids)

        answers = {}
        score = 0
        for question in questions:
            ans_key = request.POST.get(f'question_{question.id}')
            if ans_key:
                selected_value = question.options_json.get(ans_key)
                if selected_value:
                    answers[str(question.id)] = selected_value
                    if selected_value == question.correct_answer:
                        score += 1
        QuizResponse.objects.create(
            user=request.user,
            topic='Entry Test',
            score=score,
            answers_json=answers
        )
        # Update skill level
        user_profile = UserProfile.objects.get(user=request.user)
        if score >= 8:
            user_profile.skill_level = 'advanced'
        elif score >= 6:
            user_profile.skill_level = 'intermediate'
        elif score >= 3:
            user_profile.skill_level = 'beginner'
        else:
            user_profile.skill_level = 'novice'
        user_profile.save()
        messages.success(request, f'Test submitted! Your score: {score}/10. Skill level updated to {user_profile.skill_level}.')
        print("Now going to agents")
        sending_report(request)  # Generate and send the report
        print("Report was sent")
        return redirect('results')
    else:
        # GET request → pick 10 random questions
        questions = list(MCQ.objects.order_by('?')[:10])
        request.session["entry_test_questions"] = [q.id for q in questions]
        return render(request, 'entry_test.html', {
            "user": request.user,
            "questions": questions
        })


def result_of_entry_test(request):
    if not request.user.is_authenticated:
        return redirect('login')

    try:
        response = QuizResponse.objects.filter(user=request.user, topic='Entry Test').latest('score')
    except QuizResponse.DoesNotExist:
        messages.error(request, 'No entry test results found.')
        return redirect('home')

    return render(request, 'entry_test_result.html', {
        'user': request.user,
        'response': response
    })


def get_entry_test_results_api(request, user_id: str):
    try:
        user = UserProfile.objects.get(user__id=user_id)
        response = QuizResponse.objects.filter(
        user=user.user, topic='Entry Test'
        ).order_by('-score').first()

        return JsonResponse({
            "username": user.user.username,   # better than just showing the ID
            "score": response.score,
            "answers": response.answers_json,
            "skill_level": user.skill_level,
            "success": True
        })
    except UserProfile.DoesNotExist:
        logger.warning(f"UserProfile not found for user_id: {user_id}")
        return JsonResponse({"success": False, "error": "UserProfile not found"})
    except QuizResponse.DoesNotExist:
        logger.warning(f"No entry test results found for user_id: {user_id}")
        return JsonResponse({"success": False, "error": "No entry test results found"})
    except Exception as e:
        logger.error(f"Error retrieving entry test results for user_id {user_id}: {str(e)}")
        return JsonResponse({"success": False, "error": str(e)})


def get_user_test_data_api(request, user_id: str):
    try:
        user_profile = UserProfile.objects.get(user__id=user_id)
        quiz_response = QuizResponse.objects.filter(
            user=user_profile.user, topic='Entry Test'
        ).order_by('-id').first()  # Get the latest by id, assuming newer tests have higher id

        if not quiz_response:
            return JsonResponse({"success": False, "error": "No entry test results found"})

        question_ids = list(quiz_response.answers_json.keys())
        mcqs = MCQ.objects.filter(id__in=question_ids)
        mcq_dict = {str(mcq.id): mcq for mcq in mcqs}

        questions_data = []
        for qid in question_ids:
            if qid in mcq_dict:
                mcq = mcq_dict[qid]
                questions_data.append({
                    "id": mcq.id,
                    "question": mcq.question,
                    "options": mcq.options_json,
                    "correct_answer": mcq.correct_answer,
                    "user_answer": quiz_response.answers_json.get(qid, "")
                })

        return JsonResponse({
            "username": user_profile.user.username,
            "score": quiz_response.score,
            "skill_level": user_profile.skill_level,
            "questions": questions_data,
            "success": True
        })
    except UserProfile.DoesNotExist:
        logger.warning(f"UserProfile not found for user_id: {user_id}")
        return JsonResponse({"success": False, "error": "UserProfile not found"})
    except Exception as e:
        logger.error(f"Error retrieving user test data for user_id {user_id}: {str(e)}")
        return JsonResponse({"success": False, "error": str(e)})
    

def students(request):
    return render(request, 'students.html', {
        'user': request.user,
        'students': students
    })

def contacts(request):
    return render(request, 'about.html', {
        'user': request.user,
        'students': students
    })


def leaderboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    # Get all quiz responses for 'Entry Test'
    responses = QuizResponse.objects.filter(topic='Entry Test')

    # Aggregate max score per user
    user_scores = defaultdict(int)
    for resp in responses:
        if resp.score > user_scores[resp.user.id]:
            user_scores[resp.user.id] = resp.score

    # Sort users by max score descending
    sorted_users = sorted(user_scores.items(), key=lambda x: x[1], reverse=True)

    # Get top 10 users
    top_10 = sorted_users[:10]

    # Get user objects for top 10
    user_ids = [user_id for user_id, score in top_10]
    users = User.objects.filter(id__in=user_ids)
    user_dict = {user.id: user for user in users}

    # Prepare leaderboard data
    leaderboard_data = []
    for user_id, score in top_10:
        leaderboard_data.append({
            'username': user_dict[user_id].username,
            'score': score,
            'is_current_user': (user_id == request.user.id)
        })

    # Find current user's rank
    user_rank = None
    for idx, (user_id, score) in enumerate(sorted_users, start=1):
        if user_id == request.user.id:
            user_rank = idx
            user_score = score
            break
    else:
        user_rank = 'Unranked'
        user_score = 0

    context = {
        'leaderboard': leaderboard_data,
        'user_rank': user_rank,
        'user_score': user_score,
        'user': request.user
    }
    return render(request, 'leaderboard.html', context)


def profile(request):
    if not request.user.is_authenticated:
        return redirect('login')

    user_profile = UserProfile.objects.get(user=request.user)
    responses = QuizResponse.objects.filter(user=request.user)
    max_score = max([r.score for r in responses]) if responses else 0

    context = {
        'user': request.user,
        'profile': user_profile,
        'max_score': max_score
    }
    return render(request, 'profile.html', context)


def chat_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if 'chat_history' not in request.session:
        request.session['chat_history'] = []

    if request.method == 'POST':
        user_message = request.POST.get('message', '').strip()
        if user_message:
            # Append user message to chat history
            chat_history = request.session['chat_history']
            chat_history.append({'sender': 'user', 'message': user_message})

            # Call the async query_agent function
            try:
                agent_response = asyncio.run(query_agent(request.user.id, user_message))
            except Exception as e:
                agent_response = f"Error: {str(e)}"

            # Append agent response to chat history
            chat_history.append({'sender': 'agent', 'message': agent_response})

            # Save updated chat history in session
            request.session['chat_history'] = chat_history

    return render(request, 'chat.html', {
        'user': request.user,
        'chat_history': request.session.get('chat_history', [])
    })








