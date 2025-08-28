
import json
import math
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import re

class CandidateRanker:
    """Candidate ranking service using semantic matching and scoring algorithms."""

    def __init__(self, db_manager):
        self.db = db_manager
        self.skill_weights = {
            'required': 1.0,
            'preferred': 0.7,
            'nice-to-have': 0.3
        }
        self.experience_weights = {
            'skill_match': 0.4,
            'experience_relevance': 0.3,
            'education_fit': 0.2,
            'cultural_fit': 0.1
        }

    def rank_candidates_for_job(self, job_id: str, candidate_ids: List[str]) -> List[Dict[str, Any]]:
        """Rank multiple candidates for a specific job."""
        job_data = self._get_job_data(job_id)
        if not job_data:
            raise ValueError(f"Job {job_id} not found")

        rankings = []

        for candidate_id in candidate_ids:
            candidate_data = self._get_candidate_data(candidate_id)
            if candidate_data:
                ranking = self.rank_single_candidate(job_data, candidate_data)
                ranking['candidate_id'] = candidate_id
                ranking['job_id'] = job_id
                rankings.append(ranking)

        # Sort by overall score (descending)
        rankings.sort(key=lambda x: x['overall_score'], reverse=True)

        # Assign rank positions
        for i, ranking in enumerate(rankings):
            ranking['rank_position'] = i + 1

        return rankings

    def rank_single_candidate(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Rank a single candidate against job requirements."""

        # Calculate individual scores
        skill_score = self._calculate_skill_match_score(job_data, candidate_data)
        experience_score = self._calculate_experience_score(job_data, candidate_data)
        education_score = self._calculate_education_score(job_data, candidate_data)
        cultural_fit_score = self._calculate_cultural_fit_score(job_data, candidate_data)

        # Calculate weighted overall score
        overall_score = (
            skill_score['score'] * self.experience_weights['skill_match'] +
            experience_score['score'] * self.experience_weights['experience_relevance'] +
            education_score['score'] * self.experience_weights['education_fit'] +
            cultural_fit_score['score'] * self.experience_weights['cultural_fit']
        )

        # Identify skill gaps and strengths
        skill_gaps = self._identify_skill_gaps(job_data, candidate_data)
        strengths = self._identify_strengths(job_data, candidate_data)

        # Generate recommendations
        recommendations = self._generate_recommendations(job_data, candidate_data, skill_gaps)

        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(skill_score, experience_score, education_score)

        return {
            'overall_score': round(overall_score, 3),
            'skill_match_score': round(skill_score['score'], 3),
            'experience_score': round(experience_score['score'], 3),
            'education_score': round(education_score['score'], 3),
            'cultural_fit_score': round(cultural_fit_score['score'], 3),
            'scoring_breakdown': {
                'skill_details': skill_score['details'],
                'experience_details': experience_score['details'],
                'education_details': education_score['details'],
                'cultural_fit_details': cultural_fit_score['details']
            },
            'skill_gaps': skill_gaps,
            'strengths': strengths,
            'recommendations': recommendations,
            'confidence_score': round(confidence_score, 3),
            'analysis_timestamp': datetime.now().isoformat()
        }

    def _get_job_data(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve job data including requirements."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get job details
        cursor.execute('SELECT * FROM jobs WHERE id = ?', (job_id,))
        job = cursor.fetchone()

        if not job:
            conn.close()
            return None

        job_dict = dict(job)

        # Get job skills
        cursor.execute('''
            SELECT s.name, s.category, js.importance_level, js.min_experience, js.weight
            FROM job_skills js
            JOIN skills s ON js.skill_id = s.id
            WHERE js.job_id = ?
        ''', (job_id,))

        job_skills = cursor.fetchall()
        job_dict['required_skills'] = [dict(row) for row in job_skills]

        conn.close()
        return job_dict

    def _get_candidate_data(self, candidate_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve candidate data including parsed resume information."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get candidate details
        cursor.execute('SELECT * FROM candidates WHERE id = ?', (candidate_id,))
        candidate = cursor.fetchone()

        if not candidate:
            conn.close()
            return None

        candidate_dict = dict(candidate)

        # Get candidate skills
        cursor.execute('''
            SELECT s.name, s.category, cs.proficiency_level, cs.years_of_experience, cs.confidence_score
            FROM candidate_skills cs
            JOIN skills s ON cs.skill_id = s.id
            WHERE cs.candidate_id = ?
        ''', (candidate_id,))

        candidate_skills = cursor.fetchall()
        candidate_dict['skills'] = [dict(row) for row in candidate_skills]

        # Get resume data
        cursor.execute('''
            SELECT parsed_data, extracted_experience, extracted_education
            FROM resumes
            WHERE candidate_id = ?
            ORDER BY created_at DESC
            LIMIT 1
        ''', (candidate_id,))

        resume = cursor.fetchone()
        if resume:
            candidate_dict['resume_data'] = {
                'parsed_data': json.loads(resume['parsed_data'] or '{}'),
                'experience': json.loads(resume['extracted_experience'] or '[]'),
                'education': json.loads(resume['extracted_education'] or '[]')
            }

        conn.close()
        return candidate_dict

    def _calculate_skill_match_score(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate skill matching score using semantic similarity."""
        required_skills = job_data.get('required_skills', [])
        candidate_skills = candidate_data.get('skills', [])

        if not required_skills:
            return {'score': 0.0, 'details': {'reason': 'No required skills defined'}}

        # Create skill maps for easy lookup
        candidate_skill_map = {skill['name'].lower(): skill for skill in candidate_skills}

        skill_matches = []
        total_weighted_score = 0.0
        total_weight = 0.0

        for required_skill in required_skills:
            skill_name = required_skill['name'].lower()
            importance_weight = self.skill_weights.get(required_skill['importance_level'], 0.5)

            total_weight += importance_weight

            if skill_name in candidate_skill_map:
                # Direct match found
                candidate_skill = candidate_skill_map[skill_name]

                # Calculate proficiency score
                proficiency_score = self._calculate_proficiency_score(
                    candidate_skill['proficiency_level'],
                    candidate_skill.get('years_of_experience', 0),
                    required_skill.get('min_experience', 0)
                )

                skill_score = proficiency_score * importance_weight
                total_weighted_score += skill_score

                skill_matches.append({
                    'skill': required_skill['name'],
                    'match_type': 'exact',
                    'candidate_proficiency': candidate_skill['proficiency_level'],
                    'required_experience': required_skill.get('min_experience', 0),
                    'candidate_experience': candidate_skill.get('years_of_experience', 0),
                    'score': round(proficiency_score, 3),
                    'weighted_score': round(skill_score, 3)
                })
            else:
                # Check for semantic matches
                semantic_match = self._find_semantic_skill_match(skill_name, candidate_skills)

                if semantic_match:
                    # Partial match found
                    semantic_score = semantic_match['similarity'] * 0.8  # Reduce score for semantic matches
                    skill_score = semantic_score * importance_weight
                    total_weighted_score += skill_score

                    skill_matches.append({
                        'skill': required_skill['name'],
                        'match_type': 'semantic',
                        'matched_skill': semantic_match['skill_name'],
                        'similarity': semantic_match['similarity'],
                        'score': round(semantic_score, 3),
                        'weighted_score': round(skill_score, 3)
                    })
                else:
                    # No match found
                    skill_matches.append({
                        'skill': required_skill['name'],
                        'match_type': 'missing',
                        'score': 0.0,
                        'weighted_score': 0.0
                    })

        final_score = total_weighted_score / total_weight if total_weight > 0 else 0.0

        return {
            'score': final_score,
            'details': {
                'matches': skill_matches,
                'total_required_skills': len(required_skills),
                'matched_skills': len([m for m in skill_matches if m['score'] > 0]),
                'total_weighted_score': round(total_weighted_score, 3),
                'total_weight': round(total_weight, 3)
            }
        }

    def _calculate_experience_score(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate experience relevance score."""
        min_experience = job_data.get('min_experience', 0)
        max_experience = job_data.get('max_experience', float('inf'))
        candidate_experience = candidate_data.get('total_experience', 0)

        # Base experience score
        if candidate_experience < min_experience:
            experience_score = candidate_experience / min_experience if min_experience > 0 else 0
        elif candidate_experience > max_experience:
            # Penalize over-qualification slightly
            experience_score = max(0.8, 1 - (candidate_experience - max_experience) * 0.05)
        else:
            experience_score = 1.0

        # Industry/role relevance score
        relevance_score = self._calculate_role_relevance(job_data, candidate_data)

        # Combine scores
        final_score = (experience_score * 0.6) + (relevance_score * 0.4)

        return {
            'score': final_score,
            'details': {
                'required_min': min_experience,
                'required_max': max_experience,
                'candidate_experience': candidate_experience,
                'experience_score': round(experience_score, 3),
                'relevance_score': round(relevance_score, 3),
                'final_score': round(final_score, 3)
            }
        }

    def _calculate_education_score(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate education fit score."""
        # Extract education requirements from job description
        job_description = job_data.get('description', '').lower()
        requirements = job_data.get('requirements', '').lower() if isinstance(job_data.get('requirements'), str) else ''

        # Education level mapping
        education_levels = {
            'phd': 5, 'doctorate': 5, 'doctoral': 5,
            'master': 4, 'masters': 4, 'mba': 4, 'm.s': 4, 'm.sc': 4,
            'bachelor': 3, 'bachelors': 3, 'b.s': 3, 'b.sc': 3, 'b.tech': 3, 'b.e': 3,
            'associate': 2, 'diploma': 2,
            'high school': 1, 'secondary': 1
        }

        candidate_education = candidate_data.get('education_level', '').lower()
        candidate_level = 0

        # Find candidate's highest education level
        for edu_key, level in education_levels.items():
            if edu_key in candidate_education:
                candidate_level = max(candidate_level, level)

        # Determine required education level
        required_level = 0
        for edu_key, level in education_levels.items():
            if edu_key in job_description or edu_key in requirements:
                required_level = max(required_level, level)

        # Calculate education score
        if required_level == 0:  # No specific requirement
            education_score = 0.8  # Neutral score
        elif candidate_level >= required_level:
            education_score = 1.0
        elif candidate_level == required_level - 1:
            education_score = 0.8  # Close match
        elif candidate_level == required_level - 2:
            education_score = 0.6  # Acceptable
        else:
            education_score = 0.3  # Below requirements

        return {
            'score': education_score,
            'details': {
                'required_level': required_level,
                'candidate_level': candidate_level,
                'candidate_education': candidate_data.get('education_level', 'Not specified'),
                'score_explanation': self._get_education_explanation(required_level, candidate_level)
            }
        }

    def _calculate_cultural_fit_score(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cultural fit score based on soft skills and company alignment."""
        # This is a simplified implementation
        # In a real system, this would use more sophisticated cultural fit algorithms

        # Location preference match
        location_score = 0.8  # Default neutral
        if job_data.get('location') and candidate_data.get('preferred_location'):
            if job_data['location'].lower() in candidate_data['preferred_location'].lower():
                location_score = 1.0

        # Remote work alignment
        remote_score = 0.8  # Default neutral
        if job_data.get('remote_work_allowed'):
            remote_score = 1.0  # Flexible options generally good

        # Soft skills match
        soft_skills_score = self._calculate_soft_skills_match(job_data, candidate_data)

        # Company size preference (simulated)
        company_size_score = 0.8

        cultural_fit_score = (location_score * 0.3 + remote_score * 0.2 + 
                             soft_skills_score * 0.4 + company_size_score * 0.1)

        return {
            'score': cultural_fit_score,
            'details': {
                'location_match': round(location_score, 3),
                'remote_work_alignment': round(remote_score, 3),
                'soft_skills_match': round(soft_skills_score, 3),
                'company_size_match': round(company_size_score, 3)
            }
        }

    def _calculate_proficiency_score(self, proficiency_level: str, 
                                   candidate_years: float, required_years: float) -> float:
        """Calculate proficiency score based on level and experience."""
        level_scores = {
            'expert': 1.0,
            'advanced': 0.9,
            'intermediate': 0.7,
            'beginner': 0.4,
            'basic': 0.3
        }

        base_score = level_scores.get(proficiency_level.lower(), 0.5)

        # Adjust based on experience
        if required_years > 0:
            experience_multiplier = min(1.2, candidate_years / required_years)
            return min(1.0, base_score * experience_multiplier)

        return base_score

    def _find_semantic_skill_match(self, required_skill: str, candidate_skills: List[Dict]) -> Optional[Dict]:
        """Find semantic matches for skills using simple string similarity."""
        best_match = None
        best_similarity = 0.6  # Minimum similarity threshold

        for candidate_skill in candidate_skills:
            similarity = self._calculate_string_similarity(required_skill, candidate_skill['name'].lower())
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = {
                    'skill_name': candidate_skill['name'],
                    'similarity': similarity
                }

        return best_match

    def _calculate_string_similarity(self, str1: str, str2: str) -> float:
        """Calculate string similarity using Jaccard similarity."""
        set1 = set(str1.lower().split())
        set2 = set(str2.lower().split())

        intersection = set1.intersection(set2)
        union = set1.union(set2)

        return len(intersection) / len(union) if union else 0.0

    def _calculate_role_relevance(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> float:
        """Calculate how relevant candidate's experience is to the job role."""
        job_title = job_data.get('title', '').lower()
        job_description = job_data.get('description', '').lower()

        candidate_designation = candidate_data.get('current_designation', '').lower()

        # Simple keyword matching for role relevance
        job_keywords = set(re.findall(r'\b\w+\b', job_title + ' ' + job_description))
        candidate_keywords = set(re.findall(r'\b\w+\b', candidate_designation))

        if not job_keywords:
            return 0.5

        overlap = job_keywords.intersection(candidate_keywords)
        return len(overlap) / len(job_keywords)

    def _calculate_soft_skills_match(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> float:
        """Calculate soft skills alignment."""
        # Extract soft skills from job description
        soft_skill_keywords = [
            'leadership', 'communication', 'teamwork', 'problem solving',
            'critical thinking', 'creativity', 'adaptability', 'collaboration'
        ]

        job_description = job_data.get('description', '').lower()
        candidate_skills = [skill['name'].lower() for skill in candidate_data.get('skills', [])]

        required_soft_skills = [skill for skill in soft_skill_keywords if skill in job_description]
        matched_skills = [skill for skill in required_soft_skills if skill in candidate_skills]

        return len(matched_skills) / len(required_soft_skills) if required_soft_skills else 0.8

    def _identify_skill_gaps(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> List[str]:
        """Identify skills that the candidate is missing."""
        required_skills = {skill['name'].lower() for skill in job_data.get('required_skills', [])}
        candidate_skills = {skill['name'].lower() for skill in candidate_data.get('skills', [])}

        return list(required_skills - candidate_skills)

    def _identify_strengths(self, job_data: Dict[str, Any], candidate_data: Dict[str, Any]) -> List[str]:
        """Identify candidate's key strengths relevant to the job."""
        strengths = []

        # High proficiency skills that match job requirements
        required_skills = {skill['name'].lower(): skill for skill in job_data.get('required_skills', [])}

        for candidate_skill in candidate_data.get('skills', []):
            skill_name = candidate_skill['name'].lower()
            if (skill_name in required_skills and 
                candidate_skill.get('proficiency_level', '').lower() in ['expert', 'advanced']):
                strengths.append(f"Strong {candidate_skill['name']} skills")

        # Experience level
        if candidate_data.get('total_experience', 0) >= job_data.get('min_experience', 0):
            strengths.append("Meets experience requirements")

        return strengths

    def _generate_recommendations(self, job_data: Dict[str, Any], 
                                candidate_data: Dict[str, Any], skill_gaps: List[str]) -> List[str]:
        """Generate interview and hiring recommendations."""
        recommendations = []

        if skill_gaps:
            recommendations.append(f"Assess proficiency in: {', '.join(skill_gaps[:3])}")

        # Experience-based recommendations
        candidate_exp = candidate_data.get('total_experience', 0)
        min_exp = job_data.get('min_experience', 0)

        if candidate_exp < min_exp:
            recommendations.append("Evaluate ability to learn quickly and adapt")
        elif candidate_exp > min_exp * 1.5:
            recommendations.append("Discuss career growth expectations and challenge level")

        # Education-based recommendations
        if not candidate_data.get('education_level'):
            recommendations.append("Verify educational background")

        return recommendations

    def _calculate_confidence_score(self, skill_score: Dict, experience_score: Dict, 
                                  education_score: Dict) -> float:
        """Calculate overall confidence in the ranking."""
        # Base confidence on data completeness and match quality
        skill_confidence = min(1.0, skill_score['details'].get('matched_skills', 0) / 
                              max(1, skill_score['details'].get('total_required_skills', 1)))

        experience_confidence = 0.9 if experience_score['details'].get('candidate_experience', 0) > 0 else 0.5
        education_confidence = 0.8  # Default confidence for education matching

        return (skill_confidence * 0.5 + experience_confidence * 0.3 + education_confidence * 0.2)

    def _get_education_explanation(self, required_level: int, candidate_level: int) -> str:
        """Get human-readable explanation for education scoring."""
        if required_level == 0:
            return "No specific education requirement"
        elif candidate_level >= required_level:
            return "Meets or exceeds education requirements"
        elif candidate_level == required_level - 1:
            return "Close to education requirements"
        else:
            return "Below education requirements"

    def save_ranking_to_db(self, ranking_data: Dict[str, Any]) -> str:
        """Save ranking results to database."""
        ranking_id = str(uuid.uuid4())

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO rankings (
                id, job_id, candidate_id, overall_score, rank_position,
                skill_match_score, experience_score, education_score, cultural_fit_score,
                scoring_breakdown, skill_gaps, strengths, recommendations,
                confidence_score, model_version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            ranking_id,
            ranking_data['job_id'],
            ranking_data['candidate_id'],
            ranking_data['overall_score'],
            ranking_data.get('rank_position'),
            ranking_data['skill_match_score'],
            ranking_data['experience_score'],
            ranking_data['education_score'],
            ranking_data['cultural_fit_score'],
            json.dumps(ranking_data['scoring_breakdown']),
            json.dumps(ranking_data['skill_gaps']),
            json.dumps(ranking_data['strengths']),
            json.dumps(ranking_data['recommendations']),
            ranking_data['confidence_score'],
            'v1.0.0'
        ))

        conn.commit()
        conn.close()

        return ranking_id


# Test the ranking system
if __name__ == "__main__":
    print("Candidate ranking service created successfully!")
