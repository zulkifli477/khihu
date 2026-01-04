"""
Imaging Study Registry
Manages imaging studies and maintains traceability
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class ImagingStudyRegistry:
    """
    Registry for imaging studies
    Maintains traceability and study metadata
    """
    
    def __init__(self):
        """Initialize study registry"""
        self.studies: Dict[str, Dict[str, Any]] = {}
    
    def register_study(self, metadata: Dict[str, Any], 
                      file_path: Optional[str] = None) -> str:
        """
        Register an imaging study
        
        Args:
            metadata: Imaging metadata
            file_path: Path to imaging file (optional)
            
        Returns:
            Study registry ID
        """
        study_id = str(uuid.uuid4())
        
        study_record = {
            'study_id': study_id,
            'study_instance_uid': metadata.get('study_info', {}).get('study_instance_uid'),
            'registered_at': datetime.now().isoformat(),
            'metadata': metadata,
            'file_path': file_path,
            'status': 'REGISTERED',
            'inference_triggered': False,
            'inference_results': None
        }
        
        self.studies[study_id] = study_record
        
        return study_id
    
    def get_study(self, study_id: str) -> Optional[Dict[str, Any]]:
        """
        Get study by ID
        
        Args:
            study_id: Study registry ID
            
        Returns:
            Study record or None
        """
        return self.studies.get(study_id)
    
    def update_study_inference(self, study_id: str, inference_result: Dict[str, Any]):
        """
        Update study with inference results
        
        Args:
            study_id: Study registry ID
            inference_result: AI inference result
        """
        if study_id in self.studies:
            self.studies[study_id]['inference_triggered'] = True
            self.studies[study_id]['inference_results'] = inference_result
            self.studies[study_id]['inference_at'] = datetime.now().isoformat()
    
    def get_study_traceability(self, study_id: str) -> Dict[str, Any]:
        """
        Get complete traceability information for study
        
        Args:
            study_id: Study registry ID
            
        Returns:
            Traceability dictionary
        """
        study = self.get_study(study_id)
        if not study:
            return {}
        
        return {
            'study_id': study_id,
            'study_instance_uid': study.get('study_instance_uid'),
            'registered_at': study.get('registered_at'),
            'file_path': study.get('file_path'),
            'metadata': study.get('metadata'),
            'inference_triggered': study.get('inference_triggered', False),
            'inference_at': study.get('inference_at'),
            'status': study.get('status')
        }
    
    def list_studies(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all studies, optionally filtered by status
        
        Args:
            status: Status filter (optional)
            
        Returns:
            List of study records
        """
        if status:
            return [s for s in self.studies.values() if s.get('status') == status]
        return list(self.studies.values())

