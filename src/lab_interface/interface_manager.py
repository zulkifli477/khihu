"""
Lab Interface Manager
Manages multiple lab device adapters and routes data appropriately
"""
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.lab_interface.base_adapter import LabDeviceAdapter
from src.lab_interface.hl7_adapter import HL7Adapter
from src.lab_interface.astm_adapter import ASTMAdapter
from src.lab_interface.fhir_adapter import FHIRAdapter
from src.lab_interface.csv_json_adapter import CSVJSONAdapter

class LabInterfaceManager:
    """
    Manages lab device interfaces and routes data to appropriate adapter
    """
    
    def __init__(self):
        """Initialize interface manager"""
        self.adapters: Dict[str, LabDeviceAdapter] = {}
        self._register_default_adapters()
    
    def _register_default_adapters(self):
        """Register default adapters"""
        self.register_adapter(HL7Adapter())
        self.register_adapter(ASTMAdapter())
        self.register_adapter(FHIRAdapter())
        self.register_adapter(CSVJSONAdapter())
    
    def register_adapter(self, adapter: LabDeviceAdapter):
        """
        Register a lab device adapter
        
        Args:
            adapter: LabDeviceAdapter instance
        """
        self.adapters[adapter.get_protocol_name()] = adapter
    
    def detect_protocol(self, raw_data: Any) -> Optional[str]:
        """
        Auto-detect protocol from raw data
        
        Args:
            raw_data: Raw data from lab device
            
        Returns:
            Protocol name or None if cannot detect
        """
        if isinstance(raw_data, str):
            # Check for HL7
            if raw_data.startswith('MSH|'):
                return 'HL7'
            
            # Check for ASTM
            if raw_data.startswith('H|') or raw_data.startswith('H\\'):
                return 'ASTM'
            
            # Check for JSON/FHIR
            try:
                import json
                data = json.loads(raw_data)
                if isinstance(data, dict) and 'resourceType' in data:
                    if data['resourceType'] == 'DiagnosticReport':
                        return 'FHIR'
                return 'CSV_JSON'
            except:
                # Check for CSV
                if ',' in raw_data or '\t' in raw_data:
                    return 'CSV_JSON'
        
        elif isinstance(raw_data, dict):
            # Check for FHIR
            if 'resourceType' in raw_data and raw_data['resourceType'] == 'DiagnosticReport':
                return 'FHIR'
            return 'CSV_JSON'
        
        return None
    
    def parse(self, raw_data: Any, protocol: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse raw lab data using appropriate adapter
        
        Args:
            raw_data: Raw data from lab device
            protocol: Protocol name (optional, will auto-detect if not provided)
            
        Returns:
            Standardized lab data dictionary
            
        Raises:
            ValueError: If protocol not supported or data invalid
        """
        # Auto-detect protocol if not provided
        if not protocol:
            protocol = self.detect_protocol(raw_data)
            if not protocol:
                raise ValueError("Cannot detect protocol from raw data")
        
        # Get adapter
        if protocol not in self.adapters:
            raise ValueError(f"Protocol '{protocol}' not supported. Available: {list(self.adapters.keys())}")
        
        adapter = self.adapters[protocol]
        
        # Parse data
        parsed_data = adapter.parse(raw_data)
        
        # Validate
        is_valid, errors = adapter.validate(parsed_data)
        if not is_valid:
            raise ValueError(f"Invalid lab data: {', '.join(errors)}")
        
        # Add parsing metadata
        parsed_data['parsing_metadata'] = {
            'protocol': protocol,
            'adapter': adapter.get_protocol_name(),
            'parsed_at': datetime.now().isoformat(),
            'supported_formats': adapter.get_supported_formats()
        }
        
        return parsed_data
    
    def get_supported_protocols(self) -> List[str]:
        """
        Get list of supported protocols
        
        Returns:
            List of protocol names
        """
        return list(self.adapters.keys())
    
    def get_adapter(self, protocol: str) -> Optional[LabDeviceAdapter]:
        """
        Get adapter for specific protocol
        
        Args:
            protocol: Protocol name
            
        Returns:
            Adapter instance or None if not found
        """
        return self.adapters.get(protocol)

