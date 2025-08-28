#!/usr/bin/env python3
"""
Sample Data Initialization Script
Creates test data for AI Resume Screening System
"""

import sys
import os
import json
from datetime import datetime, timedelta

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models import DatabaseManager, Candidate

def create_sample_data():
    """Create comprehensive sample data for testing the system."""

    print("🔄 Initializing sample data...")

    # Initialize database
    db = DatabaseManager('resume_screening.db')
    candidate_model = Candidate(db)

    # Sample candidates
    sample_candidates = [
        {
            'name': 'John Doe',
            'email': 'john.doe@example.com',
            'phone': '+1-555-0101',
            'address': '123 Tech Street, San Francisco, CA',
            'linkedin_url': 'https://linkedin.com/in/johndoe',
            'github_url': 'https://github.com/johndoe',
            'total_experience': 5.5,
            'education_level': 'Master of Science in Computer Science',
            'current_company': 'TechCorp Inc',
            'current_designation': 'Senior Software Engineer',
            'preferred_location': 'San Francisco, CA',
            'expected_salary': 120000,
            'demographic_group': 'gender:male,ethnicity:caucasian,age_group:25-34'
        },
        {
            'name': 'Jane Smith',
            'email': 'jane.smith@example.com',
            'phone': '+1-555-0102',
            'address': '456 Data Lane, New York, NY',
            'linkedin_url': 'https://linkedin.com/in/janesmith',
            'github_url': 'https://github.com/janesmith',
            'total_experience': 8.2,
            'education_level': 'PhD in Data Science',
            'current_company': 'DataMine Solutions',
            'current_designation': 'Lead Data Scientist',
            'preferred_location': 'New York, NY',
            'expected_salary': 150000,
            'demographic_group': 'gender:female,ethnicity:caucasian,age_group:30-39'
        },
        {
            'name': 'Alex Rodriguez',
            'email': 'alex.rodriguez@example.com',
            'phone': '+1-555-0103',
            'address': '789 Innovation Blvd, Austin, TX',
            'linkedin_url': 'https://linkedin.com/in/alexrodriguez',
            'github_url': 'https://github.com/alexrodriguez',
            'total_experience': 3.8,
            'education_level': 'Bachelor of Technology in Computer Engineering',
            'current_company': 'StartupXYZ',
            'current_designation': 'Full Stack Developer',
            'preferred_location': 'Austin, TX',
            'expected_salary': 85000,
            'demographic_group': 'gender:male,ethnicity:hispanic,age_group:25-29'
        },
        {
            'name': 'Priya Patel',
            'email': 'priya.patel@example.com',
            'phone': '+1-555-0104',
            'address': '321 Cloud Ave, Seattle, WA',
            'linkedin_url': 'https://linkedin.com/in/priyapatel',
            'total_experience': 6.1,
            'education_level': 'Master of Technology in Information Systems',
            'current_company': 'CloudTech Solutions',
            'current_designation': 'DevOps Engineer',
            'preferred_location': 'Seattle, WA',
            'expected_salary': 110000,
            'demographic_group': 'gender:female,ethnicity:asian,age_group:25-34'
        },
        {
            'name': 'Michael Johnson',
            'email': 'michael.johnson@example.com',
            'phone': '+1-555-0105',
            'address': '654 AI Street, Boston, MA',
            'linkedin_url': 'https://linkedin.com/in/michaeljohnson',
            'total_experience': 12.5,
            'education_level': 'Master of Science in Artificial Intelligence',
            'current_company': 'AI Innovations Corp',
            'current_designation': 'AI Research Director',
            'preferred_location': 'Boston, MA',
            'expected_salary': 180000,
            'demographic_group': 'gender:male,ethnicity:african_american,age_group:35-44'
        }
    ]

    # Create candidates
    candidate_ids = []
    for candidate_data in sample_candidates:
        try:
            candidate_id = candidate_model.create(candidate_data)
            candidate_ids.append(candidate_id)
            print(f"✅ Created candidate: {candidate_data['name']} ({candidate_id})")
        except Exception as e:
            print(f"❌ Failed to create candidate {candidate_data['name']}: {e}")

    # Sample jobs
    sample_jobs = [
        {
            'title': 'Senior Software Engineer',
            'company': 'myOnsite Healthcare LLC',
            'department': 'Engineering',
            'location': 'San Francisco, CA',
            'job_type': 'full-time',
            'experience_level': 'senior',
            'min_experience': 5.0,
            'max_experience': 12.0,
            'salary_min': 120000,
            'salary_max': 160000,
            'description': '''We are seeking a Senior Software Engineer to join our healthcare technology team. 
            The ideal candidate will have strong experience in Python, JavaScript, and cloud technologies. 
            You will be responsible for designing and implementing scalable solutions for our AI-powered 
            healthcare platform. Experience with machine learning and data analysis is a plus.''',
            'requirements': [
                'Bachelor\'s degree in Computer Science or related field',
                '5+ years of software development experience',
                'Proficiency in Python, JavaScript, and SQL',
                'Experience with cloud platforms (AWS, Azure, or GCP)',
                'Knowledge of RESTful APIs and microservices architecture',
                'Experience with agile development methodologies'
            ],
            'responsibilities': [
                'Design and develop scalable web applications',
                'Collaborate with cross-functional teams',
                'Write clean, maintainable code',
                'Participate in code reviews and technical discussions',
                'Mentor junior developers'
            ],
            'benefits': [
                'Competitive salary and equity',
                'Comprehensive health insurance',
                'Flexible work arrangements',
                'Professional development budget',
                'Stock options'
            ],
            'remote_work_allowed': True
        },
        {
            'title': 'Data Scientist',
            'company': 'myOnsite Healthcare LLC',
            'department': 'Analytics',
            'location': 'New York, NY',
            'job_type': 'full-time',
            'experience_level': 'mid',
            'min_experience': 3.0,
            'max_experience': 8.0,
            'salary_min': 100000,
            'salary_max': 140000,
            'description': '''Join our data science team to build ML models that improve healthcare outcomes. 
            You will work with large datasets to extract insights, build predictive models, and develop 
            data-driven solutions. The role requires strong statistical knowledge and programming skills.''',
            'requirements': [
                'Master\'s degree in Data Science, Statistics, or related field',
                '3+ years of data science experience',
                'Proficiency in Python and R',
                'Experience with machine learning frameworks',
                'Strong statistical analysis skills',
                'Experience with SQL and data visualization tools'
            ],
            'responsibilities': [
                'Develop machine learning models',
                'Analyze complex datasets',
                'Create data visualizations and reports',
                'Collaborate with product and engineering teams',
                'Present findings to stakeholders'
            ],
            'benefits': [
                'Competitive salary',
                'Health and dental insurance',
                'Learning and development opportunities',
                'Flexible PTO',
                '401k matching'
            ],
            'remote_work_allowed': False
        },
        {
            'title': 'DevOps Engineer',
            'company': 'myOnsite Healthcare LLC',
            'department': 'Infrastructure',
            'location': 'Austin, TX',
            'job_type': 'full-time',
            'experience_level': 'mid',
            'min_experience': 4.0,
            'max_experience': 10.0,
            'salary_min': 95000,
            'salary_max': 130000,
            'description': '''We need a DevOps Engineer to manage our cloud infrastructure and deployment pipelines. 
            You will work on automation, monitoring, and scaling our healthcare applications. Experience with 
            containerization and CI/CD pipelines is essential.''',
            'requirements': [
                'Bachelor\'s degree in Engineering or related field',
                '4+ years of DevOps experience',
                'Experience with Docker and Kubernetes',
                'Proficiency in AWS or Azure',
                'Knowledge of CI/CD tools (Jenkins, GitLab)',
                'Scripting experience (Python, Bash)'
            ],
            'responsibilities': [
                'Manage cloud infrastructure',
                'Implement CI/CD pipelines',
                'Monitor system performance',
                'Automate deployment processes',
                'Ensure security and compliance'
            ],
            'benefits': [
                'Competitive compensation',
                'Remote work flexibility',
                'Professional certifications',
                'Team building events',
                'Innovation time'
            ],
            'remote_work_allowed': True
        }
    ]

    # Create jobs
    job_ids = []
    for job_data in sample_jobs:
        try:
            job_id = _create_job_record(db, job_data)
            job_ids.append(job_id)
            print(f"✅ Created job: {job_data['title']} ({job_id})")
        except Exception as e:
            print(f"❌ Failed to create job {job_data['title']}: {e}")

    # Create skills taxonomy
    skills_data = [
        {'name': 'Python', 'category': 'technical', 'subcategory': 'programming'},
        {'name': 'JavaScript', 'category': 'technical', 'subcategory': 'programming'},
        {'name': 'SQL', 'category': 'technical', 'subcategory': 'database'},
        {'name': 'Machine Learning', 'category': 'technical', 'subcategory': 'ai'},
        {'name': 'Docker', 'category': 'technical', 'subcategory': 'devops'},
        {'name': 'Kubernetes', 'category': 'technical', 'subcategory': 'devops'},
        {'name': 'AWS', 'category': 'technical', 'subcategory': 'cloud'},
        {'name': 'Leadership', 'category': 'soft', 'subcategory': 'management'},
        {'name': 'Communication', 'category': 'soft', 'subcategory': 'interpersonal'},
        {'name': 'Problem Solving', 'category': 'soft', 'subcategory': 'analytical'}
    ]

    conn = db.get_connection()
    cursor = conn.cursor()

    skill_ids = []
    for skill in skills_data:
        try:
            skill_id = _create_skill_record(cursor, skill)
            skill_ids.append(skill_id)
            print(f"✅ Created skill: {skill['name']} ({skill_id})")
        except Exception as e:
            print(f"❌ Failed to create skill {skill['name']}: {e}")

    conn.commit()
    conn.close()

    print(f"""
🎉 Sample data creation completed!

Created:
- {len(candidate_ids)} candidates
- {len(job_ids)} jobs  
- {len(skill_ids)} skills

You can now:
1. Start the application: python run.py
2. Visit http://localhost:5000
3. Test resume uploads, candidate ranking, and bias analysis
4. Explore the AI-powered features

Next steps:
- Upload sample resumes for the created candidates
- Run candidate ranking for jobs
- Test bias analysis with different demographic groups
- Schedule sample interviews
    """)

def _create_job_record(db_manager, job_data):
    """Create job record in database."""
    import uuid

    job_id = str(uuid.uuid4())

    conn = db_manager.get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO jobs (
            id, title, company, department, location, job_type,
            experience_level, min_experience, max_experience,
            salary_min, salary_max, description, requirements,
            responsibilities, benefits, remote_work_allowed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        job_id,
        job_data.get('title'),
        job_data.get('company'),
        job_data.get('department'),
        job_data.get('location'),
        job_data.get('job_type'),
        job_data.get('experience_level'),
        job_data.get('min_experience', 0),
        job_data.get('max_experience'),
        job_data.get('salary_min'),
        job_data.get('salary_max'),
        job_data.get('description'),
        json.dumps(job_data.get('requirements', [])),
        json.dumps(job_data.get('responsibilities', [])),
        json.dumps(job_data.get('benefits', [])),
        job_data.get('remote_work_allowed', False)
    ))

    conn.commit()
    conn.close()

    return job_id

def _create_skill_record(cursor, skill_data):
    """Create skill record in database."""
    import uuid

    skill_id = str(uuid.uuid4())

    cursor.execute('''
        INSERT INTO skills (
            id, name, category, subcategory, importance_weight
        ) VALUES (?, ?, ?, ?, ?)
    ''', (
        skill_id,
        skill_data.get('name'),
        skill_data.get('category'),
        skill_data.get('subcategory'),
        1.0
    ))

    return skill_id

if __name__ == '__main__':
    try:
        create_sample_data()
    except KeyboardInterrupt:
        print("\n🛑 Sample data creation interrupted by user")
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        sys.exit(1)
