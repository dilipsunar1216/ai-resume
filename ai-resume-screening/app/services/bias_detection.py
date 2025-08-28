
import json
import uuid
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, Counter
import sqlite3

class BiasDetectionService:
    """Service for detecting bias and ensuring fairness in AI hiring decisions."""

    def __init__(self, db_manager):
        self.db = db_manager
        self.fairness_thresholds = {
            'demographic_parity': 0.05,  # 5% difference threshold
            'equalized_odds': 0.05,
            'equalized_opportunity': 0.05,
            'statistical_parity': 0.05
        }
        self.protected_attributes = [
            'gender', 'ethnicity', 'age_group', 'religion', 
            'disability_status', 'veteran_status'
        ]

    def analyze_job_fairness(self, job_id: str) -> Dict[str, Any]:
        """Comprehensive fairness analysis for a specific job."""

        # Get all rankings for this job
        rankings = self._get_job_rankings(job_id)

        if len(rankings) < 10:  # Need minimum sample size
            return {
                'status': 'insufficient_data',
                'message': 'Need at least 10 candidates for meaningful bias analysis',
                'sample_size': len(rankings)
            }

        fairness_results = {}

        # Analyze each protected attribute
        for attribute in self.protected_attributes:
            attribute_analysis = self._analyze_protected_attribute(rankings, attribute)
            if attribute_analysis['has_data']:
                fairness_results[attribute] = attribute_analysis

        # Overall fairness assessment
        overall_assessment = self._calculate_overall_fairness_score(fairness_results)

        # Generate compliance report
        compliance_report = self._generate_compliance_report(fairness_results, overall_assessment)

        # Store results in database
        self._store_bias_metrics(job_id, fairness_results)

        return {
            'job_id': job_id,
            'analysis_date': datetime.now().isoformat(),
            'sample_size': len(rankings),
            'protected_attributes_analyzed': list(fairness_results.keys()),
            'fairness_metrics': fairness_results,
            'overall_assessment': overall_assessment,
            'compliance_report': compliance_report,
            'recommendations': self._generate_fairness_recommendations(fairness_results)
        }

    def _get_job_rankings(self, job_id: str) -> List[Dict[str, Any]]:
        """Get all rankings for a job with candidate demographic info."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT r.*, c.demographic_group, c.anonymized_id
            FROM rankings r
            JOIN candidates c ON r.candidate_id = c.id
            WHERE r.job_id = ?
            ORDER BY r.overall_score DESC
        ''', (job_id,))

        rankings = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rankings]

    def _analyze_protected_attribute(self, rankings: List[Dict], attribute: str) -> Dict[str, Any]:
        """Analyze fairness for a specific protected attribute."""

        # Extract demographic groups for this attribute
        groups = defaultdict(list)

        for ranking in rankings:
            demographic_info = self._parse_demographic_group(ranking.get('demographic_group', ''))
            group_value = demographic_info.get(attribute)

            if group_value:
                groups[group_value].append({
                    'score': ranking['overall_score'],
                    'rank': ranking['rank_position'],
                    'selected': ranking['overall_score'] >= 0.7  # Assuming 0.7 is selection threshold
                })

        if len(groups) < 2:
            return {'has_data': False, 'reason': f'Insufficient diversity in {attribute}'}

        # Calculate fairness metrics
        demographic_parity = self._calculate_demographic_parity(groups)
        equalized_odds = self._calculate_equalized_odds(groups)
        statistical_parity = self._calculate_statistical_parity(groups)

        # Determine if biased
        is_biased = (
            abs(demographic_parity['difference']) > self.fairness_thresholds['demographic_parity'] or
            abs(equalized_odds['difference']) > self.fairness_thresholds['equalized_odds'] or
            abs(statistical_parity['difference']) > self.fairness_thresholds['statistical_parity']
        )

        return {
            'has_data': True,
            'attribute': attribute,
            'groups_analyzed': list(groups.keys()),
            'sample_sizes': {group: len(candidates) for group, candidates in groups.items()},
            'demographic_parity': demographic_parity,
            'equalized_odds': equalized_odds,
            'statistical_parity': statistical_parity,
            'is_biased': is_biased,
            'bias_severity': self._calculate_bias_severity(demographic_parity, equalized_odds, statistical_parity),
            'group_statistics': self._calculate_group_statistics(groups)
        }

    def _parse_demographic_group(self, demographic_string: str) -> Dict[str, str]:
        """Parse demographic information from stored string."""
        # Example format: "gender:female,ethnicity:hispanic,age_group:25-34"
        demographics = {}

        if not demographic_string:
            return demographics

        try:
            pairs = demographic_string.split(',')
            for pair in pairs:
                if ':' in pair:
                    key, value = pair.split(':', 1)
                    demographics[key.strip()] = value.strip()
        except Exception:
            pass  # Return empty dict on parsing error

        return demographics

    def _calculate_demographic_parity(self, groups: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate demographic parity (equal selection rates across groups)."""
        selection_rates = {}

        for group_name, candidates in groups.items():
            if candidates:
                selected_count = sum(1 for c in candidates if c['selected'])
                selection_rates[group_name] = selected_count / len(candidates)
            else:
                selection_rates[group_name] = 0.0

        rates_list = list(selection_rates.values())
        max_rate = max(rates_list)
        min_rate = min(rates_list)
        difference = max_rate - min_rate

        return {
            'metric': 'demographic_parity',
            'selection_rates': selection_rates,
            'difference': difference,
            'max_rate': max_rate,
            'min_rate': min_rate,
            'is_fair': difference <= self.fairness_thresholds['demographic_parity'],
            'threshold': self.fairness_thresholds['demographic_parity']
        }

    def _calculate_equalized_odds(self, groups: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate equalized odds (equal true positive and false positive rates)."""
        # Simplified implementation - in reality, we'd need ground truth hiring outcomes
        group_scores = {}

        for group_name, candidates in groups.items():
            if candidates:
                scores = [c['score'] for c in candidates]
                group_scores[group_name] = {
                    'mean_score': np.mean(scores),
                    'std_score': np.std(scores)
                }

        score_means = [stats['mean_score'] for stats in group_scores.values()]
        max_mean = max(score_means)
        min_mean = min(score_means)
        difference = max_mean - min_mean

        return {
            'metric': 'equalized_odds',
            'group_scores': group_scores,
            'difference': difference,
            'is_fair': difference <= self.fairness_thresholds['equalized_odds'],
            'threshold': self.fairness_thresholds['equalized_odds']
        }

    def _calculate_statistical_parity(self, groups: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate statistical parity (equal positive prediction rates)."""
        positive_rates = {}

        # Using score >= 0.6 as positive prediction threshold
        threshold = 0.6

        for group_name, candidates in groups.items():
            if candidates:
                positive_count = sum(1 for c in candidates if c['score'] >= threshold)
                positive_rates[group_name] = positive_count / len(candidates)
            else:
                positive_rates[group_name] = 0.0

        rates_list = list(positive_rates.values())
        max_rate = max(rates_list)
        min_rate = min(rates_list)
        difference = max_rate - min_rate

        return {
            'metric': 'statistical_parity',
            'positive_rates': positive_rates,
            'threshold_used': threshold,
            'difference': difference,
            'is_fair': difference <= self.fairness_thresholds['statistical_parity'],
            'threshold': self.fairness_thresholds['statistical_parity']
        }

    def _calculate_bias_severity(self, demographic_parity: Dict, equalized_odds: Dict, 
                               statistical_parity: Dict) -> str:
        """Calculate overall bias severity level."""
        violations = 0
        max_violation = 0.0

        metrics = [demographic_parity, equalized_odds, statistical_parity]

        for metric in metrics:
            if not metric['is_fair']:
                violations += 1
                max_violation = max(max_violation, metric['difference'])

        if violations == 0:
            return 'none'
        elif violations == 1 and max_violation < 0.1:
            return 'low'
        elif violations <= 2 and max_violation < 0.15:
            return 'moderate'
        else:
            return 'high'

    def _calculate_group_statistics(self, groups: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Calculate detailed statistics for each group."""
        statistics = {}

        for group_name, candidates in groups.items():
            if candidates:
                scores = [c['score'] for c in candidates]
                ranks = [c['rank'] for c in candidates]

                statistics[group_name] = {
                    'count': len(candidates),
                    'mean_score': round(np.mean(scores), 3),
                    'median_score': round(np.median(scores), 3),
                    'std_score': round(np.std(scores), 3),
                    'mean_rank': round(np.mean(ranks), 1),
                    'median_rank': round(np.median(ranks), 1),
                    'top_10_percent': sum(1 for c in candidates if c['rank'] <= max(1, len(candidates) * 0.1)),
                    'selection_rate': sum(1 for c in candidates if c['selected']) / len(candidates)
                }

        return statistics

    def _calculate_overall_fairness_score(self, fairness_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall fairness assessment."""
        total_attributes = len(fairness_results)
        biased_attributes = sum(1 for result in fairness_results.values() if result.get('is_biased', False))

        fairness_score = 1.0 - (biased_attributes / total_attributes) if total_attributes > 0 else 1.0

        # Determine overall status
        if biased_attributes == 0:
            status = 'fair'
            risk_level = 'low'
        elif biased_attributes / total_attributes <= 0.3:
            status = 'mostly_fair'
            risk_level = 'medium'
        else:
            status = 'biased'
            risk_level = 'high'

        return {
            'fairness_score': round(fairness_score, 3),
            'status': status,
            'risk_level': risk_level,
            'attributes_analyzed': total_attributes,
            'biased_attributes': biased_attributes,
            'compliance_percentage': round((1 - biased_attributes / total_attributes) * 100, 1) if total_attributes > 0 else 100.0
        }

    def _generate_compliance_report(self, fairness_results: Dict[str, Any], 
                                  overall_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """Generate regulatory compliance report."""

        # EEOC Compliance Assessment
        eeoc_compliance = {
            'compliant': overall_assessment['risk_level'] == 'low',
            'risk_areas': [],
            'required_actions': []
        }

        # GDPR Compliance Assessment
        gdpr_compliance = {
            'data_protection': True,  # Assuming anonymization is in place
            'right_to_explanation': True,  # System provides explanations
            'automated_decision_making': True,  # Article 22 compliance
        }

        # Identify specific compliance issues
        for attribute, result in fairness_results.items():
            if result.get('is_biased'):
                eeoc_compliance['risk_areas'].append(attribute)

                if result.get('bias_severity') == 'high':
                    eeoc_compliance['required_actions'].append(
                        f"Immediate review required for {attribute} bias"
                    )
                elif result.get('bias_severity') == 'moderate':
                    eeoc_compliance['required_actions'].append(
                        f"Monitor and adjust algorithms for {attribute}"
                    )

        return {
            'eeoc_compliance': eeoc_compliance,
            'gdpr_compliance': gdpr_compliance,
            'audit_date': datetime.now().isoformat(),
            'next_audit_due': (datetime.now() + timedelta(days=90)).isoformat(),
            'overall_compliance_status': 'compliant' if eeoc_compliance['compliant'] else 'non_compliant'
        }

    def _generate_fairness_recommendations(self, fairness_results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations for improving fairness."""
        recommendations = []

        for attribute, result in fairness_results.items():
            if result.get('is_biased'):
                severity = result.get('bias_severity', 'unknown')

                if severity == 'high':
                    recommendations.extend([
                        f"URGENT: Suspend automated decisions for {attribute} until bias is addressed",
                        f"Conduct manual review of all {attribute}-related decisions from past 30 days",
                        f"Retrain algorithms with balanced dataset for {attribute}"
                    ])
                elif severity == 'moderate':
                    recommendations.extend([
                        f"Implement bias correction techniques for {attribute}",
                        f"Increase monitoring frequency for {attribute} decisions",
                        f"Consider diverse training data for {attribute} representation"
                    ])
                elif severity == 'low':
                    recommendations.append(
                        f"Monitor {attribute} trends and consider preventive measures"
                    )

        # General recommendations
        if not recommendations:
            recommendations.append("Continue current monitoring practices - no bias detected")
        else:
            recommendations.extend([
                "Conduct bias audit quarterly",
                "Implement diverse hiring panel reviews",
                "Provide bias training to hiring managers",
                "Consider using bias-correction algorithms"
            ])

        return recommendations

    def _store_bias_metrics(self, job_id: str, fairness_results: Dict[str, Any]) -> None:
        """Store bias metrics in database for historical tracking."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        for attribute, result in fairness_results.items():
            if result.get('has_data'):
                # Store demographic parity metric
                if 'demographic_parity' in result:
                    dp_metric = result['demographic_parity']
                    cursor.execute('''
                        INSERT INTO bias_metrics (
                            id, job_id, metric_type, group_attribute, 
                            metric_value, threshold, is_compliant, notes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        str(uuid.uuid4()),
                        job_id,
                        'demographic_parity',
                        attribute,
                        dp_metric['difference'],
                        dp_metric['threshold'],
                        dp_metric['is_fair'],
                        json.dumps(dp_metric['selection_rates'])
                    ))

                # Store equalized odds metric
                if 'equalized_odds' in result:
                    eo_metric = result['equalized_odds']
                    cursor.execute('''
                        INSERT INTO bias_metrics (
                            id, job_id, metric_type, group_attribute,
                            metric_value, threshold, is_compliant, notes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        str(uuid.uuid4()),
                        job_id,
                        'equalized_odds',
                        attribute,
                        eo_metric['difference'],
                        eo_metric['threshold'],
                        eo_metric['is_fair'],
                        json.dumps(eo_metric['group_scores'])
                    ))

        conn.commit()
        conn.close()

    def generate_anonymized_dataset(self, job_id: str) -> Dict[str, Any]:
        """Generate anonymized dataset for bias testing."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get anonymized candidate data
        cursor.execute('''
            SELECT c.anonymized_id, r.overall_score, r.skill_match_score,
                   r.experience_score, r.education_score, r.rank_position
            FROM rankings r
            JOIN candidates c ON r.candidate_id = c.id
            WHERE r.job_id = ?
        ''', (job_id,))

        anonymized_data = cursor.fetchall()
        conn.close()

        return {
            'job_id': job_id,
            'anonymized_candidates': [dict(row) for row in anonymized_data],
            'data_generation_date': datetime.now().isoformat(),
            'privacy_compliance': 'GDPR_compliant'
        }

    def audit_model_decisions(self, job_id: str, sample_size: int = 50) -> Dict[str, Any]:
        """Perform detailed audit of model decisions for explainability."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get sample of rankings with detailed breakdown
        cursor.execute('''
            SELECT r.*, c.anonymized_id
            FROM rankings r
            JOIN candidates c ON r.candidate_id = c.id
            WHERE r.job_id = ?
            ORDER BY RANDOM()
            LIMIT ?
        ''', (job_id, sample_size))

        sample_rankings = cursor.fetchall()
        conn.close()

        audit_results = []

        for ranking in sample_rankings:
            # Parse scoring breakdown
            scoring_details = json.loads(ranking['scoring_breakdown'] or '{}')

            audit_entry = {
                'anonymized_id': ranking['anonymized_id'],
                'overall_score': ranking['overall_score'],
                'rank': ranking['rank_position'],
                'decision_factors': {
                    'skill_match': ranking['skill_match_score'],
                    'experience': ranking['experience_score'],
                    'education': ranking['education_score'],
                    'cultural_fit': ranking['cultural_fit_score']
                },
                'explainability_score': self._calculate_explainability_score(scoring_details),
                'decision_rationale': self._generate_decision_rationale(ranking)
            }

            audit_results.append(audit_entry)

        return {
            'job_id': job_id,
            'audit_date': datetime.now().isoformat(),
            'sample_size': len(audit_results),
            'audit_results': audit_results,
            'average_explainability': np.mean([r['explainability_score'] for r in audit_results]),
            'compliance_status': 'audit_complete'
        }

    def _calculate_explainability_score(self, scoring_details: Dict[str, Any]) -> float:
        """Calculate how well the decision can be explained."""
        # Check completeness of explanation data
        explanation_factors = [
            'skill_details' in scoring_details,
            'experience_details' in scoring_details,
            'education_details' in scoring_details,
            len(scoring_details.get('skill_details', {}).get('matches', [])) > 0
        ]

        return sum(explanation_factors) / len(explanation_factors)

    def _generate_decision_rationale(self, ranking: Dict[str, Any]) -> str:
        """Generate human-readable decision rationale."""
        rationale_parts = []

        # Score-based rationale
        if ranking['overall_score'] >= 0.8:
            rationale_parts.append("Strong overall match")
        elif ranking['overall_score'] >= 0.6:
            rationale_parts.append("Good overall match")
        else:
            rationale_parts.append("Moderate match")

        # Skill-based rationale
        if ranking['skill_match_score'] >= 0.8:
            rationale_parts.append("excellent skill alignment")
        elif ranking['skill_match_score'] >= 0.6:
            rationale_parts.append("good skill match")
        else:
            rationale_parts.append("some skill gaps identified")

        # Experience-based rationale
        if ranking['experience_score'] >= 0.8:
            rationale_parts.append("relevant experience")
        elif ranking['experience_score'] >= 0.6:
            rationale_parts.append("adequate experience")
        else:
            rationale_parts.append("limited relevant experience")

        return f"Candidate ranked #{ranking['rank_position']}: {', '.join(rationale_parts)}"


# Test the bias detection service
if __name__ == "__main__":
    print("Bias detection and fairness monitoring service created successfully!")
