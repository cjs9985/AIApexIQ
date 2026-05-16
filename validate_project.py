#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIApexIQ Project Validation Script

This script validates that all project components are properly configured
and ready for use.
"""

import sys
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def check_file_exists(filepath: Path, description: str) -> bool:
    """Check if a file exists."""
    if filepath.exists():
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description}: {filepath} (NOT FOUND)")
        return False


def check_directory_exists(dirpath: Path, description: str) -> bool:
    """Check if a directory exists."""
    if dirpath.exists() and dirpath.is_dir():
        print(f"✓ {description}: {dirpath}")
        return True
    else:
        print(f"✗ {description}: {dirpath} (NOT FOUND)")
        return False


def validate_project_structure() -> bool:
    """Validate project directory structure."""
    print("\n=== Project Structure ===")
    project_root = Path(__file__).parent
    
    checks = [
        (project_root / "README.md", "README file"),
        (project_root / "requirements.txt", "Requirements file"),
        (project_root / ".gitignore", "Git ignore file"),
        (project_root / ".env.example", "Environment example file"),
        (project_root / "backend", "Backend directory"),
        (project_root / "frontend", "Frontend directory"),
        (project_root / "tests", "Tests directory"),
        (project_root / "docs", "Documentation directory"),
        (project_root / "sample_data", "Sample data directory"),
    ]
    
    results = []
    for path, desc in checks:
        if path.is_dir():
            results.append(check_directory_exists(path, desc))
        else:
            results.append(check_file_exists(path, desc))
    
    return all(results)


def validate_backend_files() -> bool:
    """Validate backend Python files."""
    print("\n=== Backend Files ===")
    backend_dir = Path(__file__).parent / "backend"
    
    files = [
        "__init__.py",
        "api.py",
        "telemetry_parser.py",
        "analysis_service.py",
        "insight_engine.py",
        "fuel_strategy.py",
    ]
    
    results = []
    for filename in files:
        filepath = backend_dir / filename
        results.append(check_file_exists(filepath, f"Backend module: {filename}"))
    
    return all(results)


def validate_frontend_files() -> bool:
    """Validate frontend files."""
    print("\n=== Frontend Files ===")
    frontend_dir = Path(__file__).parent / "frontend"
    
    files = [
        "index.html",
        "app.js",
        "styles.css",
    ]
    
    results = []
    for filename in files:
        filepath = frontend_dir / filename
        results.append(check_file_exists(filepath, f"Frontend file: {filename}"))
    
    return all(results)


def validate_test_files() -> bool:
    """Validate test files."""
    print("\n=== Test Files ===")
    tests_dir = Path(__file__).parent / "tests"
    
    files = [
        "test_telemetry_parser.py",
        "test_analysis_service.py",
        "test_insight_engine.py",
        "test_fuel_strategy.py",
        "test_api.py",
    ]
    
    results = []
    for filename in files:
        filepath = tests_dir / filename
        results.append(check_file_exists(filepath, f"Test file: {filename}"))
    
    return all(results)


def validate_documentation() -> bool:
    """Validate documentation files."""
    print("\n=== Documentation ===")
    docs_dir = Path(__file__).parent / "docs"
    
    files = [
        "api.md",
        "telemetry-data-format.md",
        "deployment.md",
        "user-guide.md",
    ]
    
    results = []
    for filename in files:
        filepath = docs_dir / filename
        results.append(check_file_exists(filepath, f"Documentation: {filename}"))
    
    return all(results)


def validate_sample_data() -> bool:
    """Validate sample data files."""
    print("\n=== Sample Data ===")
    sample_dir = Path(__file__).parent / "sample_data"
    
    filepath = sample_dir / "sample_telemetry.csv"
    return check_file_exists(filepath, "Sample telemetry file")


def check_python_imports() -> bool:
    """Check if required Python packages can be imported."""
    print("\n=== Python Dependencies ===")
    
    packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pytest", "pytest"),
    ]
    
    results = []
    for package, name in packages:
        try:
            __import__(package)
            print(f"✓ {name} is installed")
            results.append(True)
        except ImportError:
            print(f"✗ {name} is NOT installed")
            results.append(False)
    
    return all(results)


def main() -> int:
    """Run all validation checks."""
    print("=" * 60)
    print("AIApexIQ Project Validation")
    print("=" * 60)
    
    checks = [
        ("Project Structure", validate_project_structure),
        ("Backend Files", validate_backend_files),
        ("Frontend Files", validate_frontend_files),
        ("Test Files", validate_test_files),
        ("Documentation", validate_documentation),
        ("Sample Data", validate_sample_data),
        ("Python Dependencies", check_python_imports),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n✗ Error checking {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    for name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL CHECKS PASSED - Project is ready!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run tests: pytest tests/ -v")
        print("3. Start server: uvicorn backend.api:app --reload")
        print("4. Open browser: http://127.0.0.1:8000")
        return 0
    else:
        print("✗ SOME CHECKS FAILED - Please review errors above")
        return 1


if __name__ == "__main__":
    sys.exit(main())

# Made with Bob
