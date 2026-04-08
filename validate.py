#!/usr/bin/env python3
"""
Police SOP Audit System - Initialization & Validation Script
Run this to setup and verify the system
"""
import os
import sys
import json

def check_structure():
    """Verify project structure"""
    required_paths = [
        "backend/main.py",
        "backend/app/services/extraction.py",
        "backend/app/services/matching.py", 
        "backend/app/services/scoring.py",
        "backend/app/services/reporting.py",
        "backend/app/api/routes.py",
        "backend/app/models/database.py",
        "backend/app/utils/audit_logger.py",
        "backend/app/utils/pdf_parser.py",
        "frontend/App.jsx",
        "frontend/src/components/Upload.jsx",
        "frontend/src/components/AuditReport.jsx",
        "docs/ARCHITECTURE.md",
        "docs/SETUP.md",
        "README.md"
    ]

    print("🔍 Checking project structure...")
    missing = []
    for path in required_paths:
        full_path = os.path.join(os.path.dirname(__file__), path)
        if os.path.exists(full_path):
            print(f"  ✅ {path}")
        else:
            print(f"  ❌ {path} MISSING")
            missing.append(path)

    if missing:
        print(f"\n⚠️  {len(missing)} files missing")
        return False
    else:
        print(f"\n✅ All {len(required_paths)} required files present")
        return True

def check_dependencies():
    """Check if Python dependencies are installed"""
    print("\n🔍 Checking Python dependencies...")
    required = [
        "fastapi", "uvicorn", "sqlalchemy", "pydantic", 
        "sentence_transformers", "sklearn", "fitz", "openai", "jinja2"
    ]

    missing = []
    for dep in required:
        try:
            __import__(dep)
            print(f"  ✅ {dep}")
        except ImportError:
            print(f"  ❌ {dep} not installed")
            missing.append(dep)

    if missing:
        print(f"\n⚠️  Missing dependencies. Run: pip install -r backend/requirements.txt")
        return False
    return True

def init_database():
    """Initialize database with SOP steps"""
    print("\n🔍 Initializing database...")
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
        from app.models.database import init_db, get_session, SOPStep

        engine = init_db()
        db = get_session(engine)

        # Check if SOP steps exist
        count = db.query(SOPStep).count()
        if count == 0:
            print("  Loading sample SOP steps...")
            with open("backend/sample_sop.json") as f:
                steps = json.load(f)
                for step in steps:
                    db.add(SOPStep(**step))
                db.commit()
            print(f"  ✅ Loaded {len(steps)} SOP steps")
        else:
            print(f"  ✅ Database already has {count} SOP steps")
        return True
    except Exception as e:
        print(f"  ❌ Database error: {e}")
        return False

def main():
    print("="*60)
    print("Police SOP Audit System - Setup Validation")
    print("="*60)

    structure_ok = check_structure()
    deps_ok = check_dependencies()
    db_ok = init_database()

    print("\n" + "="*60)
    if structure_ok and deps_ok and db_ok:
        print("✅ System ready for use")
        print("\nNext steps:")
        print("  1. Set EXTRACTION_API_KEY in backend/.env")
        print("  2. Run backend: cd backend && python main.py")
        print("  3. Run frontend: cd frontend && npm run dev")
        print("  4. Open http://localhost:5173")
    else:
        print("❌ Setup incomplete. Please fix issues above.")
    print("="*60)

if __name__ == "__main__":
    main()
