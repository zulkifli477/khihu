"""
Governed Predictor
Extends MedicalPredictor with Level 5 Clinical Governance
Regulatory-ready clinical decision support system
"""
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.inference.predictor import MedicalPredictor
from src.governance.audit_logger import AuditLogger
from src.governance.decision_trace import DecisionTraceabilityEngine
from src.governance.explainability import ExplainabilityLayer
from src.governance.confidence_calibrator import ConfidenceCalibrationEngine
from src.compliance.risk_registry import RiskRegistry
from src.compliance.usage_constraints import UsageConstraints
from src.utils.logger import setup_logger

class GovernedPredictor(MedicalPredictor):
    """
    Governed predictor with Level 5 Clinical Governance
    Extends MedicalPredictor without modifying it
    """
    
    def __init__(self, model_path: Optional[str] = None,
                 config_path: str = "config/model_config.yaml",
                 enable_governance: bool = True):
        """
        Initialize governed predictor
        
        Args:
            model_path: Path to trained model
            config_path: Path to model configuration
            enable_governance: Whether to enable governance layer
        """
        # Initialize base predictor
        super().__init__(model_path, config_path)
        
        self.enable_governance = enable_governance
        self.logger = setup_logger("GovernedPredictor")
        
        if enable_governance:
            # Initialize governance components
            self.audit_logger = AuditLogger()
            self.trace_engine = DecisionTraceabilityEngine()
            self.explainability = ExplainabilityLayer()
            self.confidence_calibrator = ConfidenceCalibrationEngine()
            self.risk_registry = RiskRegistry()
            self.usage_constraints = UsageConstraints()
    
    def predict(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict with governance layer
        
        Args:
            patient_data: Patient data dictionary
            
        Returns:
            Complete prediction result with governance metadata
        """
        # Create decision trace
        trace_id = self.trace_engine.create_trace(patient_data)
        
        # Get base prediction
        base_result = super().predict(patient_data)

        if isinstance(base_result, dict) and 'confidence_percent' not in base_result:
            try:
                base_result['confidence_percent'] = float(base_result.get('confidence', 0.0)) * 100
            except Exception:
                base_result['confidence_percent'] = 0
        
        if not self.enable_governance:
            return base_result
        
        # Add trace step: Base prediction
        self.trace_engine.add_processing_step(
            trace_id,
            'base_prediction',
            {
                'diagnosis_utama': base_result.get('diagnosis_utama'),
                'confidence': base_result.get('confidence', base_result.get('confidence_score', 0))
            }
        )
        
        # Extract evidence for governance
        evidence = self._extract_evidence_from_result(base_result, patient_data)
        
        # Domain validation
        domain_validation = self.usage_constraints.validate_domain(
            patient_data,
            base_result
        )
        
        if not domain_validation.get('within_domain', True):
            # Out of domain - reject or reduce confidence
            base_result['confidence'] = max(0.0, base_result.get('confidence', 0) - 0.3)
            base_result['confidence_percent'] = base_result['confidence'] * 100
            base_result['domain_warning'] = domain_validation.get('reject_reason')
        
        # Confidence calibration
        calibrated_confidence = self.confidence_calibrator.calibrate_confidence(
            base_result.get('confidence', 0),
            evidence,
            base_result,
            base_result.get('safety_result')
        )
        
        # Update confidence with calibrated value
        base_result['confidence'] = calibrated_confidence['calibrated_confidence']
        base_result['confidence_percent'] = calibrated_confidence['calibrated_percent']
        base_result['confidence_label'] = calibrated_confidence['confidence_label']
        base_result['confidence_basis'] = calibrated_confidence.get('adjustments', [])
        
        # Add trace step: Confidence calibration
        self.trace_engine.add_processing_step(
            trace_id,
            'confidence_calibration',
            calibrated_confidence
        )
        
        # Explainability
        # Extract matched patterns from reasoning metadata if available
        reasoning_metadata = base_result.get('reasoning_metadata', {})
        pattern_matching = reasoning_metadata.get('pattern_matching', {})
        # For explainability, we'll use simplified pattern matching
        matched_patterns = []  # Will be populated from reasoning if available
        
        explanation = self.explainability.explain_diagnosis(
            base_result,
            evidence,
            matched_patterns
        )
        
        explainability_summary = self.explainability.generate_explainability_summary(explanation)
        base_result['explainability'] = explanation
        base_result['explainability_summary'] = explainability_summary
        
        # Add trace step: Explainability
        self.trace_engine.add_processing_step(
            trace_id,
            'explainability',
            {'summary': explainability_summary}
        )
        
        # Risk assessment
        risks = self.risk_registry.assess_risk_for_decision(
            base_result,
            evidence
        )
        base_result['risk_assessment'] = risks
        
        # Clinical control enforcement
        control = self.usage_constraints.enforce_clinical_control(
            base_result,
            base_result.get('safety_result')
        )
        
        # Add regulatory notice
        base_result['regulatory_notice'] = self.usage_constraints.generate_regulatory_notice()
        base_result['clinical_control'] = control
        
        # Add trace step: Governance
        self.trace_engine.add_processing_step(
            trace_id,
            'governance',
            {
                'risk_assessment': len(risks),
                'clinical_control': control
            }
        )
        
        # Add active rules to trace
        if base_result.get('safety_warning'):
            for warning in base_result['safety_warning']:
                self.trace_engine.add_active_rule(
                    trace_id,
                    warning.get('type', 'UNKNOWN'),
                    'safety',
                    warning
                )
        
        # Finalize trace
        self.trace_engine.finalize_trace(trace_id, base_result)
        
        # Get trace summary
        trace_summary = self.trace_engine.get_trace_summary(trace_id)
        base_result['decision_trace_id'] = trace_id
        base_result['decision_trace'] = trace_summary
        
        # Audit logging
        self.audit_logger.log_decision(
            trace_id,
            patient_data,
            base_result,
            base_result.get('safety_result'),
            {
                'governance_enabled': True,
                'explainability_summary': explainability_summary,
                'risk_count': len(risks)
            }
        )
        
        return base_result
    
    def _extract_evidence_from_result(self, result: Dict[str, Any],
                                     patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract evidence from result for governance"""
        reasoning_metadata = result.get('reasoning_metadata', {})
        evidence_summary = reasoning_metadata.get('evidence_summary', {})
        
        return {
            'data_completeness': evidence_summary.get('data_completeness', 0),
            'abnormal_values_count': evidence_summary.get('abnormal_values_count', 0),
            'red_flags_count': evidence_summary.get('red_flags_count', 0),
            'imaging_findings': result.get('imaging_support', {}).get('available', False) if result.get('imaging_support') else False,
            'imaging_support': result.get('imaging_support', {}),
            'symptoms': patient_data.get('symptoms', {}),
            'lab_results': patient_data.get('lab_results', {}),
            'vital_signs': patient_data.get('vital_signs', {})
        }

