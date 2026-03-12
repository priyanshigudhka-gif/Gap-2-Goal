# Gap-2-Goal
Gap2Goal – Intelligent Skill Gap Analysis & Role Prediction System

Gap2Goal is a Machine Learning powered web application that helps engineering students identify skill gaps, predict suitable career roles, and generate a structured learning roadmap to achieve their career goals.
The system analyzes user skills, predicts roles using a trained ML model, performs skill gap analysis, and visualizes progress through an interactive dashboard.

Features
AI-based career role prediction using Machine Learning
Skill gap detection based on required role skills
Resume readiness score calculation
Structured learning roadmap (Basic → Intermediate → Advanced)
Interactive skill completion tracking
Dynamic dashboard with visual analytics
Top 3 role suggestions when AI prediction is selected

System Workflow
User enters details such as branch, year, domain, and skills.
If "Let AI Predict" is selected, the ML model predicts the top suitable roles.
User selects a role.
System compares user skills with required role skills.
Skill gap analysis identifies matched and missing skills.
A structured learning roadmap is generated.
Progress is tracked through checkboxes.
Dashboard visualizes learning progress through charts.



Tech Stack

Frontend
HTML
CSS
Bootstrap 5
JavaScript

Backend
Python
Flask

Machine Learning
TF-IDF Vectorization
Logistic Regression
Scikit-learn

Libraries
NumPy
Pandas
Joblib

Visualization
Matplotlib

Database
MySQL (via XAMPP)

Development Tools
Visual Studio Code
XAMPP


Machine Learning Model
The system uses a supervised multi-class classification model to predict job roles based on skills.

Dataset
CSV-based dataset
800 rows
10 engineering roles
Synthetic skill combinations

ML Workflow
Text preprocessing
TF-IDF vectorization
Logistic Regression training
Train-test split
Model evaluation
Model persistence using joblib


Saved Models:
models/model.pkl
models/tfidf.pkl


Database Structure

Database Name: gap2goal

Tables

roles
Stores available career roles.
| id | role_name |

skills
Stores required skills for each role.
| id | role_id | skill_name | level |


Levels:
Basic
Intermediate
Advanced

users
Stores user input details.
| id | branch | year | domain | skills | role | created_at |

progress
Tracks skill completion progress.
| id | user_id | skill_id | completed | completed_at |




Project Structure
Gap2Goal_Project
│
├── app.py
├── train_model.py
├── load_skills.py
├── database.sql
├── requirements.txt
│
├── datasets
│   ├── role_dataset.csv
│   └── skills_dataset.csv
│
├── models
│   ├── model.pkl
│   └── tfidf.pkl
│
├── static
│   ├── css
│   ├── js
│   └── charts
│
├── templates
│   ├── base.html
│   ├── index.html
│   ├── role_selection.html
│   ├── analysis.html
│   ├── roadmap.html
│   └── dashboard.html



Installation & Setup
1. Clone the Repository
git clone https://github.com/yourusername/gap2goal.git
cd gap2goal
2. Install Dependencies
pip install -r requirements.txt
3. Start MySQL (XAMPP)
Open XAMPP Control Panel and start:
Apache
MySQL
4. Create Database
Import the SQL file:
database.sql
This will create all required tables.
5. Train ML Model (If Needed)
python train_model.py
6. Load Skills Dataset
python load_skills.py
7. Run the Application
python app.py
8. Open Browser
http://127.0.0.1:5000


Dashboard Visualization
The dashboard displays progress through:
Bar Chart (Completed vs Remaining Skills)
Pie Chart (Skill Gap Percentage)
Line Chart (Progress Over Time)
Charts are generated dynamically using Matplotlib.

Advantages
Provides AI-based career guidance
Identifies skill gaps accurately
Generates structured learning roadmap
Tracks progress dynamically
Improves career readiness for students

Future Scope
Integration with job market APIs
Course recommendations from learning platforms
Advanced ML models for better predictions
Cloud deployment for large-scale access
Resume analysis and feedback system

License
This project is developed for educational and research purposes.
