#!/usr/bin/env python3
"""
Quick setup verification script for IntelliExtract API.
Run this to verify your installation and configuration.
"""

import sys
import os

def check_python_version():
    """Check if Python version is 3.11+"""
    print("🔍 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 11:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    elif version.major >= 3 and version.minor >= 9:
        print(f"   ⚠️  Python {version.major}.{version.minor}.{version.micro} (3.11+ recommended)")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} (3.11+ required)")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print("\n🔍 Checking dependencies...")
    required = [
        'fastapi',
        'uvicorn',
        'openai',
        'pydantic',
        'PyPDF2',
        'PIL',
        'slowapi',
        'dotenv'
    ]
    
    missing = []
    for package in required:
        try:
            if package == 'PIL':
                __import__('PIL')
            elif package == 'dotenv':
                __import__('dotenv')
            else:
                __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (missing)")
            missing.append(package)
    
    if missing:
        print(f"\n   ⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    return True

def check_env_file():
    """Check if .env file exists and has required variables"""
    print("\n🔍 Checking environment configuration...")
    
    if not os.path.exists('.env'):
        print("   ❌ .env file not found")
        print("   Run: cp .env.example .env")
        return False
    
    print("   ✅ .env file exists")
    
    # Check for OpenAI API key
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        openai_key = os.getenv('OPENAI_API_KEY', '')
        if openai_key and not openai_key.startswith('sk-your'):
            print("   ✅ OPENAI_API_KEY is set")
            return True
        else:
            print("   ⚠️  OPENAI_API_KEY not configured properly")
            print("   Edit .env and add your OpenAI API key")
            return False
    except Exception as e:
        print(f"   ⚠️  Could not verify environment: {e}")
        return False

def check_app_structure():
    """Check if app structure is correct"""
    print("\n🔍 Checking project structure...")
    
    required_paths = [
        'app/main.py',
        'app/config.py',
        'app/routers/health.py',
        'app/routers/extract.py',
        'app/routers/analyze.py',
        'app/services/ai_service.py',
        'app/services/pdf_service.py',
        'requirements.txt'
    ]
    
    missing = []
    for path in required_paths:
        if os.path.exists(path):
            print(f"   ✅ {path}")
        else:
            print(f"   ❌ {path} (missing)")
            missing.append(path)
    
    return len(missing) == 0

def test_import():
    """Try importing the main app"""
    print("\n🔍 Testing FastAPI app import...")
    try:
        from app.main import app
        print(f"   ✅ FastAPI app loaded successfully")
        print(f"   ✅ App title: {app.title}")
        print(f"   ✅ Version: {app.version}")
        return True
    except Exception as e:
        print(f"   ❌ Failed to import app: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("IntelliExtract API - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Config", check_env_file),
        ("Project Structure", check_app_structure),
        ("App Import", test_import)
    ]
    
    results = []
    for name, check in checks:
        try:
            result = check()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error during {name} check: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n{passed}/{total} checks passed")
    
    if passed == total:
        print("\n✅ Setup verification complete! You're ready to run the API.")
        print("\nStart the server with:")
        print("  uvicorn app.main:app --reload")
        print("\nOr use the launcher:")
        print("  ./run.sh")
        print("\nAPI Documentation:")
        print("  http://localhost:8000/docs")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
