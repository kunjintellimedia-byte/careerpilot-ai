# CareerPilot AI

Know your future before you graduate. An AI-powered Career Roadmap & Skill Gap Analyzer.

## Prerequisites
- Python 3.8+
- Node.js 18+ & npm

## Running the Backend
The backend is powered by FastAPI and uses local AI models.

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(We recommend using a virtual environment like `python -m venv .venv` and activating it first)*
3. Run the development server:
   ```bash
   uvicorn main:app --port 8000 --reload
   ```
   The backend API will be available at http://localhost:8000. You can view the API documentation at http://localhost:8000/api/docs.

## Running the Frontend
The frontend is built with React 19, Vite, and Material-UI.

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the required Node dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   The frontend will be accessible at http://localhost:5173.

## Initial Setup
- The application automatically provisions a SQLite database (`careerpilot.db`) on the first backend run.
- It will also automatically seed the initial dataset (Careers, Skills, Courses, Projects) into the database.
- A default admin account is created:
  - **Email:** `admin@careerpilot.ai`
  - **Password:** `Admin@123`
