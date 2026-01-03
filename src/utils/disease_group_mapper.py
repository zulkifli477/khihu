"""
Disease Group Mapper
Maps symptoms, lab findings, and vital signs to disease groups
and infers ICD-10 ranges with appropriate confidence levels
"""
from typing import Dict, Any, List, Tuple, Optional
import yaml
import re

from src.utils.helpers import load_yaml_config

class DiseaseGroupMapper:
    """
    Maps clinical findings to disease groups and ICD-10 ranges
    Supports ~26,000 diseases through hierarchical taxonomy
    """
    
    def __init__(self):
        """Initialize disease group mapper"""
        self.taxonomy = load_yaml_config("config/disease_taxonomy_extended.yaml")
        self.icd10_ranges = load_yaml_config("config/icd10_range_registry.yaml")
        self.icd10_mapping = load_yaml_config("config/icd10_mapping.yaml")
        
        # Build lookup dictionaries
        self._build_lookup_dicts()
    
    def _build_lookup_dicts(self):
        """Build lookup dictionaries for efficient searching"""
        # Map ICD-10 codes to groups
        self.code_to_group = {}
        for category in self.taxonomy['taxonomy']:
            for system in category['systems']:
                for group in system['groups']:
                    if 'anchor_diseases' in group:
                        for code in group['anchor_diseases']:
                            self.code_to_group[code] = {
                                'category': category['category'],
                                'system': system['system'],
                                'group': group['group'],
                                'icd10_range': group['icd10_range'],
                                'infectious': group['infectious_flag'],
                                'chronic': group['chronic_flag'],
                                'sensitive': group.get('sensitive', False)
                            }
        
        # Map ICD-10 ranges to descriptions
        self.range_to_description = {}
        for range_info in self.icd10_ranges['icd10_ranges']:
            self.range_to_description[range_info['range']] = range_info
    
    def classify_to_group(self, symptoms: Dict[str, Any], lab: Dict[str, Any], 
                         vital: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Classify patient findings to disease groups
        
        Args:
            symptoms: Dictionary of symptoms (e.g., {'fever': True, 'cough': True})
            lab: Dictionary of lab values
            vital: Dictionary of vital signs
            
        Returns:
            List of disease groups with confidence scores
        """
        groups = []
        
        # Extract patterns
        patterns = self._extract_patterns(symptoms, lab, vital)
        
        # Match patterns to groups using taxonomy rules
        for pattern in patterns:
            matched_groups = self._match_pattern_to_groups(pattern)
            groups.extend(matched_groups)
        
        # Remove duplicates and sort by confidence
        unique_groups = self._deduplicate_groups(groups)
        unique_groups.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        
        return unique_groups[:5]  # Return top 5 groups
    
    def _extract_patterns(self, symptoms: Dict[str, Any], lab: Dict[str, Any], 
                         vital: Dict[str, Any]) -> List[str]:
        """
        Extract clinical patterns from patient data
        
        Args:
            symptoms: Symptoms dictionary
            lab: Lab values dictionary
            vital: Vital signs dictionary
            
        Returns:
            List of pattern strings
        """
        patterns = []
        
        # Fever patterns
        temp = vital.get('temperature', 0)
        if temp > 38.5:
            patterns.append('fever')
            patterns.append('high_fever')
        elif temp > 37.5:
            patterns.append('fever')
        
        # Respiratory patterns
        if symptoms.get('cough', False) or symptoms.get('dyspnea', False):
            patterns.append('respiratory_symptoms')
        
        # Lab patterns
        leukosit = lab.get('leukosit', 0)
        if leukosit > 15000:
            patterns.append('leukocytosis')
        elif leukosit < 4000:
            patterns.append('leukopenia')
        
        trombosit = lab.get('trombosit', 0)
        if trombosit < 100000:
            patterns.append('thrombocytopenia')
        
        hematocrit = lab.get('hematocrit', 0)
        if hematocrit > 50:
            patterns.append('hemoconcentration')
        
        glucose = lab.get('glucose', 0)
        if glucose > 180:
            patterns.append('hyperglycemia')
        
        urine_glucose = lab.get('urine_glucose', '')
        if urine_glucose == 'Positive':
            patterns.append('glucosuria')
        
        # Vital patterns
        sbp = vital.get('systolic_bp', 0)
        dbp = vital.get('diastolic_bp', 0)
        if sbp >= 140 and dbp >= 90:
            patterns.append('hypertension')
        
        if sbp < 90:
            patterns.append('hypotension')
        
        hr = vital.get('heart_rate', 0)
        if hr > 120:
            patterns.append('tachycardia')
        elif hr < 50:
            patterns.append('bradycardia')
        
        spo2 = vital.get('spo2', 0)
        if spo2 < 94:
            patterns.append('hypoxia')
        
        # TB specific
        afb = lab.get('afb_result', '')
        if afb == 'Positive':
            patterns.append('afb_positive')
        
        # CKD patterns
        kreatinin = lab.get('kreatinin', 0)
        ureum = lab.get('ureum', 0)
        if kreatinin > 1.5 or ureum > 40:
            patterns.append('renal_impairment')
        
        # Combined patterns
        if 'fever' in patterns and 'leukocytosis' in patterns and 'respiratory_symptoms' in patterns:
            patterns.append('fever + leukocytosis + respiratory_symptoms')
        
        if 'thrombocytopenia' in patterns and 'hemoconcentration' in patterns and 'fever' in patterns:
            patterns.append('thrombocytopenia + hemoconcentration + fever')
        
        if 'afb_positive' in patterns and 'fever' in patterns:
            patterns.append('afb_positive + chronic_fever + weight_loss')
        
        if 'hyperglycemia' in patterns and 'glucosuria' in patterns:
            patterns.append('hyperglycemia + glucosuria')
        
        if 'hypertension' in patterns and leukosit >= 6000 and leukosit <= 10000:
            patterns.append('hypertension + normal_labs')
        
        if 'renal_impairment' in patterns:
            hb = lab.get('hemoglobin', 0)
            if hb < 12:
                patterns.append('elevated_creatinine + elevated_urea + anemia')
        
        if 'hypotension' in patterns and 'tachycardia' in patterns and 'fever' in patterns:
            patterns.append('hypotension + tachycardia + fever')
        
        if 'hypoxia' in patterns and 'fever' in patterns and 'respiratory_symptoms' in patterns:
            patterns.append('hypoxia + fever + respiratory_symptoms')
        
        if 'leukopenia' in patterns:
            hb = lab.get('hemoglobin', 0)
            if hb < 12:
                patterns.append('leukopenia + anemia + weight_loss')
        
        sgot = lab.get('sgot', 0)
        sgpt = lab.get('sgpt', 0)
        if sgot > 100 or sgpt > 100:
            patterns.append('elevated_liver_enzymes + jaundice')
        
        urine_leukocyte = lab.get('urine_leukocyte', '')
        if '10-20' in str(urine_leukocyte) or '20+' in str(urine_leukocyte):
            patterns.append('urinary_leukocytosis + dysuria')
        
        return patterns
    
    def _match_pattern_to_groups(self, pattern: str) -> List[Dict[str, Any]]:
        """
        Match pattern to disease groups using taxonomy rules
        
        Args:
            pattern: Pattern string
            
        Returns:
            List of matched groups
        """
        matched_groups = []
        
        # Check inference rules
        if 'group_inference_rules' in self.taxonomy:
            for rule in self.taxonomy['group_inference_rules'].get('patterns', []):
                if rule['pattern'] == pattern:
                    for group_path in rule.get('likely_groups', []):
                        group_info = self._parse_group_path(group_path)
                        if group_info:
                            matched_groups.append({
                                'category': group_info['category'],
                                'system': group_info['system'],
                                'group': group_info['group'],
                                'icd10_range': group_info.get('icd10_range', ''),
                                'confidence': 0.7,
                                'pattern_matched': pattern,
                                'safety_note': rule.get('safety_note', '')
                            })
        
        return matched_groups
    
    def _parse_group_path(self, group_path: str) -> Optional[Dict[str, Any]]:
        """
        Parse group path string to group information
        
        Args:
            group_path: Path like "Infectious.Respiratory Infections.Tuberculosis"
            
        Returns:
            Group information dictionary or None
        """
        parts = group_path.split('.')
        if len(parts) != 3:
            return None
        
        category_name, system_name, group_name = parts
        
        # Find in taxonomy
        for category in self.taxonomy['taxonomy']:
            if category['category'] == category_name:
                for system in category['systems']:
                    if system['system'] == system_name:
                        for group in system['groups']:
                            if group['group'] == group_name:
                                return {
                                    'category': category_name,
                                    'system': system_name,
                                    'group': group_name,
                                    'icd10_range': group.get('icd10_range', ''),
                                    'infectious': group.get('infectious_flag', False),
                                    'chronic': group.get('chronic_flag', False),
                                    'sensitive': group.get('sensitive', False)
                                }
        
        return None
    
    def infer_icd10_range(self, group: Dict[str, Any], confidence: float) -> Dict[str, Any]:
        """
        Infer ICD-10 range from disease group
        
        Args:
            group: Disease group dictionary
            confidence: Confidence score (0-1)
            
        Returns:
            ICD-10 range information with confidence level
        """
        icd10_range = group.get('icd10_range', '')
        
        if not icd10_range:
            return {
                'range': 'Unknown',
                'confidence': 'low',
                'description': 'Unable to determine ICD-10 range'
            }
        
        # Get range description
        range_info = self.range_to_description.get(icd10_range)
        if not range_info:
            # Try to find partial match
            range_info = self._find_partial_range_match(icd10_range)
        
        if range_info:
            # Determine confidence level
            if confidence >= 0.8:
                conf_level = 'high'
            elif confidence >= 0.6:
                conf_level = 'medium'
            else:
                conf_level = 'low'
            
            # For sensitive diseases, downgrade to group level
            if group.get('sensitive', False):
                conf_level = 'sensitive'
            
            return {
                'range': icd10_range,
                'confidence': conf_level,
                'description': range_info.get('description', ''),
                'infectious': range_info.get('infectious', False),
                'chronic': range_info.get('chronic', False),
                'typical_lab_pattern': range_info.get('typical_lab_pattern', ''),
                'safety_note': range_info.get('safety_note', '')
            }
        
        return {
            'range': icd10_range,
            'confidence': 'low',
            'description': 'ICD-10 range found but no detailed description available'
        }
    
    def _find_partial_range_match(self, icd10_range: str) -> Optional[Dict[str, Any]]:
        """
        Find partial match for ICD-10 range
        
        Args:
            icd10_range: ICD-10 range string (e.g., "A15-A19")
            
        Returns:
            Range information or None
        """
        # Extract base code (e.g., "A15" from "A15-A19")
        match = re.match(r'([A-Z]\d+)', icd10_range)
        if match:
            base_code = match.group(1)
            base_letter = base_code[0]
            base_num = int(base_code[1:])
            
            # Find ranges that contain this base
            for range_info in self.icd10_ranges['icd10_ranges']:
                range_str = range_info['range']
                range_match = re.match(r'([A-Z])(\d+)-([A-Z])(\d+)', range_str)
                if range_match:
                    start_letter, start_num, end_letter, end_num = range_match.groups()
                    if (base_letter == start_letter == end_letter and 
                        int(start_num) <= base_num <= int(end_num)):
                        return range_info
        
        return None
    
    def downgrade_to_safe_group_if_sensitive(self, group: Dict[str, Any], 
                                             icd10_code: Optional[str] = None) -> Dict[str, Any]:
        """
        Downgrade to safe group level if disease is sensitive
        
        Args:
            group: Disease group dictionary
            icd10_code: Specific ICD-10 code (optional)
            
        Returns:
            Safe group representation
        """
        # Check if group is sensitive
        if group.get('sensitive', False):
            return {
                'category': group.get('category', ''),
                'system': group.get('system', ''),
                'group': group.get('group', ''),
                'icd10_range': group.get('icd10_range', ''),
                'level': 'group',
                'specific_code': None,
                'safety_note': group.get('safety_note', 'Indicative only - requires confirmation'),
                'recommendation': 'Further investigation and confirmation required'
            }
        
        # Check if specific code is sensitive (e.g., HIV, cancer)
        if icd10_code:
            # Check if code is in sensitive ranges
            sensitive_ranges = ['B20-B24', 'Z21', 'C00-C97', 'D37-D48']
            for sensitive_range in sensitive_ranges:
                if self._code_in_range(icd10_code, sensitive_range):
                    return {
                        'category': group.get('category', ''),
                        'system': group.get('system', ''),
                        'group': group.get('group', ''),
                        'icd10_range': group.get('icd10_range', ''),
                        'level': 'group',
                        'specific_code': None,
                        'safety_note': 'Indicative only - requires confirmation',
                        'recommendation': 'Further investigation and confirmation required'
                    }
        
        # Not sensitive - can return specific code
        return {
            'category': group.get('category', ''),
            'system': group.get('system', ''),
            'group': group.get('group', ''),
            'icd10_range': group.get('icd10_range', ''),
            'level': 'specific',
            'specific_code': icd10_code,
            'safety_note': '',
            'recommendation': ''
        }
    
    def _code_in_range(self, code: str, range_str: str) -> bool:
        """
        Check if ICD-10 code is in range
        
        Args:
            code: ICD-10 code (e.g., "B20")
            range_str: Range string (e.g., "B20-B24")
            
        Returns:
            True if code is in range
        """
        match = re.match(r'([A-Z])(\d+)-([A-Z])(\d+)', range_str)
        if match:
            start_letter, start_num, end_letter, end_num = match.groups()
            code_match = re.match(r'([A-Z])(\d+)', code)
            if code_match:
                code_letter, code_num = code_match.groups()
                if (code_letter == start_letter == end_letter and 
                    int(start_num) <= int(code_num) <= int(end_num)):
                    return True
        
        return False
    
    def _deduplicate_groups(self, groups: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate groups and merge confidence scores
        
        Args:
            groups: List of group dictionaries
            
        Returns:
            Deduplicated list
        """
        seen = {}
        for group in groups:
            key = f"{group.get('category')}.{group.get('system')}.{group.get('group')}"
            if key not in seen:
                seen[key] = group
            else:
                # Merge confidence scores
                existing_conf = seen[key].get('confidence', 0)
                new_conf = group.get('confidence', 0)
                seen[key]['confidence'] = max(existing_conf, new_conf)
        
        return list(seen.values())
    
    def get_group_from_icd10(self, icd10_code: str) -> Optional[Dict[str, Any]]:
        """
        Get disease group from specific ICD-10 code
        
        Args:
            icd10_code: ICD-10 code
            
        Returns:
            Group information or None
        """
        # First check anchor diseases
        if icd10_code in self.code_to_group:
            return self.code_to_group[icd10_code]
        
        # Try to find in ICD-10 mapping
        for disease in self.icd10_mapping.get('icd10_codes', []):
            if disease['code'] == icd10_code:
                # Find corresponding group
                for category in self.taxonomy['taxonomy']:
                    for system in category['systems']:
                        for group in system['groups']:
                            if disease['code'] in group.get('anchor_diseases', []):
                                return {
                                    'category': category['category'],
                                    'system': system['system'],
                                    'group': group['group'],
                                    'icd10_range': group.get('icd10_range', ''),
                                    'infectious': group.get('infectious_flag', False),
                                    'chronic': group.get('chronic_flag', False),
                                    'sensitive': group.get('sensitive', False)
                                }
        
        return None

