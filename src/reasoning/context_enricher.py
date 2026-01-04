"""
Clinical Context Enricher
Enriches clinical reasoning with lifestyle, demographic, and risk factor modifiers
"""
from typing import Dict, Any, Optional, List

class ClinicalContextEnricher:
    """
    Enriches clinical context with lifestyle and demographic factors
    These factors modify diagnosis probability and severity, but do not determine diagnosis
    """
    
    def __init__(self):
        """Initialize context enricher"""
        pass
    
    def enrich_context(self, evidence: Dict[str, Any],
                      matched_patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Enrich clinical context with modifiers
        
        Args:
            evidence: Aggregated evidence dictionary
            matched_patterns: List of matched patterns
            
        Returns:
            Enriched context with modifiers
        """
        demographics = evidence.get('demographics', {})
        lifestyle = evidence.get('lifestyle', {})
        medical_history = evidence.get('medical_history', {})
        
        # Calculate lifestyle modifiers
        lifestyle_modifiers = self._calculate_lifestyle_modifiers(lifestyle)
        
        # Calculate demographic modifiers
        demographic_modifiers = self._calculate_demographic_modifiers(demographics)
        
        # Calculate risk factor modifiers
        risk_modifiers = self._calculate_risk_modifiers(
            demographics, lifestyle, medical_history
        )
        
        # Apply modifiers to matched patterns
        enriched_patterns = self._apply_modifiers_to_patterns(
            matched_patterns,
            lifestyle_modifiers,
            demographic_modifiers,
            risk_modifiers
        )

        return {
            'lifestyle_modifiers': lifestyle_modifiers,
            'demographic_modifiers': demographic_modifiers,
            'risk_modifiers': risk_modifiers,
            'enriched_patterns': enriched_patterns,
            'context_summary': self._generate_context_summary(
                demographics, lifestyle, medical_history
            )
        }
    
    def _calculate_lifestyle_modifiers(self, lifestyle: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate lifestyle-based modifiers"""
        modifiers = {
            'smoking': {'factor': 1.0, 'description': ''},
            'alcohol': {'factor': 1.0, 'description': ''}
        }
        
        # Smoking modifier
        smoking = lifestyle.get('smoking', '').lower()
        if 'aktif' in smoking or 'pecandu' in smoking:
            modifiers['smoking'] = {
                'factor': 1.2,  # Increase risk for respiratory, cardiovascular
                'description': 'Merokok aktif meningkatkan risiko penyakit pernapasan dan kardiovaskular'
            }
        elif 'pasif' in smoking:
            modifiers['smoking'] = {
                'factor': 1.1,
                'description': 'Paparan asap rokok pasif dapat meningkatkan risiko'
            }
        
        # Alcohol modifier
        alcohol = lifestyle.get('alcohol', '').lower()
        if 'aktif' in alcohol or 'pecandu' in alcohol:
            modifiers['alcohol'] = {
                'factor': 1.2,  # Increase risk for liver, metabolic diseases
                'description': 'Konsumsi alkohol aktif meningkatkan risiko penyakit hati dan metabolik'
            }
        elif 'pasif' in alcohol:
            modifiers['alcohol'] = {
                'factor': 1.05,
                'description': 'Paparan alkohol dapat mempengaruhi kesehatan'
            }
        
        return modifiers
    
    def _calculate_demographic_modifiers(self, demographics: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate demographic-based modifiers"""
        modifiers = {
            'age': {'factor': 1.0, 'description': ''},
            'gender': {'factor': 1.0, 'description': ''},
            'blood_type': {'factor': 1.0, 'description': ''}
        }
        
        # Age modifier
        age = demographics.get('age')
        if age:
            if age >= 60:
                modifiers['age'] = {
                    'factor': 1.15,  # Elderly have higher risk
                    'description': f'Usia {age} tahun meningkatkan risiko komplikasi'
                }
            elif age < 18:
                modifiers['age'] = {
                    'factor': 1.1,  # Children may have different presentations
                    'description': f'Usia {age} tahun memerlukan pertimbangan khusus'
                }
        
        # Gender modifier (minimal, mainly for context)
        gender = demographics.get('gender', '').lower()
        if gender:
            modifiers['gender'] = {
                'factor': 1.0,  # Gender doesn't significantly modify risk
                'description': f'Jenis kelamin {gender} mempengaruhi reference ranges lab'
            }
        
        # Blood type modifier (minimal, mainly for context)
        blood_type = demographics.get('blood_type')
        if blood_type:
            modifiers['blood_type'] = {
                'factor': 1.0,  # Blood type doesn't significantly modify risk
                'description': f'Golongan darah {blood_type} untuk konteks klinis'
            }
        
        return modifiers
    
    def _calculate_risk_modifiers(self, demographics: Dict[str, Any],
                                 lifestyle: Dict[str, Any],
                                 medical_history: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate risk factor modifiers"""
        risk_factors = []
        total_modifier = 1.0
        
        # Check for diabetes risk
        past_diseases = medical_history.get('past_diseases', [])
        for disease in past_diseases:
            if 'diabetes' in disease.lower():
                risk_factors.append('Riwayat diabetes')
                total_modifier *= 1.1
        
        # Check for hypertension risk
        for disease in past_diseases:
            if 'hipertensi' in disease.lower() or 'hypertension' in disease.lower():
                risk_factors.append('Riwayat hipertensi')
                total_modifier *= 1.1
        
        # Check for family history
        family_history = medical_history.get('family_history', [])
        if family_history:
            risk_factors.append('Riwayat keluarga')
            total_modifier *= 1.05
        
        return {
            'risk_factors': risk_factors,
            'total_modifier': total_modifier,
            'description': 'Faktor risiko yang teridentifikasi'
        }
    
    def _apply_modifiers_to_patterns(self, matched_patterns: List[Dict[str, Any]],
                                     lifestyle_modifiers: Dict[str, Any],
                                     demographic_modifiers: Dict[str, Any],
                                     risk_modifiers: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Apply modifiers to matched patterns"""
        enriched_patterns = []
        
        for pattern in matched_patterns:
            enriched = pattern.copy()
            original_score = pattern.get('fit_score', 0)
            
            # Apply lifestyle modifiers for relevant diseases
            disease_category = pattern.get('category', '').lower()
            if 'respiratory' in disease_category or 'cardiovascular' in disease_category:
                smoking_factor = lifestyle_modifiers.get('smoking', {}).get('factor', 1.0)
                enriched['fit_score'] = min(1.0, original_score * smoking_factor)
                enriched['modifier_applied'] = 'smoking'
            
            if 'liver' in disease_category or 'metabolic' in disease_category:
                alcohol_factor = lifestyle_modifiers.get('alcohol', {}).get('factor', 1.0)
                enriched['fit_score'] = min(1.0, original_score * alcohol_factor)
                enriched['modifier_applied'] = 'alcohol'
            
            # Apply age modifier for elderly
            age_factor = demographic_modifiers.get('age', {}).get('factor', 1.0)
            if age_factor > 1.0:
                enriched['fit_score'] = min(1.0, enriched['fit_score'] * 1.05)
            
            # Apply risk modifiers
            risk_factor = risk_modifiers.get('total_modifier', 1.0)
            if risk_factor > 1.0:
                enriched['fit_score'] = min(1.0, enriched['fit_score'] * risk_factor)
            
            enriched_patterns.append(enriched)
        
        # Re-sort by modified fit score
        enriched_patterns.sort(key=lambda x: x.get('fit_score', 0), reverse=True)
        
        return enriched_patterns
    
    def _generate_context_summary(self, demographics: Dict[str, Any],
                                 lifestyle: Dict[str, Any],
                                 medical_history: Dict[str, Any]) -> str:
        """Generate context summary"""
        summary_parts = []
        
        age = demographics.get('age')
        gender = demographics.get('gender', '')
        if age and gender:
            summary_parts.append(f"Pasien {gender}, {age} tahun")
        
        smoking = lifestyle.get('smoking', '')
        if smoking and 'tidak' not in smoking.lower():
            summary_parts.append(f"Riwayat merokok: {smoking}")
        
        alcohol = lifestyle.get('alcohol', '')
        if alcohol and 'tidak' not in alcohol.lower():
            summary_parts.append(f"Riwayat alkohol: {alcohol}")
        
        past_diseases = medical_history.get('past_diseases', [])
        if past_diseases:
            summary_parts.append(f"Riwayat penyakit: {', '.join(past_diseases)}")
        
        return " | ".join(summary_parts) if summary_parts else "Konteks klinis standar"

