"""
CSV/JSON Adapter for Lab Device Interface
Handles simple CSV and JSON formats from lab devices
"""
from typing import Dict, Any, List, Tuple
from datetime import datetime
import json
import csv
import io

from src.lab_interface.base_adapter import LabDeviceAdapter

class CSVJSONAdapter(LabDeviceAdapter):
    """
    CSV/JSON adapter for simple lab data formats
    """
    
    def __init__(self):
        """Initialize CSV/JSON adapter"""
        super().__init__("CSV_JSON")
        self.supported_formats = ["CSV", "JSON"]
    
    def parse(self, raw_data: Any) -> Dict[str, Any]:
        """
        Parse CSV or JSON data
        
        Args:
            raw_data: CSV string, JSON string, or dict
            
        Returns:
            Standardized lab data dictionary
        """
        # Try JSON first
        if isinstance(raw_data, dict):
            data = raw_data
        elif isinstance(raw_data, str):
            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                # Try CSV
                data = self._parse_csv(raw_data)
        else:
            data = {}
        
        # Extract metadata
        sample_id = data.get('sample_id') or data.get('sampleId') or f"CSVJSON_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        timestamp_str = data.get('timestamp') or data.get('timestamp_collected') or data.get('date')
        device_id = data.get('device_id') or data.get('deviceId') or "CSVJSON_DEVICE"
        
        # Parse timestamp
        timestamp = datetime.now()
        if timestamp_str:
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            except:
                try:
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                except:
                    timestamp = datetime.now()
        
        # Extract results
        results = []
        if 'results' in data:
            results_data = data['results']
        elif 'observations' in data:
            results_data = data['observations']
        elif isinstance(data, list):
            results_data = data
        else:
            # Try to extract from flat structure
            results_data = []
            for key, value in data.items():
                if key not in ['sample_id', 'sampleId', 'timestamp', 'device_id', 'deviceId', 'date']:
                    results_data.append({
                        'analyte': key,
                        'value': value
                    })
        
        for result in results_data:
            if isinstance(result, dict):
                analyte = result.get('analyte') or result.get('name') or result.get('test_name')
                value = result.get('value') or result.get('result')
                unit = result.get('unit') or result.get('units')
                reference_range = result.get('reference_range') or result.get('normal_range')
                
                if analyte and value is not None:
                    results.append({
                        'analyte': str(analyte),
                        'value': str(value),
                        'unit': str(unit) if unit else None,
                        'reference_range': str(reference_range) if reference_range else None,
                        'status': result.get('status', 'F'),
                        'raw_value': str(value)
                    })
        
        return self._create_standard_format(
            sample_id=sample_id,
            timestamp=timestamp,
            device_id=device_id,
            results=results,
            qc_status=data.get('qc_status', 'PASS')
        )
    
    def _parse_csv(self, csv_string: str) -> Dict[str, Any]:
        """Parse CSV string into dictionary"""
        reader = csv.DictReader(io.StringIO(csv_string))
        rows = list(reader)
        
        if not rows:
            return {}
        
        # If single row, return as dict
        if len(rows) == 1:
            return rows[0]
        
        # Multiple rows - treat as results
        return {
            'results': rows
        }
    
    def validate(self, parsed_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate parsed CSV/JSON data"""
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
        """Extract sample metadata from CSV/JSON"""
        if isinstance(raw_data, dict):
            data = raw_data
        elif isinstance(raw_data, str):
            try:
                data = json.loads(raw_data)
            except:
                data = {}
        else:
            data = {}
        
        metadata = {
            'sample_id': data.get('sample_id') or data.get('sampleId'),
            'timestamp': data.get('timestamp') or data.get('timestamp_collected'),
            'device_id': data.get('device_id') or data.get('deviceId'),
            'protocol': 'CSV_JSON'
        }
        
        return metadata

