import os
import sys
import shutil
import tempfile
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import track
import sqlite3

console = Console()

def check_file_permissions():
    """Check and fix file permissions issues."""
    console.print("\n[blue]🔍 Checking file permissions...[/blue]")
    
    issues = []
    fixes_applied = []
    
    # Check if we can create temp files
    try:
        with tempfile.NamedTemporaryFile(delete=True) as tmp:
            tmp.write(b"test")
        console.print("   ✅ Temporary file creation: OK")
    except Exception as e:
        issues.append(f"Cannot create temporary files: {e}")
    
    # Check output directory permissions
    output_dir = Path("output")
    if output_dir.exists():
        if not os.access(output_dir, os.W_OK):
            issues.append("Output directory not writable")
            try:
                output_dir.chmod(0o755)
                fixes_applied.append("Fixed output directory permissions")
            except Exception as e:
                issues.append(f"Cannot fix output directory permissions: {e}")
        else:
            console.print("   ✅ Output directory permissions: OK")
    
    # Check current directory permissions
    current_dir = Path(".")
    if not os.access(current_dir, os.W_OK):
        issues.append("Current directory not writable")
    else:
        console.print("   ✅ Current directory permissions: OK")
    
    return issues, fixes_applied


def clean_database_files():
    """Clean up any corrupted database files."""
    console.print("\n[blue]🗄️ Cleaning database files...[/blue]")
    
    patterns_to_clean = [
        "*.db",
        "*.sqlite",
        "*.sqlite3",
        ".crewai/**",
        "**/.crewai/**",
        "**/database.db",
        "**/crew_memory.db"
    ]
    
    cleaned_files = []
    
    for pattern in patterns_to_clean:
        for file_path in Path(".").rglob(pattern.replace("**/", "")):
            if file_path.is_file():
                try:
                    file_path.unlink()
                    cleaned_files.append(str(file_path))
                except Exception as e:
                    console.print(f"   ⚠️ Could not delete {file_path}: {e}")
    
    # Clean up hidden CrewAI directories
    for crewai_dir in Path(".").rglob(".crewai"):
        if crewai_dir.is_dir():
            try:
                shutil.rmtree(crewai_dir)
                cleaned_files.append(str(crewai_dir))
            except Exception as e:
                console.print(f"   ⚠️ Could not delete {crewai_dir}: {e}")
    
    if cleaned_files:
        console.print(f"   🧹 Cleaned {len(cleaned_files)} database files/directories")
        for file in cleaned_files[:5]:  # Show first 5
            console.print(f"      • {file}")
        if len(cleaned_files) > 5:
            console.print(f"      ... and {len(cleaned_files) - 5} more")
    else:
        console.print("   ✅ No database files to clean")
    
    return cleaned_files


def check_environment_variables():
    """Check environment variables and configuration."""
    console.print("\n[blue]🔐 Checking environment variables...[/blue]")
    
    load_dotenv()
    
    required_vars = ["SERPER_API_KEY"]
    ai_vars = ["GEMINI_API_KEY", "OPENAI_API_KEY"]
    
    issues = []
    
    # Check required variables
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            issues.append(f"Missing required variable: {var}")
        elif len(value) < 10:  # Basic sanity check
            issues.append(f"Variable {var} seems too short (possible invalid key)")
        else:
            console.print(f"   ✅ {var}: Configured")
    
    # Check AI variables (at least one needed)
    ai_configured = []
    for var in ai_vars:
        value = os.getenv(var)
        if value and len(value) > 10:
            ai_configured.append(var)
            console.print(f"   ✅ {var}: Configured")
    
    if not ai_configured:
        issues.append("No AI API keys configured (need GEMINI_API_KEY or OPENAI_API_KEY)")
    
    # Check .env file exists
    if not Path(".env").exists():
        issues.append(".env file not found")
    
    return issues


def test_api_connections():
    """Test API connections."""
    console.print("\n[blue]🌐 Testing API connections...[/blue]")
    
    load_dotenv()
    issues = []
    
    # Test Serper API
    serper_key = os.getenv("SERPER_API_KEY")
    if serper_key:
        try:
            import requests
            headers = {"X-API-KEY": serper_key, "Content-Type": "application/json"}
            payload = {"q": "test", "num": 1}
            response = requests.post("https://google.serper.dev/search", headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                console.print("   ✅ Serper API: Connection OK")
            else:
                issues.append(f"Serper API returned status {response.status_code}")
        except Exception as e:
            issues.append(f"Serper API connection failed: {e}")
    else:
        issues.append("Serper API key not configured")
    
    # Test AI APIs
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        console.print("   ✅ Gemini API: Key configured (connection test requires actual usage)")
    
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        console.print("   ✅ OpenAI API: Key configured (connection test requires actual usage)")
    
    return issues


def fix_file_naming_issues():
    """Fix file naming issues that might cause database problems."""
    console.print("\n[blue]📁 Fixing file naming issues...[/blue]")
    
    fixes_applied = []
    
    # Check for files with very long names
    for file_path in Path(".").rglob("*"):
        if file_path.is_file() and len(file_path.name) > 200:
            try:
                # Truncate filename
                stem = file_path.stem[:100]
                suffix = file_path.suffix
                new_name = f"{stem}_truncated{suffix}"
                new_path = file_path.parent / new_name
                file_path.rename(new_path)
                fixes_applied.append(f"Truncated: {file_path.name} -> {new_name}")
            except Exception as e:
                console.print(f"   ⚠️ Could not rename {file_path}: {e}")
    
    if fixes_applied:
        console.print(f"   🔧 Fixed {len(fixes_applied)} file naming issues")
    else:
        console.print("   ✅ No file naming issues found")
    
    return fixes_applied


def create_safe_temp_directory():
    """Create a safe temporary directory for the application."""
    console.print("\n[blue]📂 Setting up safe temporary directory...[/blue]")
    
    try:
        # Create a temp directory in the project
        temp_dir = Path("temp_workspace")
        temp_dir.mkdir(exist_ok=True)
        
        # Test write access
        test_file = temp_dir / "test.txt"
        test_file.write_text("test")
        test_file.unlink()
        
        console.print(f"   ✅ Safe temp directory created: {temp_dir}")
        return temp_dir
    except Exception as e:
        console.print(f"   ❌ Could not create safe temp directory: {e}")
        return None


def check_python_packages():
    """Check if required Python packages are properly installed."""
    console.print("\n[blue]📦 Checking Python packages...[/blue]")
    
    required_packages = [
        "crewai",
        "langchain", 
        "python-dotenv",
        "requests",
        "pyyaml",
        "rich"
    ]
    
    issues = []
    
    for package in track(required_packages, description="Checking packages..."):
        try:
            __import__(package.replace("-", "_"))
            console.print(f"   ✅ {package}: Installed")
        except ImportError:
            issues.append(f"Package not installed: {package}")
            console.print(f"   ❌ {package}: Not installed")
    
    return issues


def run_minimal_test():
    """Run a minimal test to check basic functionality."""
    console.print("\n[blue]🧪 Running minimal functionality test...[/blue]")
    
    try:
        # Test basic imports
        from content_creator.crew import ContentCreator
        from content_creator.utils import validate_content_inputs
        console.print("   ✅ Imports: OK")
        
        # Test input validation
        test_inputs = {
            "topic": "Test Topic",
            "content_type": "blog_post",
            "target_audience": "test audience",
            "keywords": "test keywords",
            "brand_voice": "professional",
            "content_length": "medium"
        }
        
        validated = validate_content_inputs(**test_inputs)
        console.print("   ✅ Input validation: OK")
        
        # Test ContentCreator initialization (without actually running)
        try:
            creator = ContentCreator()
            console.print("   ✅ ContentCreator initialization: OK")
        except ValueError as e:
            if "API key" in str(e):
                console.print("   ⚠️ ContentCreator: API keys needed (expected)")
            else:
                raise e
        
        return True
        
    except Exception as e:
        console.print(f"   ❌ Minimal test failed: {e}")
        return False


def display_diagnosis_results(all_issues, all_fixes):
    """Display diagnosis results in a nice table."""
    if all_issues:
        console.print("\n[red]❌ Issues Found:[/red]")
        for i, issue in enumerate(all_issues, 1):
            console.print(f"   {i}. {issue}")
    else:
        console.print("\n[green]✅ No issues found![/green]")
    
    if all_fixes:
        console.print("\n[green]🔧 Fixes Applied:[/green]")
        for i, fix in enumerate(all_fixes, 1):
            console.print(f"   {i}. {fix}")
    
    # Show recommendations
    console.print("\n[cyan]📋 Recommendations:[/cyan]")
    if "API key" in " ".join(all_issues):
        console.print("   • Configure your API keys in the .env file")
    if "database" in " ".join(all_issues):
        console.print("   • Run this script to clean database files")
    if "permission" in " ".join(all_issues):
        console.print("   • Check folder permissions and run as appropriate user")
    
    console.print("   • Try running 'python main.py' again")
    console.print("   • If issues persist, try the setup script: 'python setup.py'")


def main():
    """Main troubleshooting function."""
    welcome_text = """
[bold red]🔧 Content SEO Powerhouse Troubleshooter[/bold red]

This script will diagnose and fix common issues with your content creation system.
    """
    console.print(Panel(welcome_text, title="Troubleshooter", border_style="red"))
    
    all_issues = []
    all_fixes = []
    
    # Run all diagnostic checks
    issues, fixes = check_file_permissions()
    all_issues.extend(issues)
    all_fixes.extend(fixes)
    
    cleaned_files = clean_database_files()
    if cleaned_files:
        all_fixes.extend([f"Cleaned {len(cleaned_files)} database files"])
    
    issues = check_environment_variables()
    all_issues.extend(issues)
    
    issues = test_api_connections()
    all_issues.extend(issues)
    
    fixes = fix_file_naming_issues()
    all_fixes.extend(fixes)
    
    temp_dir = create_safe_temp_directory()
    if temp_dir:
        all_fixes.append("Created safe temporary directory")
    
    issues = check_python_packages()
    all_issues.extend(issues)
    
    # Run minimal test
    test_passed = run_minimal_test()
    if not test_passed:
        all_issues.append("Minimal functionality test failed")
    
    # Display results
    display_diagnosis_results(all_issues, all_fixes)
    
    # Final status
    if not all_issues:
        console.print("\n[bold green]🎉 System appears to be working correctly![/bold green]")
        console.print("You should be able to run 'python main.py' successfully now.")
    else:
        console.print(f"\n[bold yellow]⚠️ Found {len(all_issues)} issues that need attention.[/bold yellow]")
        console.print("Please address the issues above and run this script again.")


if __name__ == "__main__":
    main()