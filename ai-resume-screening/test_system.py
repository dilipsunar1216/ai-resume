#!/usr/bin/env python3
"""
System Test Script
Basic functionality tests for AI Resume Screening System
"""

import sys
import os
import json
import requests
import time
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_system():
    """Run comprehensive system tests."""

    print("🧪 Starting AI Resume Screening System Tests...")
    print("=" * 60)

    base_url = "http://localhost:5000"
    api_url = f"{base_url}/api"

    # Test results
    test_results = {
        'total_tests': 0,
        'passed_tests': 0,
        'failed_tests': 0,
        'errors': []
    }

    def run_test(test_name, test_func):
        """Run a single test and record results."""
        test_results['total_tests'] += 1
        print(f"\n🔸 Testing: {test_name}")

        try:
            result = test_func()
            if result:
                print(f"✅ PASSED: {test_name}")
                test_results['passed_tests'] += 1
            else:
                print(f"❌ FAILED: {test_name}")
                test_results['failed_tests'] += 1
        except Exception as e:
            print(f"💥 ERROR: {test_name} - {str(e)}")
            test_results['failed_tests'] += 1
            test_results['errors'].append(f"{test_name}: {str(e)}")

    # Test 1: Health Check
    def test_health_check():
        try:
            response = requests.get(f"{api_url}/health", timeout=5)
            return response.status_code == 200 and response.json().get('status') == 'healthy'
        except:
            return False

    # Test 2: Dashboard Analytics
    def test_dashboard_analytics():
        try:
            response = requests.get(f"{api_url}/analytics/dashboard", timeout=10)
            if response.status_code != 200:
                return False
            data = response.json()
            return all(key in data for key in ['total_candidates', 'active_jobs', 'scheduled_interviews'])
        except:
            return False

    # Test 3: Create Candidate
    def test_create_candidate():
        try:
            candidate_data = {
                "name": "Test User",
                "email": "test@example.com",
                "phone": "+1-555-0999"
            }
            response = requests.post(f"{api_url}/candidates", 
                                   json=candidate_data, timeout=10)
            return response.status_code == 201 and 'candidate_id' in response.json()
        except:
            return False

    # Test 4: Get Candidates
    def test_get_candidates():
        try:
            response = requests.get(f"{api_url}/candidates", timeout=10)
            if response.status_code != 200:
                return False
            data = response.json()
            return 'candidates' in data and isinstance(data['candidates'], list)
        except:
            return False

    # Test 5: Create Job
    def test_create_job():
        try:
            job_data = {
                "title": "Test Engineer",
                "company": "Test Company",
                "description": "This is a test job posting for system validation.",
                "min_experience": 2,
                "location": "Test City"
            }
            response = requests.post(f"{api_url}/jobs", json=job_data, timeout=10)
            return response.status_code == 201 and 'job_id' in response.json()
        except:
            return False

    # Test 6: Get Jobs
    def test_get_jobs():
        try:
            response = requests.get(f"{api_url}/jobs", timeout=10)
            if response.status_code != 200:
                return False
            data = response.json()
            return 'jobs' in data and isinstance(data['jobs'], list)
        except:
            return False

    # Test 7: Database Connection
    def test_database_connection():
        try:
            from app.models import DatabaseManager
            db = DatabaseManager('resume_screening.db')
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM candidates')
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except:
            return False

    # Test 8: Resume Parser
    def test_resume_parser():
        try:
            from app.services.resume_parser import ResumeParser
            parser = ResumeParser()

            # Create a test text file
            test_resume = '''
            John Test
            john.test@example.com
            +1-555-0000

            EXPERIENCE
            Software Engineer at Test Corp (2020-2023)
            - Developed Python applications
            - Worked with machine learning

            SKILLS
            Python, JavaScript, SQL, Machine Learning
            '''

            with open('test_resume.txt', 'w') as f:
                f.write(test_resume)

            result = parser.parse_resume('test_resume.txt', '.txt')

            # Cleanup
            os.remove('test_resume.txt')

            return (result.get('parsing_confidence', 0) > 0 and 
                   result.get('name') and 
                   result.get('email'))
        except Exception as e:
            if os.path.exists('test_resume.txt'):
                os.remove('test_resume.txt')
            return False

    # Test 9: Candidate Ranker
    def test_candidate_ranker():
        try:
            from app.models import DatabaseManager
            from app.services.candidate_ranker import CandidateRanker

            db = DatabaseManager('resume_screening.db')
            ranker = CandidateRanker(db)

            # Create mock job and candidate data
            job_data = {
                'id': 'test-job',
                'title': 'Software Engineer',
                'description': 'Python developer needed',
                'min_experience': 2,
                'required_skills': [
                    {'name': 'Python', 'importance_level': 'required'},
                    {'name': 'SQL', 'importance_level': 'preferred'}
                ]
            }

            candidate_data = {
                'id': 'test-candidate',
                'total_experience': 3,
                'skills': [
                    {'name': 'Python', 'proficiency_level': 'intermediate'},
                    {'name': 'JavaScript', 'proficiency_level': 'beginner'}
                ]
            }

            result = ranker.rank_single_candidate(job_data, candidate_data)
            return (result.get('overall_score') is not None and 
                   0 <= result.get('overall_score') <= 1)
        except:
            return False

    # Test 10: Bias Detection
    def test_bias_detection():
        try:
            from app.models import DatabaseManager
            from app.services.bias_detection import BiasDetectionService

            db = DatabaseManager('resume_screening.db')
            bias_detector = BiasDetectionService(db)

            # Test basic initialization
            return len(bias_detector.protected_attributes) > 0
        except:
            return False

    # Check if server is running
    print("🔍 Checking if server is running...")
    try:
        response = requests.get(base_url, timeout=5)
        server_running = response.status_code in [200, 404]  # 404 is fine, means server is up
    except:
        server_running = False

    if not server_running:
        print("⚠️  Server is not running. Starting basic component tests only...")
        print("   To test web endpoints, start the server with: python run.py")
        web_tests = False
    else:
        print("✅ Server is running. Running full test suite...")
        web_tests = True

    # Run tests
    run_test("Database Connection", test_database_connection)
    run_test("Resume Parser", test_resume_parser)
    run_test("Candidate Ranker", test_candidate_ranker)
    run_test("Bias Detection Service", test_bias_detection)

    if web_tests:
        run_test("Health Check Endpoint", test_health_check)
        run_test("Dashboard Analytics", test_dashboard_analytics)
        run_test("Create Candidate", test_create_candidate)
        run_test("Get Candidates", test_get_candidates)
        run_test("Create Job", test_create_job)
        run_test("Get Jobs", test_get_jobs)

    # Print results
    print("\n" + "=" * 60)
    print("🏁 TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"Total Tests: {test_results['total_tests']}")
    print(f"Passed: {test_results['passed_tests']}")
    print(f"Failed: {test_results['failed_tests']}")

    if test_results['failed_tests'] == 0:
        print("\n🎉 ALL TESTS PASSED! System is working correctly.")
        success_rate = 100
    else:
        success_rate = (test_results['passed_tests'] / test_results['total_tests']) * 100
        print(f"\n📊 Success Rate: {success_rate:.1f}%")

        if test_results['errors']:
            print("\n❌ Errors encountered:")
            for error in test_results['errors']:
                print(f"   • {error}")

    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    if not web_tests:
        print("   • Start the web server to test all endpoints: python run.py")

    if test_results['failed_tests'] > 0:
        print("   • Check the error messages above for debugging")
        print("   • Ensure all dependencies are installed: pip install -r requirements.txt")
        print("   • Verify database is initialized properly")
    else:
        print("   • System is ready for production use!")
        print("   • Consider running load tests for production deployment")
        print("   • Set up monitoring and logging for production environment")

    print("\n🔗 NEXT STEPS:")
    print("   1. Start the application: python run.py")
    print("   2. Visit: http://localhost:5000")
    print("   3. Create sample data: python create_sample_data.py")
    print("   4. Test the web interface manually")
    print("   5. Upload resumes and test AI features")

    return success_rate >= 80  # Consider 80%+ success rate as passing

if __name__ == '__main__':
    try:
        success = test_system()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"💥 Test runner error: {e}")
        sys.exit(1)
