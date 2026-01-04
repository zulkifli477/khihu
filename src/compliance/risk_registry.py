"""
Risk Registry
Registers and manages clinical risks for ISO 14971 compliance
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class RiskRegistry:
    """
    Risk registry for ISO 14971 compliance
    Tracks identified risks and mitigations
    """
    
    def __init__(self):
        """Initialize risk registry"""
        self.risks = {}
        self._register_standard_risks()
    
    def _register_standard_risks(self):
        """Register standard clinical risks"""
        # Risk 1: False Positive Diagnosis
        self.risks['RISK_001'] = {
            'risk_id': 'RISK_001',
            'risk_name': 'False Positive Diagnosis',
            'severity': 'HIGH',
            'probability': 'MEDIUM',
            'description': 'AI mungkin memberikan diagnosis positif yang salah',
            'mitigation': [
                'Safety layer override',
                'Confidence calibration',
                'Differential diagnosis',
                'Always require doctor confirmation'
            ],
            'detection_method': 'Clinical validation required'
        }
        
        # Risk 2: False Negative Diagnosis
        self.risks['RISK_002'] = {
            'risk_id': 'RISK_002',
            'risk_name': 'False Negative Diagnosis',
            'severity': 'CRITICAL',
            'probability': 'LOW',
            'description': 'AI mungkin melewatkan diagnosis yang sebenarnya',
            'mitigation': [
                'Comprehensive differential diagnosis',
                'Low confidence triggers additional testing',
                'Safety red flags',
                'Always require doctor confirmation'
            ],
            'detection_method': 'Clinical follow-up required'
        }
        
        # Risk 3: Over-reliance on AI
        self.risks['RISK_003'] = {
            'risk_id': 'RISK_003',
            'risk_name': 'Over-reliance on AI',
            'severity': 'HIGH',
            'probability': 'MEDIUM',
            'description': 'Pengguna mungkin terlalu mengandalkan AI tanpa validasi dokter',
            'mitigation': [
                'Clear disclaimers',
                'Always display "Clinical Decision Support Only"',
                'Require doctor confirmation',
                'Audit trail for all decisions'
            ],
            'detection_method': 'Usage monitoring'
        }
        
        # Risk 4: Data Quality Issues
        self.risks['RISK_004'] = {
            'risk_id': 'RISK_004',
            'risk_name': 'Data Quality Issues',
            'severity': 'MEDIUM',
            'probability': 'MEDIUM',
            'description': 'Data input yang tidak lengkap atau tidak akurat',
            'mitigation': [
                'Data validation',
                'Completeness checks',
                'Confidence reduction for incomplete data',
                'Missing data warnings'
            ],
            'detection_method': 'Data quality metrics'
        }
        
        # Risk 5: Out-of-domain Cases
        self.risks['RISK_005'] = {
            'risk_id': 'RISK_005',
            'risk_name': 'Out-of-domain Cases',
            'severity': 'HIGH',
            'probability': 'LOW',
            'description': 'Kasus di luar domain yang didukung AI',
            'mitigation': [
                'Domain validation',
                'Low confidence for unknown patterns',
                'Reject out-of-domain cases',
                'Clear domain limitations'
            ],
            'detection_method': 'Pattern matching validation'
        }
    
    def get_risk(self, risk_id: str) -> Optional[Dict[str, Any]]:
        """
        Get risk by ID
        
        Args:
            risk_id: Risk identifier
            
        Returns:
            Risk dictionary or None
        """
        return self.risks.get(risk_id)
    
    def assess_risk_for_decision(self, reasoning_result: Dict[str, Any],
                                 evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Assess risks for a clinical decision
        
        Args:
            reasoning_result: Reasoning result
            evidence: Aggregated evidence
            
        Returns:
            List of applicable risks
        """
        applicable_risks = []
        
        # Check for false positive risk (low confidence)
        confidence = reasoning_result.get('confidence_percent', 0)
        if confidence < 60:
            applicable_risks.append({
                'risk_id': 'RISK_001',
                'risk': self.risks['RISK_001'],
                'applicable': True,
                'reason': f'Low confidence ({confidence:.1f}%) increases false positive risk'
            })
        
        # Check for data quality risk
        completeness = evidence.get('data_completeness', 1.0)
        if completeness < 0.7:
            applicable_risks.append({
                'risk_id': 'RISK_004',
                'risk': self.risks['RISK_004'],
                'applicable': True,
                'reason': f'Low data completeness ({completeness:.1%})'
            })
        
        # Check for out-of-domain risk
        matched_patterns = reasoning_result.get('matched_patterns', [])
        if not matched_patterns or len(matched_patterns) == 0:
            applicable_risks.append({
                'risk_id': 'RISK_005',
                'risk': self.risks['RISK_005'],
                'applicable': True,
                'reason': 'No matching disease patterns found'
            })
        
        # Always include over-reliance risk
        applicable_risks.append({
            'risk_id': 'RISK_003',
            'risk': self.risks['RISK_003'],
            'applicable': True,
            'reason': 'Always applicable - requires constant mitigation'
        })
        
        return applicable_risks
    
    def get_mitigation_status(self, risk_id: str,
                             reasoning_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get mitigation status for a risk
        
        Args:
            risk_id: Risk identifier
            reasoning_result: Reasoning result
            
        Returns:
            Mitigation status dictionary
        """
        risk = self.get_risk(risk_id)
        if not risk:
            return {}
        
        mitigations = risk.get('mitigation', [])
        mitigation_status = []
        
        for mitigation in mitigations:
            # Check if mitigation is active
            status = 'ACTIVE'
            
            # Check specific mitigations
            if 'Safety layer' in mitigation:
                status = 'ACTIVE'  # Safety layer is always active
            elif 'Confidence calibration' in mitigation:
                status = 'ACTIVE'  # Confidence calibration is always active
            elif 'Differential diagnosis' in mitigation:
                differentials = reasoning_result.get('diagnosis_banding', [])
                status = 'ACTIVE' if len(differentials) > 0 else 'INACTIVE'
            elif 'doctor confirmation' in mitigation.lower():
                status = 'REQUIRED'  # Always required
        
            mitigation_status.append({
                'mitigation': mitigation,
                'status': status
            })
        
        return {
            'risk_id': risk_id,
            'risk_name': risk.get('risk_name'),
            'mitigations': mitigation_status
        }

