
import os
import re
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import sqlite3

# Text extraction libraries (we'll simulate these for now)
# import PyPDF2
# import docx
# import pdfplumber

# NLP libraries
# import spacy
# import nltk
# from transformers import pipeline

class ResumeParser:
    """Resume parsing service using NLP techniques."""

    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']
        self.skills_database = self._load_skills_database()
        self.education_keywords = self._load_education_keywords()
        self.experience_keywords = self._load_experience_keywords()

    def _load_skills_database(self) -> List[str]:
        """Load comprehensive skills database."""
        # Technical skills
        technical_skills = [
            'Python', 'Java', 'JavaScript', 'C++', 'C#', 'SQL', 'HTML', 'CSS',
            'React', 'Angular', 'Vue.js', 'Node.js', 'Django', 'Flask', 'Spring',
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Git', 'Jenkins',
            'Machine Learning', 'Deep Learning', 'Data Science', 'Analytics',
            'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
            'Linux', 'Unix', 'Windows', 'MacOS', 'REST API', 'GraphQL',
            'MongoDB', 'PostgreSQL', 'MySQL', 'Redis', 'Elasticsearch'
        ]

        # Soft skills
        soft_skills = [
            'Leadership', 'Communication', 'Problem Solving', 'Teamwork',
            'Project Management', 'Critical Thinking', 'Creativity',
            'Time Management', 'Adaptability', 'Collaboration',
            'Analytical Skills', 'Decision Making', 'Negotiation',
            'Customer Service', 'Presentation Skills'
        ]

        return technical_skills + soft_skills

    def _load_education_keywords(self) -> List[str]:
        """Load education-related keywords."""
        return [
            'Bachelor', 'Master', 'PhD', 'Doctorate', 'Associate',
            'B.Sc', 'M.Sc', 'MBA', 'B.Tech', 'M.Tech', 'B.E', 'M.E',
            'University', 'College', 'Institute', 'School',
            'Computer Science', 'Engineering', 'Business', 'Management',
            'Mathematics', 'Physics', 'Chemistry', 'Biology'
        ]

    def _load_experience_keywords(self) -> List[str]:
        """Load experience-related keywords."""
        return [
            'Software Engineer', 'Data Scientist', 'Project Manager',
            'Business Analyst', 'Product Manager', 'DevOps Engineer',
            'Full Stack Developer', 'Frontend Developer', 'Backend Developer',
            'Machine Learning Engineer', 'Data Analyst', 'QA Engineer',
            'System Administrator', 'Database Administrator', 'Architect',
            'Team Lead', 'Senior', 'Junior', 'Intern', 'Manager', 'Director'
        ]

    def extract_text_from_file(self, file_path: str, file_type: str) -> str:
        """Extract text from different file formats."""
        try:
            if file_type.lower() == '.txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()

            elif file_type.lower() == '.pdf':
                # Simulate PDF text extraction
                return self._simulate_pdf_extraction(file_path)

            elif file_type.lower() in ['.docx', '.doc']:
                # Simulate Word document text extraction
                return self._simulate_docx_extraction(file_path)

            else:
                raise ValueError(f"Unsupported file format: {file_type}")

        except Exception as e:
            print(f"Error extracting text from {file_path}: {str(e)}")
            return ""

    def _simulate_pdf_extraction(self, file_path: str) -> str:
        """Simulate PDF text extraction."""
        # In real implementation, use PyPDF2 or pdfplumber
        return '''
        John Doe
        Software Engineer
        Email: john.doe@email.com
        Phone: +1-555-0123

        EXPERIENCE
        Senior Software Engineer at Tech Corp (2020-2023)
        - Led development of microservices architecture using Python and Docker
        - Implemented machine learning models for data analysis
        - Managed team of 5 developers

        Software Engineer at StartupXYZ (2018-2020)
        - Developed web applications using React and Node.js
        - Built REST APIs and integrated with third-party services

        EDUCATION
        Master of Science in Computer Science
        Stanford University (2016-2018)

        Bachelor of Technology in Computer Engineering
        IIT Delhi (2012-2016)

        SKILLS
        Programming: Python, JavaScript, Java, C++
        Frameworks: Django, React, Node.js, Flask
        Technologies: Docker, Kubernetes, AWS, Git
        Databases: PostgreSQL, MongoDB, Redis
        Machine Learning: TensorFlow, PyTorch, Scikit-learn
        '''

    def _simulate_docx_extraction(self, file_path: str) -> str:
        """Simulate Word document text extraction."""
        # In real implementation, use python-docx
        return '''
        Jane Smith
        Data Scientist
        jane.smith@email.com
        +1-555-0124

        PROFESSIONAL EXPERIENCE

        Senior Data Scientist | DataTech Inc. | 2021-Present
        • Developed predictive models using machine learning algorithms
        • Analyzed large datasets using Python and SQL
        • Created data visualizations and reports for stakeholders
        • Led cross-functional teams on analytics projects

        Data Analyst | Analytics Corp | 2019-2021
        • Performed statistical analysis on customer behavior data
        • Built automated reporting pipelines
        • Collaborated with product teams on A/B testing

        EDUCATION

        Ph.D. in Data Science
        MIT | 2017-2019

        M.S. in Statistics
        UC Berkeley | 2015-2017

        TECHNICAL SKILLS

        Programming: Python, R, SQL, Scala
        Machine Learning: TensorFlow, PyTorch, scikit-learn, XGBoost
        Data Tools: Pandas, NumPy, Matplotlib, Seaborn, Plotly
        Cloud: AWS, GCP, Azure
        Databases: PostgreSQL, MySQL, MongoDB, Cassandra
        '''

    def parse_resume(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Parse resume and extract structured information."""
        # Extract raw text
        raw_text = self.extract_text_from_file(file_path, file_type)

        if not raw_text.strip():
            return {
                'parsing_confidence': 0.0,
                'error': 'Failed to extract text from file'
            }

        # Extract structured information
        parsed_data = {
            'name': self._extract_name(raw_text),
            'email': self._extract_email(raw_text),
            'phone': self._extract_phone(raw_text),
            'skills': self._extract_skills(raw_text),
            'experience': self._extract_experience(raw_text),
            'education': self._extract_education(raw_text),
            'certifications': self._extract_certifications(raw_text),
            'total_experience': self._calculate_total_experience(raw_text),
            'raw_text': raw_text
        }

        # Calculate parsing confidence
        confidence = self._calculate_parsing_confidence(parsed_data)
        parsed_data['parsing_confidence'] = confidence

        return parsed_data

    def _extract_name(self, text: str) -> Optional[str]:
        """Extract candidate name from text."""
        lines = text.strip().split('\n')
        # Usually name is in the first few lines
        for line in lines[:5]:
            line = line.strip()
            if line and len(line.split()) >= 2 and not '@' in line and not any(char.isdigit() for char in line):
                # Check if line looks like a name
                words = line.split()
                if len(words) >= 2 and all(word.isalpha() or word.replace('.', '').isalpha() for word in words):
                    return line
        return None

    def _extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None

    def _extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text."""
        phone_patterns = [
            r'\b\d{3}-\d{3}-\d{4}\b',  # 123-456-7890
            r'\b\d{10}\b',  # 1234567890
            r'\+\d{1,3}-\d{3}-\d{3}-\d{4}\b',  # +1-123-456-7890
            r'\(\d{3}\)\s*\d{3}-\d{4}\b'  # (123) 456-7890
        ]

        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None

    def _extract_skills(self, text: str) -> List[Dict[str, Any]]:
        """Extract skills from text."""
        found_skills = []
        text_lower = text.lower()

        for skill in self.skills_database:
            if skill.lower() in text_lower:
                # Estimate experience level based on context
                skill_context = self._get_skill_context(text, skill)
                proficiency = self._estimate_proficiency(skill_context)

                found_skills.append({
                    'name': skill,
                    'category': self._categorize_skill(skill),
                    'proficiency_level': proficiency,
                    'context': skill_context[:100]  # First 100 chars of context
                })

        return found_skills

    def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience from text."""
        experiences = []

        # Look for experience patterns
        experience_patterns = [
            r'(\d{4})\s*[-–]\s*(\d{4}|Present|present|Current|current)',
            r'(\d{4})\s*to\s*(\d{4}|Present|present|Current|current)',
            r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|Present|present|Current|current)'
        ]

        lines = text.split('\n')
        current_experience = {}

        for i, line in enumerate(lines):
            line = line.strip()

            # Check for job titles
            for job_title in self.experience_keywords:
                if job_title.lower() in line.lower():
                    if current_experience:
                        experiences.append(current_experience)

                    current_experience = {
                        'title': job_title,
                        'company': self._extract_company_from_line(line),
                        'duration': self._extract_duration_from_context(lines[max(0, i-2):i+3]),
                        'responsibilities': []
                    }
                    break

            # Collect responsibilities (lines starting with bullet points or dashes)
            if current_experience and (line.startswith('•') or line.startswith('-') or line.startswith('*')):
                current_experience['responsibilities'].append(line.strip('•-* '))

        if current_experience:
            experiences.append(current_experience)

        return experiences

    def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information from text."""
        education = []

        for keyword in self.education_keywords:
            if keyword.lower() in text.lower():
                # Find context around education keyword
                context = self._get_skill_context(text, keyword)

                education_entry = {
                    'degree': keyword,
                    'institution': self._extract_institution_from_context(context),
                    'year': self._extract_year_from_context(context),
                    'context': context[:200]
                }

                education.append(education_entry)

        return education

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications from text."""
        cert_keywords = [
            'certified', 'certification', 'certificate',
            'AWS Certified', 'Google Cloud', 'Microsoft Certified',
            'Cisco', 'Oracle Certified', 'PMP', 'Scrum Master'
        ]

        certifications = []
        text_lower = text.lower()

        for cert in cert_keywords:
            if cert.lower() in text_lower:
                context = self._get_skill_context(text, cert)
                certifications.append(cert)

        return certifications

    def _calculate_total_experience(self, text: str) -> float:
        """Calculate total years of experience."""
        # Extract all years from text
        years = re.findall(r'\b(19|20)\d{2}\b', text)
        current_year = datetime.now().year

        if len(years) >= 2:
            # Assume earliest year is start of career
            earliest_year = min([int(year) for year in years])
            return max(0, current_year - earliest_year)

        # Look for explicit experience mentions
        exp_patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*yrs?\s*experience',
            r'experience\s*of\s*(\d+)\+?\s*years?'
        ]

        for pattern in exp_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                return float(matches[0])

        return 0.0

    def _calculate_parsing_confidence(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate confidence score based on extracted data completeness."""
        confidence_factors = []

        # Name extraction
        confidence_factors.append(1.0 if parsed_data.get('name') else 0.0)

        # Email extraction
        confidence_factors.append(1.0 if parsed_data.get('email') else 0.0)

        # Phone extraction
        confidence_factors.append(0.8 if parsed_data.get('phone') else 0.0)

        # Skills extraction
        skills_count = len(parsed_data.get('skills', []))
        confidence_factors.append(min(1.0, skills_count / 10.0))

        # Experience extraction
        exp_count = len(parsed_data.get('experience', []))
        confidence_factors.append(min(1.0, exp_count / 3.0))

        # Education extraction
        edu_count = len(parsed_data.get('education', []))
        confidence_factors.append(min(1.0, edu_count / 2.0))

        return sum(confidence_factors) / len(confidence_factors)

    def _get_skill_context(self, text: str, skill: str) -> str:
        """Get context around a skill mention."""
        skill_index = text.lower().find(skill.lower())
        if skill_index == -1:
            return ""

        start = max(0, skill_index - 100)
        end = min(len(text), skill_index + len(skill) + 100)
        return text[start:end]

    def _estimate_proficiency(self, context: str) -> str:
        """Estimate skill proficiency based on context."""
        context_lower = context.lower()

        if any(word in context_lower for word in ['expert', 'senior', 'lead', 'architect', 'advanced']):
            return 'expert'
        elif any(word in context_lower for word in ['proficient', 'experienced', 'intermediate']):
            return 'intermediate'
        elif any(word in context_lower for word in ['basic', 'beginner', 'learning', 'familiar']):
            return 'beginner'
        else:
            return 'intermediate'  # Default

    def _categorize_skill(self, skill: str) -> str:
        """Categorize skill as technical or soft skill."""
        soft_skills = {
            'leadership', 'communication', 'problem solving', 'teamwork',
            'project management', 'critical thinking', 'creativity'
        }

        if skill.lower() in soft_skills:
            return 'soft'
        else:
            return 'technical'

    def _extract_company_from_line(self, line: str) -> Optional[str]:
        """Extract company name from a job title line."""
        # Look for patterns like "at Company" or "| Company"
        patterns = [
            r'at\s+([^|\n]+)',
            r'\|\s+([^|\n]+)',
            r'@\s+([^|\n]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, line)
            if match:
                return match.group(1).strip()

        return None

    def _extract_duration_from_context(self, lines: List[str]) -> Optional[str]:
        """Extract duration from context lines."""
        for line in lines:
            # Look for year patterns
            if re.search(r'\d{4}.*\d{4}', line) or 'present' in line.lower():
                return line.strip()
        return None

    def _extract_institution_from_context(self, context: str) -> Optional[str]:
        """Extract institution name from context."""
        # Look for university/college names
        institution_patterns = [
            r'University of\s+([^\n]+)',
            r'([^\n]+)\s+University',
            r'([^\n]+)\s+College',
            r'([^\n]+)\s+Institute'
        ]

        for pattern in institution_patterns:
            match = re.search(pattern, context)
            if match:
                return match.group(1).strip()

        return None

    def _extract_year_from_context(self, context: str) -> Optional[int]:
        """Extract graduation year from context."""
        years = re.findall(r'\b(19|20)\d{2}\b', context)
        if years:
            # Return the latest year (graduation year)
            return int(max(years))
        return None


# Test the resume parser
if __name__ == "__main__":
    parser = ResumeParser()

    # Test with a simulated resume file
    test_file_path = "test_resume.txt"
    with open(test_file_path, 'w') as f:
        f.write(parser._simulate_pdf_extraction(""))

    result = parser.parse_resume(test_file_path, '.txt')
    print("Resume parsing result:")
    print(json.dumps(result, indent=2))

    # Clean up
    os.remove(test_file_path)
