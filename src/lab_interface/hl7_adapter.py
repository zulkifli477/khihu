"""
HL7 Adapter for Lab Device Interface
Handles HL7 v2.x messages from lab devices
"""
import re
from typing import Dict, Any, List, Tuple
from datetime import datetime

from src.lab_interface.base_adapter import LabDeviceAdapter

class HL7Adapter(LabDeviceAdapter):
    """
    HL7 v2.x message adapter
    Parses HL7 messages into standardized format
    """
    
    def __init__(self):
        """Initialize HL7 adapter"""
        super().__init__("HL7")
        self.supported_formats = ["HL7v2.1", "HL7v2.2", "HL7v2.3", "HL7v2.4", "HL7v2.5"]
    
    def parse(self, raw_data: str) -> Dict[str, Any]:
        """
        Parse HL7 message
        
        Args:
            raw_data: HL7 message string
            
        Returns:
            Standardized lab data dictionary
        """
        # Simple HL7 parser (can be extended with hl7 library)
        segments = raw_data.split('\r')
        
        sample_id = None
        timestamp = None
        device_id = None
        results = []
        
        for segment in segments:
            if not segment:
                continue
            
            fields = segment.split('|')
            segment_type = fields[0] if fields else ''
            
            # MSH - Message Header
            if segment_type == 'MSH':
                device_id = fields[3] if len(fields) > 3 else 'UNKNOWN'
            
            # PID - Patient Identification
            elif segment_type == 'PID':
                # Extract patient ID if needed
                pass
            
            # OBR - Observation Request
            elif segment_type == 'OBR':
                sample_id = fields[2] if len(fields) > 2 else None
                if len(fields) > 7:
                    timestamp_str = fields[7]
                    try:
                        timestamp = datetime.strptime(timestamp_str, '%Y%m%d%H%M%S')
                    except:
                        timestamp = datetime.now()
            
            # OBX - Observation Result
            elif segment_type == 'OBX':
                if len(fields) >= 6:
                    analyte = fields[3].split('^')[0] if '^' in fields[3] else fields[3]
                    value = fields[5] if len(fields) > 5 else None
                    unit = fields[6] if len(fields) > 6 else None
                    reference_range = fields[7] if len(fields) > 7 else None
                    status = fields[11] if len(fields) > 11 else 'F'
                    
                    results.append({
                        'analyte': analyte.strip(),
                        'value': value.strip() if value else None,
                        'unit': unit.strip() if unit else None,
                        'reference_range': reference_range.strip() if reference_range else None,
                        'status': status.strip(),
                        'raw_value': value
                    })
        
        # Default values if not found
        if not sample_id:
            sample_id = f"HL7_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        if not timestamp:
            timestamp = datetime.now()
        if not device_id:
            device_id = "HL7_DEVICE"
        
        return self._create_standard_format(
            sample_id=sample_id,
            timestamp=timestamp,
            device_id=device_id,
            results=results,
            qc_status="PASS"  # Default, should be extracted from HL7
        )
    
    def validate(self, parsed_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate parsed HL7 data
        
        Args:
            parsed_data: Parsed lab data
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check required fields
        if 'sample_metadata' not in parsed_data:
            errors.append("Missing sample_metadata")
        else:
            metadata = parsed_data['sample_metadata']
            if not metadata.get('sample_id'):
                errors.append("Missing sample_id")
            if not metadata.get('timestamp'):
                errors.append("Missing timestamp")
            if not metadata.get('device_id'):
                errors.append("Missing device_id")
        
        # Check results
        if 'results' not in parsed_data:
            errors.append("Missing results")
        elif not parsed_data['results']:
            errors.append("Empty results")
        else:
            for i, result in enumerate(parsed_data['results']):
                if not result.get('analyte'):
                    errors.append(f"Result {i}: Missing analyte")
                if result.get('value') is None:
                    errors.append(f"Result {i}: Missing value")
        
        return len(errors) == 0, errors
    
    def extract_sample_metadata(self, raw_data: str) -> Dict[str, Any]:
        """
        Extract sample metadata from HL7 message
        
        Args:
            raw_data: HL7 message string
            
        Returns:
            Sample metadata dictionary
        """
        segments = raw_data.split('\r')
        
        metadata = {
            'sample_id': None,
            'timestamp': None,
            'device_id': None,
            'patient_id': None,
            'protocol': 'HL7'
        }
        
        for segment in segments:
            if not segment:
                continue
            
            fields = segment.split('|')
            segment_type = fields[0] if fields else ''
            
            if segment_type == 'MSH':
                metadata['device_id'] = fields[3] if len(fields) > 3 else None
            
            elif segment_type == 'OBR':
                metadata['sample_id'] = fields[2] if len(fields) > 2 else None
                if len(fields) > 7:
                    timestamp_str = fields[7]
                    try:
                        metadata['timestamp'] = datetime.strptime(timestamp_str, '%Y%m%d%H%M%S').isoformat()
                    except:
                        metadata['timestamp'] = datetime.now().isoformat()
            
            elif segment_type == 'PID':
                metadata['patient_id'] = fields[3] if len(fields) > 3 else None
        
        return metadata

