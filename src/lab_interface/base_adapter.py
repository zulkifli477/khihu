"""
Base Adapter for Lab Device Interfaces
Abstract base class for all lab device adapters
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

class LabDeviceAdapter(ABC):
    """
    Abstract base class for lab device adapters
    Each adapter handles a specific protocol (HL7, ASTM, FHIR, etc.)
    """
    
    def __init__(self, protocol_name: str):
        """
        Initialize adapter
        
        Args:
            protocol_name: Name of the protocol (e.g., "HL7", "ASTM")
        """
        self.protocol_name = protocol_name
        self.supported_formats = []
    
    @abstractmethod
    def parse(self, raw_data: Any) -> Dict[str, Any]:
        """
        Parse raw data from lab device into standardized format
        
        Args:
            raw_data: Raw data from lab device (format depends on protocol)
            
        Returns:
            Standardized lab data dictionary
        """
        pass
    
    @abstractmethod
    def validate(self, parsed_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate parsed data
        
        Args:
            parsed_data: Parsed lab data
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        pass
    
    @abstractmethod
    def extract_sample_metadata(self, raw_data: Any) -> Dict[str, Any]:
        """
        Extract sample metadata (ID, timestamp, device info, etc.)
        
        Args:
            raw_data: Raw data from lab device
            
        Returns:
            Sample metadata dictionary
        """
        pass
    
    def get_protocol_name(self) -> str:
        """Get protocol name"""
        return self.protocol_name
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported formats"""
        return self.supported_formats.copy()
    
    def _create_standard_format(self, 
                                sample_id: str,
                                timestamp: datetime,
                                device_id: str,
                                results: List[Dict[str, Any]],
                                qc_status: str = "PASS") -> Dict[str, Any]:
        """
        Create standardized format for lab data
        
        Args:
            sample_id: Sample identifier
            timestamp: Sample collection/processing timestamp
            device_id: Lab device identifier
            results: List of lab results
            qc_status: Quality control status
            
        Returns:
            Standardized lab data dictionary
        """
        return {
            'sample_metadata': {
                'sample_id': sample_id,
                'timestamp': timestamp.isoformat() if isinstance(timestamp, datetime) else timestamp,
                'device_id': device_id,
                'protocol': self.protocol_name,
                'qc_status': qc_status
            },
            'results': results,
            'parsed_at': datetime.now().isoformat()
        }

