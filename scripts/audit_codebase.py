"""
Codebase Audit Script
Audits and synchronizes all modules
"""
import json
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.audit.code_auditor import CodeAuditor

def main():
    """Main audit function"""
    print("🔍 Starting Codebase Audit...")
    
    auditor = CodeAuditor()
    report = auditor.audit_codebase()
    
    # Print report
    print("\n" + "="*60)
    print("CODEBASE AUDIT REPORT")
    print("="*60)
    
    print("\n📂 Folder Structure:")
    for module, info in report['folder_structure'].items():
        print(f"  {module}: {info['file_count']} files")
    
    print("\n📄 File Status:")
    used_count = sum(1 for status in report['file_status'].values() if status == 'USED')
    idle_count = sum(1 for status in report['file_status'].values() if 'IDLE' in status)
    print(f"  USED: {used_count} files")
    print(f"  IDLE (preserved): {idle_count} files")
    
    print("\n🔗 Integration Report:")
    for integration, status in report['integration_report'].items():
        print(f"  {integration}: {status}")
    
    print("\n✅ Output Consistency:")
    print(f"  Status: {report['output_consistency']['status']}")
    print(f"  Common fields: {len(report['output_consistency']['common_fields'])}")
    
    print("\n📝 Notes:")
    print(f"  {report['notes']}")
    
    # Save report to JSON
    report_path = "audit_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Report saved to: {report_path}")
    
    return report

if __name__ == "__main__":
    main()

