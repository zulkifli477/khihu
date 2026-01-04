"""
ASTM Adapter for Lab Device Interface
Handles ASTM E1394 messages from lab devices
"""
from typing import Dict, Any, List, Tuple
from datetime import datetime

from src.lab_interface.base_adapter import LabDeviceAdapter

class ASTMAdapter(LabDeviceAdapter):
    """
    ASTM E1394 message adapter
    Parses ASTM messages into standardized format
    """
    
    def __init__(self):
        """Initialize ASTM adapter"""
        super().__init__("ASTM")
        self.supported_formats = ["ASTM_E1394"]
    
    def parse(self, raw_data: str) -> Dict[str, Any]:
        """
        Parse ASTM message
        
        Args:
            raw_data: ASTM message string
            
        Returns:
            Standardized lab data dictionary
        """
        records = raw_data.split('\r')
        
        sample_id = None
        timestamp = None
        device_id = None
        results = []
        
        for record in records:
            if not record or len(record) < 2:
                continue
            
            record_type = record[0:1]
            
            # H - Header Record
            if record_type == 'H':
                device_id = record[1:14].strip() if len(record) > 14 else 'UNKNOWN'
            
            # P - Patient Record
            elif record_type == 'P':
                sample_id = record[1:16].strip() if len(record) > 16 else None
            
            # O - Order Record
            elif record_type == 'O':
                if not sample_id and len(record) > 2:
                    sample_id = record[2:18].strip()
                if len(record) > 30:
                    timestamp_str = record[30:44]
                    try:
                        timestamp = datetime.strptime(timestamp_str, '%Y%m%d%H%M%S')
                    except:
                        timestamp = datetime.now()
            
            # R - Result Record
            elif record_type == 'R':
                if len(record) > 2:
                    sequence = record[2:5].strip()
                    analyte = record[5:20].strip() if len(record) > 20 else None
                    value = record[20:40].strip() if len(record) > 40 else None
                    unit = record[40:50].strip() if len(record) > 50 else None
                    reference_range = record[50:70].strip() if len(record) > 70 else None
                    status = record[70:71] if len(record) > 71 else 'F'
                    
                    if analyte and value:
                        results.append({
                            'analyte': analyte,
                            'value': value,
                            'unit': unit,
                            'reference_range': reference_range,
                            'status': status,
                            'raw_value': value,
                            'sequence': sequence
                        })
            
            # L - Terminator Record
            elif record_type == 'L':
                break
        
        # Default values
        if not sample_id:
            sample_id = f"ASTM_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        if not timestamp:
            timestamp = datetime.now()
        if not device_id:
            device_id = "ASTM_DEVICE"
        
        return self._create_standard_format(
            sample_id=sample_id,
            timestamp=timestamp,
            device_id=device_id,
            results=results,
            qc_status="PASS"
        )
    
    def validate(self, parsed_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate parsed ASTM data"""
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
    
    def extract_sample_metadata(self, raw_data: str) -> Dict[str, Any]:
        """Extract sample metadata from ASTM message"""
        records = raw_data.split('\r')
        
        metadata = {
            'sample_id': None,
            'timestamp': None,
            'device_id': None,
            'protocol': 'ASTM'
        }
        
        for record in records:
            if not record or len(record) < 2:
                continue
            
            record_type = record[0:1]
            
            if record_type == 'H':
                metadata['device_id'] = record[1:14].strip() if len(record) > 14 else None
            
            elif record_type == 'P':
                metadata['sample_id'] = record[1:16].strip() if len(record) > 16 else None
            
            elif record_type == 'O':
                if not metadata['sample_id'] and len(record) > 2:
                    metadata['sample_id'] = record[2:18].strip()
                if len(record) > 30:
                    timestamp_str = record[30:44]
                    try:
                        metadata['timestamp'] = datetime.strptime(timestamp_str, '%Y%m%d%H%M%S').isoformat()
                    except:
                        metadata['timestamp'] = datetime.now().isoformat()
        
        return metadata

