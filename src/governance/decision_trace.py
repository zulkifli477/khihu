"""
Decision Traceability Engine
Traces all inputs, processing steps, and outputs for complete auditability
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid

class DecisionTraceabilityEngine:
    """
    Decision traceability engine
    Tracks all inputs, processing steps, and outputs
    """
    
    def __init__(self):
        """Initialize decision traceability engine"""
        self.traces = {}
    
    def create_trace(self, patient_data: Dict[str, Any]) -> str:
        """
        Create new decision trace
        
        Args:
            patient_data: Patient input data
            
        Returns:
            Trace ID
        """
        trace_id = str(uuid.uuid4())
        
        normalized_patient = self._normalize_patient_data(patient_data)

        trace = {
            'trace_id': trace_id,
            'created_at': datetime.now().isoformat(),
            'input_data': {
                'has_demographics': bool(normalized_patient.get('demographics')),
                'has_symptoms': bool(normalized_patient.get('symptoms')),
                'has_vital_signs': bool(normalized_patient.get('vital_signs')),
                'has_lab_data': bool(normalized_patient.get('lab_data')),
                'has_imaging_data': bool(normalized_patient.get('imaging_data')),
                'data_completeness': self._calculate_input_completeness(normalized_patient)
            },
            'processing_steps': [],
            'active_rules': [],
            'safety_overrides': [],
            'output': None,
            'status': 'IN_PROGRESS'
        }
        
        self.traces[trace_id] = trace
        return trace_id
    
    def add_processing_step(self, trace_id: str, step_name: str,
                          step_data: Dict[str, Any]):
        """
        Add processing step to trace
        
        Args:
            trace_id: Trace ID
            step_name: Name of processing step
            step_data: Step data
        """
        if trace_id not in self.traces:
            return
        
        step = {
            'step': step_name,
            'timestamp': datetime.now().isoformat(),
            'data': step_data
        }
        
        self.traces[trace_id]['processing_steps'].append(step)
    
    def add_active_rule(self, trace_id: str, rule_name: str,
                       rule_type: str, rule_result: Dict[str, Any]):
        """
        Add active rule to trace
        
        Args:
            trace_id: Trace ID
            rule_name: Rule name
            rule_type: Rule type (safety, clinical, etc.)
            rule_result: Rule result
        """
        if trace_id not in self.traces:
            return
        
        rule_entry = {
            'rule_name': rule_name,
            'rule_type': rule_type,
            'timestamp': datetime.now().isoformat(),
            'result': rule_result
        }
        
        self.traces[trace_id]['active_rules'].append(rule_entry)
    
    def add_safety_override(self, trace_id: str, override_type: str,
                           override_reason: str, override_data: Dict[str, Any]):
        """
        Add safety override to trace
        
        Args:
            trace_id: Trace ID
            override_type: Type of override
            override_reason: Reason for override
            override_data: Override data
        """
        if trace_id not in self.traces:
            return
        
        override = {
            'override_type': override_type,
            'reason': override_reason,
            'timestamp': datetime.now().isoformat(),
            'data': override_data
        }
        
        self.traces[trace_id]['safety_overrides'].append(override)
    
    def finalize_trace(self, trace_id: str, final_output: Dict[str, Any]):
        """
        Finalize trace with output
        
        Args:
            trace_id: Trace ID
            final_output: Final output dictionary
        """
        if trace_id not in self.traces:
            return
        
        self.traces[trace_id]['output'] = {
            'diagnosis_utama': final_output.get('diagnosis_utama'),
            'severity': final_output.get('severity'),
            'confidence': final_output.get('confidence'),
            'has_safety_warnings': bool(final_output.get('safety_warning'))
        }
        self.traces[trace_id]['status'] = 'COMPLETED'
        self.traces[trace_id]['completed_at'] = datetime.now().isoformat()
    
    def get_trace(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """
        Get trace by ID
        
        Args:
            trace_id: Trace ID
            
        Returns:
            Trace dictionary or None
        """
        return self.traces.get(trace_id)
    
    def get_trace_summary(self, trace_id: str) -> Dict[str, Any]:
        """
        Get trace summary for output
        
        Args:
            trace_id: Trace ID
            
        Returns:
            Trace summary dictionary
        """
        trace = self.get_trace(trace_id)
        if not trace:
            return {}
        
        return {
            'trace_id': trace_id,
            'created_at': trace.get('created_at'),
            'status': trace.get('status'),
            'processing_steps_count': len(trace.get('processing_steps', [])),
            'active_rules_count': len(trace.get('active_rules', [])),
            'safety_overrides_count': len(trace.get('safety_overrides', [])),
            'data_completeness': trace.get('input_data', {}).get('data_completeness', 0)
        }
    
    def _calculate_input_completeness(self, patient_data: Dict[str, Any]) -> float:
        """Calculate input data completeness"""
        total_checks = 0
        available_checks = 0
        
        # Demographics
        total_checks += 1
        if patient_data.get('demographics'):
            available_checks += 1
        
        # Symptoms
        total_checks += 1
        if patient_data.get('symptoms'):
            available_checks += 1
        
        # Vital signs
        total_checks += 1
        if patient_data.get('vital_signs'):
            available_checks += 1
        
        # Lab data
        total_checks += 1
        if patient_data.get('lab_data'):
            available_checks += 1
        
        # Imaging data
        total_checks += 1
        if patient_data.get('imaging_data'):
            available_checks += 1
        
        return available_checks / total_checks if total_checks > 0 else 0.0

    def _normalize_patient_data(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        demographics = patient_data.get('demographics')
        if not isinstance(demographics, dict):
            demographics = {
                'age': patient_data.get('age'),
                'gender': patient_data.get('gender'),
                'blood_type': patient_data.get('blood_type')
            }
        demographics = {k: v for k, v in demographics.items() if v is not None}

        symptoms = patient_data.get('symptoms')
        if symptoms is None:
            symptoms = patient_data.get('keluhan')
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
        vital_signs = {k: v for k, v in vital_signs.items() if v is not None}

        lab_data = patient_data.get('lab_data')
        lab_results = patient_data.get('lab_results')
        if lab_data is None and isinstance(lab_results, dict) and lab_results:
            lab_data = lab_results
        if lab_data is None:
            lab_data = {
                k: patient_data.get(k)
                for k in (
                    'hemoglobin', 'hematocrit', 'leukosit', 'trombosit', 'glucose',
                    'sgot', 'sgpt', 'ureum', 'kreatinin'
                )
                if patient_data.get(k) is not None
            }

        imaging_data = patient_data.get('imaging_data')
        if imaging_data is None:
            imaging_data = patient_data.get('imaging')

        return {
            'demographics': demographics,
            'symptoms': symptoms,
            'vital_signs': vital_signs,
            'lab_data': lab_data,
            'imaging_data': imaging_data
        }

