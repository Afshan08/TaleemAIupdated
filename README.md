# TaleemAI: AI-Powered Educational Platform

## Project Overview

TaleemAI is an innovative, AI-driven educational platform designed to enhance math learning through interactive multiple-choice question (MCQ) quizzes, personalized skill assessment, and intelligent chat assistance. Built with Django, it caters to students and teachers, offering a gamified experience with leaderboards, progress tracking, and automated report generation.

This project was developed for hackathon submission, focusing on leveraging open-source datasets and AI agents to create a scalable, user-friendly learning tool. It emphasizes personalized education by adapting to user skill levels (novice to advanced) based on quiz performance.

## Features

- **User Authentication**: Secure signup, login, and logout for students and teachers.
- **Entry Tests**: Randomized 10-question math MCQ quizzes to assess and update user skill levels.
- **Skill Assessment**: Automatic skill level updates (novice, beginner, intermediate, advanced) based on scores.
- **Results and Reports**: View test results; AI-generated reports emailed to users.
- **Leaderboard**: Rank users by highest scores, with personal ranking display.
- **User Profiles**: Track max scores, skill levels, and quiz history.
- **AI Chat**: Interactive chat with an AI agent for queries and assistance.
- **Role-Based Access**: Differentiated experiences for students (quizzes, reports) and teachers (potential future admin features).
- **API Endpoints**: JSON APIs for retrieving test data and results.
- **Responsive UI**: Clean, template-based interface with static assets.

## Tech Stack

- **Backend**: Django 5.2.4 (Python web framework)
- **Database**: PostgreSQL (relational database for user data, MCQs, and responses)
- **Frontend**: HTML, CSS, JavaScript (via Django templates)
- **AI Integration**: Custom Python agents (async functions for report generation and chat queries)
- **Deployment**: Docker and Docker Compose for containerization
- **Other**: dotenv for environment variables, logging for debugging
- **Dataset**: Open-source Maths MCQ Dataset from Kaggle

## Architecture

### Database Models

The platform uses the following key models:

| Model          | Fields                          | Description |
|----------------|---------------------------------|-------------|
| **UserProfile**| user (OneToOne to User), role (teacher/student), skill_level (novice/advanced) | Extends Django's User model with roles and skill tracking. |
| **MCQ**        | question (Text), options_json (JSON), correct_answer (Char), topic (Char) | Stores math MCQs with options and answers. |
| **QuizResponse**| user (ForeignKey), topic (Char), score (Int), answers_json (JSON) | Records user quiz attempts and scores. |
| **Syllabus**   | user (ForeignKey), topics_json (JSON) | Stores personalized syllabi (future expansion). |

### Views and URLs

Key views handle user interactions, with corresponding URL patterns:

| URL Path                  | View Function          | Description |
|---------------------------|-----------------------|-------------|
| `/`                       | home                  | Landing/home page (authenticated vs. guest). |
| `/signup/`                | signup_view           | User registration with role selection. |
| `/login/`                 | login_view            | User login. |
| `/logout/`                | logout_view           | User logout. |
| `/test/`                  | entry_test            | Take entry test (GET: load questions; POST: submit and score). |
| `/results/`               | result_of_entry_test  | View latest test results. |
| `/leaderboard/`           | leaderboard           | Display top 10 users by score. |
| `/profile/`               | profile               | User profile with stats. |
| `/chat/`                  | chat_view             | AI chat interface. |
| `/students/`              | students              | Students page (placeholder). |
| `/about/`                 | contacts              | About/contact page. |
| `/entry_test_results_api/<user_id>/` | get_entry_test_results_api | API: Get user test summary (JSON). |
| `/user_test_data_api/<user_id>/` | get_user_test_data_api | API: Get detailed test data (JSON). |

### Data Flow

1. **Signup/Login**: User creates account, selects role (student/teacher).
2. **Take Test**: Student accesses `/test/`, answers 10 random MCQs.
3. **Scoring**: On submission, calculate score (0-10), update skill level, save QuizResponse.
4. **Report Generation**: AI agent (ReportGenerator) generates and emails a report asynchronously.
5. **View Results**: Access `/results/` or APIs for scores/answers.
6. **Engage Further**: Check leaderboard, profile, or chat with AI for help.

### AI Integration

- **ReportGenerator**: Async function in `agent.py` that analyzes user data and sends personalized email reports post-test.
- **query_agent**: Async function for chat; processes user messages and responds intelligently.
- **MCP Demo**: Files in `datamanager/demo/` (mcp_server.py, mcp_client.py) demonstrate multi-chat protocol integration (experimental).

## Dataset

The MCQ data is sourced from the **Maths MCQ Dataset** on Kaggle (open source). It includes math questions across topics, stored in JSONL format (train.jsonl, validation.jsonl, test.jsonl). The `import_mcqs.py` script imports this data into the `MCQ` model for use in quizzes.

- **Attribution**: Dataset available at [Kaggle Maths MCQ Dataset](https://www.kaggle.com/datasets/maths-mcq-dataset) (replace with actual link if known).
- **Usage**: Questions are randomized for entry tests; topics help in future syllabus personalization.

## Installation and Setup

### Prerequisites
- Python 3.8+
- Docker and Docker Compose


### Steps
1. **Clone the Repository**:
   ```
   cd TaleemAI
   ```

2. **Set Up Environment Variables**:
   - Create a `.env` file in the root directory:
     ```
     SECRET_KEY=your-secret-key-here
     DATABASE_NAME=taleemai_db
     DATABASE_USER=postgres
     DATABASE_PASSWORD=your-password
     DATABASE_HOST=localhost
     DATABASE_PORT=5432
     ```
   - Generate a secure `SECRET_KEY` (e.g., via `python -c "import secrets; print(secrets.token_urlsafe(50))"`).

3. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   ```

4. **Database Setup**:
   - Run migrations:
     ```
     python manage.py makemigrations
     python manage.py migrate
     ```

5. **Import MCQ Data**:
   ```
   python import_mcqs.py
   ```
   - This populates the `MCQ` table from the Kaggle dataset.

6. **Run the Application**:
   - Local: `python manage.py runserver`
   - Access at `http://localhost:8000`

### Docker Setup
- Build and run with Docker Compose:
  ```
  docker-compose up --build
  ```
- PostgreSQL runs in a container; data persists via volumes.

## Usage

1. **Sign Up/Login**: Visit `/signup/` or `/login/`. Select role (student for quizzes).
2. **Take Entry Test**: Go to `/test/`. Answer 10 random math questions.
3. **View Results**: After submission, redirected to `/results/` showing score and skill level.
4. **Explore Features**:
   - **Leaderboard**: `/leaderboard/` – See top performers.
   - **Profile**: `/profile/` – View your stats.
   - **Chat**: `/chat/` – Ask the AI agent questions.
5. **APIs**: Use endpoints like `/entry_test_results_api/1/` for programmatic access (e.g., via Postman).


## API Endpoints

- **GET /entry_test_results_api/<user_id>/**: Returns JSON with username, score, answers, skill_level.
- **GET /user_test_data_api/<user_id>/**: Returns detailed JSON with questions, user answers, correct answers.

Example Response (entry_test_results_api):
```json
{
  "username": "student1",
  "score": 8,
  "answers": {"1": "Option A", "2": "Option B"},
  "skill_level": "advanced",
  "success": true
}
```

## Deployment

- Use Docker Compose for production: `docker-compose up -d`.
- Configure ALLOWED_HOSTS in `settings.py` for your domain.
- Set DEBUG=False and use a production SECRET_KEY.

## Future Enhancements

- Expand to more subjects beyond math.
- Advanced AI: Syllabus personalization, adaptive question difficulty.
- Mobile app integration.
- Teacher dashboard for managing students/quizzes.
- Analytics dashboard with charts.

## Contributing

This is an open-source project.

---

*Developed for Uraanai – Empowering Education with AI.*
