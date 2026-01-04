"""
Audit Logger
Logs all clinical decisions for audit trail
Regulatory compliance requirement
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import uuid
import os

from src.utils.logger import setup_logger

class AuditLogger:
    """
    Audit logger for clinical decisions
    Maintains complete audit trail for regulatory compliance
    """
    
    def __init__(self, audit_log_dir: str = "logs/audit"):
        """
        Initialize audit logger
        
        Args:
            audit_log_dir: Directory for audit logs
        """
        self.logger = setup_logger("AuditLogger")
        self.audit_log_dir = audit_log_dir
        self._ensure_log_directory()
    
    def _ensure_log_directory(self):
        """Ensure audit log directory exists"""
        os.makedirs(self.audit_log_dir, exist_ok=True)
    
    def log_decision(self, decision_id: str,
                    patient_data: Dict[str, Any],
                    reasoning_result: Dict[str, Any],
                    safety_result: Optional[Dict[str, Any]] = None,
                    metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Log clinical decision for audit
        
        Args:
            decision_id: Unique decision identifier
            patient_data: Patient input data
            reasoning_result: Clinical reasoning result
            safety_result: Safety layer result (optional)
            metadata: Additional metadata (optional)
            
        Returns:
            Audit log file path
        """
        normalized_patient = self._normalize_patient_data(patient_data)

        audit_entry = {
            'decision_id': decision_id,
            'timestamp': datetime.now().isoformat(),
            'input_data': {
                'demographics': self._sanitize_patient_data(normalized_patient.get('demographics', {})),
                'symptoms': normalized_patient.get('symptoms', {}),
                'vital_signs': self._sanitize_vital_signs(normalized_patient.get('vital_signs', {})),
                'lab_results': normalized_patient.get('lab_results', {}),
                'has_imaging': bool(normalized_patient.get('imaging_data')),
                'has_lab_data': bool(normalized_patient.get('lab_data'))
            },
            'reasoning_output': {
                'diagnosis_utama': reasoning_result.get('diagnosis_utama'),
                'diagnosis_banding': reasoning_result.get('diagnosis_banding', []),
                'severity': reasoning_result.get('severity'),
                'confidence': reasoning_result.get('confidence'),
                'confidence_percent': reasoning_result.get('confidence_percent')
            },
            'safety_layer': {
                'applied': safety_result is not None,
                'overrides': safety_result.get('safety_overrides', []) if safety_result else [],
                'red_flags': safety_result.get('red_flags_detected', []) if safety_result else []
            },
            'metadata': metadata or {}
        }
        
        # Write to audit log file
        log_filename = f"audit_{decision_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        log_path = os.path.join(self.audit_log_dir, log_filename)
        
        try:
            with open(log_path, 'w', encoding='utf-8') as f:
                json.dump(audit_entry, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Audit log written: {log_path}")
            return log_path
        except Exception as e:
            self.logger.error(f"Failed to write audit log: {e}")
            return ""
    
    def _sanitize_patient_data(self, demographics: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize patient data for audit (remove PII if needed)"""
        # In production, would implement PII removal
        # For now, return as-is
        return {
            'age': demographics.get('age'),
            'gender': demographics.get('gender'),
            'blood_type': demographics.get('blood_type')
            # Exclude: patient_id, name, address, etc.
        }
    
    def _sanitize_vital_signs(self, vital_signs: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize vital signs for audit"""
        return {
            'systolic_bp': vital_signs.get('systolic_bp'),
            'diastolic_bp': vital_signs.get('diastolic_bp'),
            'temperature': vital_signs.get('temperature'),
            'heart_rate': vital_signs.get('heart_rate'),
            'spo2': vital_signs.get('spo2')
        }

    def _normalize_patient_data(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        demographics = patient_data.get('demographics')
        if not isinstance(demographics, dict):
            demographics = {
                'age': patient_data.get('age'),
                'gender': patient_data.get('gender'),
                'blood_type': patient_data.get('blood_type')
            }

        symptoms = patient_data.get('symptoms')
        if symptoms is None:
            symptoms = patient_data.get('keluhan', {})
        if symptoms is None:
            symptoms = {}

        vital_signs = patient_data.get('vital_signs')
        if not isinstance(vital_signs, dict):
            vital_signs = {
                'systolic_bp': patient_data.get('systolic_bp'),
                'diastolic_bp': patient_data.get('diastolic_bp'),
                'temperature': patient_data.get('temperature'),
                'heart_rate': patient_data.get('heart_rate'),
                'respiratory_rate': patient_data.get('respiratory_rate'),
                'spo2': patient_data.get('spo2')
            }

        lab_results = patient_data.get('lab_results')
        if not isinstance(lab_results, dict):
            lab_results = {}
            lab_keys = {
                'hemoglobin', 'hematocrit', 'leukosit', 'trombosit', 'glucose',
                'sgot', 'sgpt', 'ureum', 'kreatinin',
                'urine_color', 'urine_specific_gravity', 'urine_protein', 'urine_glucose',
                'urine_keton', 'urine_erythrocyte', 'urine_leukocyte',
                'sputum_color', 'sputum_consistency', 'afb_result'
            }
            for k in lab_keys:
                if k in patient_data:
                    lab_results[k] = patient_data.get(k)

        return {
            'demographics': demographics,
            'symptoms': symptoms,
            'vital_signs': vital_signs,
            'lab_results': lab_results,
            'lab_data': patient_data.get('lab_data'),
            'imaging_data': patient_data.get('imaging_data')
        }
    
    def query_audit_logs(self, decision_id: Optional[str] = None,
                         start_date: Optional[str] = None,
                         end_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query audit logs
        
        Args:
            decision_id: Specific decision ID (optional)
            start_date: Start date (ISO format, optional)
            end_date: End date (ISO format, optional)
            
        Returns:
            List of audit log entries
        """
        # In production, would implement proper querying
        # For now, return empty list
        return []

