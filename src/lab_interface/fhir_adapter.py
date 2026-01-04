"""
FHIR Adapter for Lab Device Interface
Handles FHIR R4 DiagnosticReport resources
"""
from typing import Dict, Any, List, Tuple
from datetime import datetime
import json

from src.lab_interface.base_adapter import LabDeviceAdapter

class FHIRAdapter(LabDeviceAdapter):
    """
    FHIR R4 DiagnosticReport adapter
    Parses FHIR JSON into standardized format
    """
    
    def __init__(self):
        """Initialize FHIR adapter"""
        super().__init__("FHIR")
        self.supported_formats = ["FHIR_R4"]
    
    def parse(self, raw_data: Any) -> Dict[str, Any]:
        """
        Parse FHIR DiagnosticReport
        
        Args:
            raw_data: FHIR JSON (dict or string)
            
        Returns:
            Standardized lab data dictionary
        """
        if isinstance(raw_data, str):
            fhir_data = json.loads(raw_data)
        else:
            fhir_data = raw_data
        
        # Extract metadata
        sample_id = fhir_data.get('id', f"FHIR_{datetime.now().strftime('%Y%m%d%H%M%S')}")
        device_id = None
        timestamp = datetime.now()
        
        # Extract device/performer
        if 'performer' in fhir_data and len(fhir_data['performer']) > 0:
            device_id = fhir_data['performer'][0].get('display', 'FHIR_DEVICE')
        
        # Extract timestamp
        if 'effectiveDateTime' in fhir_data:
            try:
                timestamp = datetime.fromisoformat(fhir_data['effectiveDateTime'].replace('Z', '+00:00'))
            except:
                timestamp = datetime.now()
        
        # Extract results
        results = []
        if 'result' in fhir_data:
            for observation_ref in fhir_data['result']:
                # In real implementation, would fetch Observation resource
                # For now, extract from contained resources or reference
                pass
        
        # Extract from contained resources
        if 'contained' in fhir_data:
            for resource in fhir_data['contained']:
                if resource.get('resourceType') == 'Observation':
                    obs = resource
                    analyte = None
                    value = None
                    unit = None
                    reference_range = None
                    
                    # Get analyte name
                    if 'code' in obs and 'coding' in obs['code']:
                        analyte = obs['code']['coding'][0].get('display', obs['code'].get('text', ''))
                    
                    # Get value
                    if 'valueQuantity' in obs:
                        value = obs['valueQuantity'].get('value')
                        unit = obs['valueQuantity'].get('unit')
                    elif 'valueString' in obs:
                        value = obs['valueString']
                    elif 'valueCodeableConcept' in obs:
                        value = obs['valueCodeableConcept'].get('text')
                    
                    # Get reference range
                    if 'referenceRange' in obs and len(obs['referenceRange']) > 0:
                        ref_range = obs['referenceRange'][0]
                        if 'text' in ref_range:
                            reference_range = ref_range['text']
                        elif 'low' in ref_range and 'high' in ref_range:
                            low = ref_range['low'].get('value', '')
                            high = ref_range['high'].get('value', '')
                            reference_range = f"{low}-{high}"
                    
                    if analyte and value is not None:
                        results.append({
                            'analyte': analyte,
                            'value': str(value),
                            'unit': unit,
                            'reference_range': reference_range,
                            'status': 'F',  # Default
                            'raw_value': str(value)
                        })
        
        return self._create_standard_format(
            sample_id=sample_id,
            timestamp=timestamp,
            device_id=device_id or "FHIR_DEVICE",
            results=results,
            qc_status="PASS"
        )
    
    def validate(self, parsed_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate parsed FHIR data"""
        errors = []
        
        if 'sample_metadata' not in parsed_data:
            errors.append("Missing sample_metadata")
        else:
            metadata = parsed_data['sample_metadata']
            if not metadata.get('sample_id'):
                errors.append("Missing sample_id")
            if not metadata.get('timestamp'):
                errors.append("Missing timestamp")
        
        if 'results' not in parsed_data or not parsed_data['results']:
            errors.append("Missing or empty results")
        
        return len(errors) == 0, errors
    
    def extract_sample_metadata(self, raw_data: Any) -> Dict[str, Any]:
        """Extract sample metadata from FHIR resource"""
        if isinstance(raw_data, str):
            fhir_data = json.loads(raw_data)
        else:
            fhir_data = raw_data
        
        metadata = {
            'sample_id': fhir_data.get('id'),
            'timestamp': None,
            'device_id': None,
            'protocol': 'FHIR'
        }
        
        if 'effectiveDateTime' in fhir_data:
            try:
                metadata['timestamp'] = datetime.fromisoformat(
                    fhir_data['effectiveDateTime'].replace('Z', '+00:00')
                ).isoformat()
            except:
                metadata['timestamp'] = datetime.now().isoformat()
        
        if 'performer' in fhir_data and len(fhir_data['performer']) > 0:
            metadata['device_id'] = fhir_data['performer'][0].get('display')
        
        return metadata

