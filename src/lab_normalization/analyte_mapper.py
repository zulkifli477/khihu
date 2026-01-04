"""
Analyte Mapper for Lab Data Normalization
Maps various analyte names to standard names
"""
from typing import Dict, Any, Optional, List
import re

class AnalyteMapper:
    """
    Maps various analyte names to standard names
    Handles synonyms, abbreviations, and different naming conventions
    """
    
    def __init__(self):
        """Initialize analyte mapper"""
        # Standard analyte names mapping
        self.analyte_mapping = {
            # Glucose
            'glucose': ['glucose', 'glu', 'gds', 'gdp', 'gd2pp', 'blood glucose', 'blood sugar', 'bs'],
            
            # Hemoglobin
            'hemoglobin': ['hemoglobin', 'hgb', 'hb', 'hgb (hemoglobin)', 'hemoglobin (hgb)'],
            
            # Hematocrit
            'hematocrit': ['hematocrit', 'hct', 'ht', 'pcv', 'packed cell volume'],
            
            # White Blood Cell / Leukosit
            'leukosit': ['leukosit', 'wbc', 'white blood cell', 'white blood count', 'leucocyte', 'leukocyte'],
            
            # Platelet / Trombosit
            'trombosit': ['trombosit', 'platelet', 'plt', 'platelet count', 'thrombocyte'],
            
            # Creatinine
            'kreatinin': ['kreatinin', 'creatinine', 'creat', 'cr', 'serum creatinine'],
            
            # Urea / Ureum
            'ureum': ['ureum', 'urea', 'bun', 'blood urea nitrogen', 'serum urea'],
            
            # SGOT / AST
            'sgot': ['sgot', 'ast', 'aspartate aminotransferase', 'asat', 'got'],
            
            # SGPT / ALT
            'sgpt': ['sgpt', 'alt', 'alanine aminotransferase', 'alat', 'gpt'],
            
            # Bilirubin
            'bilirubin': ['bilirubin', 'bil', 'total bilirubin', 'tbili'],
            
            # Temperature
            'temperature': ['temperature', 'temp', 'body temperature', 'fever'],
            
            # Blood Pressure
            'systolic_bp': ['systolic bp', 'systolic blood pressure', 'sbp', 'systolic', 'sys'],
            'diastolic_bp': ['diastolic bp', 'diastolic blood pressure', 'dbp', 'diastolic', 'dia'],
            
            # Heart Rate
            'heart_rate': ['heart rate', 'hr', 'pulse', 'pulse rate', 'nadi'],
            
            # Respiratory Rate
            'respiratory_rate': ['respiratory rate', 'rr', 'respiration', 'breathing rate'],
            
            # SpO2
            'spo2': ['spo2', 'o2 sat', 'oxygen saturation', 'sao2', 'sp o2'],
            
            # Urine
            'urine_protein': ['urine protein', 'protein urine', 'protein in urine', 'urine prot'],
            'urine_glucose': ['urine glucose', 'glucose urine', 'glucosuria', 'urine glu'],
            'urine_keton': ['urine keton', 'keton urine', 'ketonuria', 'urine ketone'],
            'urine_erythrocyte': ['urine erythrocyte', 'rbc urine', 'red blood cell urine', 'hematuria'],
            'urine_leukocyte': ['urine leukocyte', 'wbc urine', 'white blood cell urine', 'pyuria'],
            
            # Sputum
            'afb_result': ['afb', 'bta', 'acid fast bacilli', 'tuberculosis test', 'tb test']
        }
        
        # Create reverse mapping for fast lookup
        self.reverse_mapping = {}
        for standard_name, variants in self.analyte_mapping.items():
            for variant in variants:
                self.reverse_mapping[variant.lower()] = standard_name
    
    def map_to_standard(self, analyte_name: str) -> str:
        """
        Map analyte name to standard name
        
        Args:
            analyte_name: Input analyte name
            
        Returns:
            Standard analyte name
        """
        if not analyte_name:
            return analyte_name
        
        # Normalize input
        normalized = analyte_name.lower().strip()
        
        # Remove common prefixes/suffixes
        normalized = re.sub(r'^(serum|plasma|blood|urine|sputum)\s+', '', normalized)
        normalized = re.sub(r'\s+(serum|plasma|blood|urine|sputum)$', '', normalized)
        
        # Direct lookup
        if normalized in self.reverse_mapping:
            return self.reverse_mapping[normalized]
        
        # Partial match
        for variant, standard in self.reverse_mapping.items():
            if variant in normalized or normalized in variant:
                return standard
        
        # Check if contains key terms
        for standard_name, variants in self.analyte_mapping.items():
            for variant in variants:
                if variant in normalized:
                    return standard_name
        
        # Return original if no match
        return analyte_name
    
    def get_variants(self, standard_name: str) -> List[str]:
        """
        Get all variants for a standard analyte name
        
        Args:
            standard_name: Standard analyte name
            
        Returns:
            List of variant names
        """
        return self.analyte_mapping.get(standard_name, [standard_name])
    
    def is_known_analyte(self, analyte_name: str) -> bool:
        """
        Check if analyte is known (has mapping)
        
        Args:
            analyte_name: Analyte name to check
            
        Returns:
            True if analyte is known
        """
        mapped = self.map_to_standard(analyte_name)
        return mapped in self.analyte_mapping

