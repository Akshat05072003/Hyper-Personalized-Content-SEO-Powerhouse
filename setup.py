import os
import sys
import subprocess
import json
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import print as rprint

console = Console()


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        console.print("[red]❌ Python 3.8+ is required. Current version:", sys.version_info[0:2])
        return False
    console.print(f"[green]✅ Python {sys.version_info[0]}.{sys.version_info[1]} detected")
    return True


def create_project_structure():
    """Create the project directory structure."""
    directories = [
        "content_creator",
        "output",
        "output/content",
        "output/research", 
        "output/seo",
        "output/social",
        "output/visuals",
        "output/analytics"
    ]
    
    console.print("\n[blue]📁 Creating project structure...[/blue]")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        console.print(f"   • Created: {directory}/")
    
    console.print("[green]✅ Project structure created successfully![/green]")


def install_requirements():
    """Install required packages."""
    if not Path("requirements.txt").exists():
        console.print("[red]❌ requirements.txt not found![/red]")
        return False
    
    if Confirm.ask("\n[yellow]Install required packages?[/yellow]", default=True):
        console.print("\n[blue]📦 Installing packages...[/blue]")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            console.print("[green]✅ Packages installed successfully![/green]")
            return True
        except subprocess.CalledProcessError:
            console.print("[red]❌ Failed to install packages. Please run: pip install -r requirements.txt[/red]")
            return False
    return True


def setup_environment_file():
    """Set up the .env file with user inputs."""
    console.print("\n[blue]🔐 Setting up environment variables...[/blue]")
    
    env_vars = {}
    
    # AI API Keys
    console.print("\n[cyan]AI API Keys (you need at least one):[/cyan]")
    
    gemini_key = Prompt.ask(
        "Enter your Gemini API key (recommended)",
        default="",
        password=True
    )
    if gemini_key:
        env_vars["GEMINI_API_KEY"] = gemini_key
    
    openai_key = Prompt.ask(
        "Enter your OpenAI API key (alternative to Gemini)", 
        default="",
        password=True
    )
    if openai_key:
        env_vars["OPENAI_API_KEY"] = openai_key
    
    if not gemini_key and not openai_key:
        console.print("[red]❌ You must provide at least one AI API key![/red]")
        return False
    
    # Required APIs
    console.print("\n[cyan]Required APIs:[/cyan]")
    serper_key = Prompt.ask(
        "Enter your Serper API key (for search)", 
        password=True
    )
    env_vars["SERPER_API_KEY"] = serper_key
    
    # Optional APIs
    console.print("\n[cyan]Optional APIs (press Enter to skip):[/cyan]")
    
    optional_apis = [
        ("GOOGLE_TRENDS_API_KEY", "Google Trends API key"),
        ("TWITTER_API_KEY", "Twitter API key"),
        ("TWITTER_API_SECRET", "Twitter API secret"),
        ("TWITTER_ACCESS_TOKEN", "Twitter access token"),
        ("TWITTER_ACCESS_TOKEN_SECRET", "Twitter access token secret"),
        ("BUFFER_ACCESS_TOKEN", "Buffer access token")
    ]
    
    for var_name, description in optional_apis:
        value = Prompt.ask(f"Enter your {description}", default="", password=True)
        if value:
            env_vars[var_name] = value
    
    # Brand settings
    console.print("\n[cyan]Brand Settings:[/cyan]")
    brand_voice = Prompt.ask(
        "Default brand voice",
        choices=["professional", "casual", "authoritative", "friendly", "technical", "conversational"],
        default="professional"
    )
    env_vars["BRAND_VOICE"] = brand_voice
    
    target_audience = Prompt.ask(
        "Default target audience",
        default="tech_professionals_and_marketers"
    )
    env_vars["TARGET_AUDIENCE"] = target_audience
    
    # Write .env file
    with open(".env", "w") as f:
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")
    
    console.print("[green]✅ Environment file created successfully![/green]")
    return True


def create_init_files():
    """Create __init__.py files for Python packages."""
    init_files = [
        "content_creator/__init__.py"
    ]
    
    for init_file in init_files:
        Path(init_file).touch(exist_ok=True)
    
    console.print("[green]✅ Package initialization files created![/green]")


def validate_setup():
    """Validate the setup by testing imports."""
    console.print("\n[blue]🧪 Validating setup...[/blue]")
    
    try:
        # Test imports
        import crewai
        import yaml
        from dotenv import load_dotenv
        console.print("[green]   ✅ Core dependencies imported successfully[/green]")
        
        # Test environment
        load_dotenv()
        if os.getenv("SERPER_API_KEY"):
            console.print("[green]   ✅ Environment variables loaded[/green]")
        else:
            console.print("[yellow]   ⚠️  Environment variables may not be configured properly[/yellow]")
        
        # Test file structure
        required_files = [
            "main.py",
            "content_creator/crew.py",
            "content_creator/utils.py",
            "content_creator/agents.yaml",
            "content_creator/tasks.yaml"
        ]
        
        missing_files = [f for f in required_files if not Path(f).exists()]
        if missing_files:
            console.print(f"[red]   ❌ Missing files: {', '.join(missing_files)}[/red]")
            return False
        else:
            console.print("[green]   ✅ All required files present[/green]")
        
        console.print("\n[green]🎉 Setup validation successful![/green]")
        return True
        
    except ImportError as e:
        console.print(f"[red]   ❌ Import error: {e}[/red]")
        console.print("[yellow]   Try running: pip install -r requirements.txt[/yellow]")
        return False
    except Exception as e:
        console.print(f"[red]   ❌ Validation error: {e}[/red]")
        return False


def display_next_steps():
    """Display next steps for the user."""
    steps = [
        "Run 'python main.py' to start creating content",
        "Customize brand_guidelines.json for your brand voice",
        "Modify content_creator/agents.yaml to adjust AI agent behaviors",
        "Edit content_creator/tasks.yaml to customize workflows",
        "Check the output/ directory for generated content"
    ]
    
    console.print("\n[bold green]🚀 Setup Complete! Next Steps:[/bold green]")
    for i, step in enumerate(steps, 1):
        console.print(f"   {i}. {step}")
    
    console.print(f"\n[cyan]📚 For detailed documentation, see README.md[/cyan]")
    console.print(f"[cyan]🆘 For support, visit the project repository[/cyan]")


def main():
    """Main setup function."""
    # Display welcome
    welcome_text = """
[bold blue]🚀 Content SEO Powerhouse Setup[/bold blue]

This script will help you set up your AI-powered content creation system.
We'll create the project structure, install dependencies, and configure your API keys.
    """
    console.print(Panel(welcome_text, title="Welcome", border_style="blue"))
    
    # Check Python version
    if not check_python_version():
        return
    
    # Create project structure
    create_project_structure()
    
    # Install requirements
    if not install_requirements():
        return
    
    # Setup environment
    if not setup_environment_file():
        return
    
    # Create init files
    create_init_files()
    
    # Validate setup
    if not validate_setup():
        console.print("\n[red]❌ Setup validation failed. Please check the errors above.[/red]")
        return
    
    # Display next steps
    display_next_steps()
    
    # Final confirmation
    if Confirm.ask("\n[yellow]Would you like to run a test content creation now?[/yellow]", default=False):
        console.print("\n[blue]🎬 Starting test run...[/blue]")
        try:
            subprocess.check_call([sys.executable, "main.py"])
        except subprocess.CalledProcessError:
            console.print("[red]❌ Test run failed. Please check your configuration.[/red]")
        except KeyboardInterrupt:
            console.print("\n[yellow]Test run cancelled by user.[/yellow]")


if __name__ == "__main__":
    main()