import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import print as rprint

# Load environment variables
load_dotenv()

# Import our custom modules
try:
    from content_creator.crew import ContentCreator
    from content_creator.utils import (
        validate_content_inputs,
        create_output_directory,
        format_filename,
        load_brand_guidelines,
        get_content_length_specs,
        save_content_metadata,
        calculate_readability_score
    )
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure all required packages are installed: pip install -r requirements.txt")
    sys.exit(1)

console = Console()


def display_welcome():
    """Display welcome message and system info."""
    welcome_text = """
[bold blue]🚀 Hyper-Personalized Content & SEO Powerhouse[/bold blue]

[green]AI-Powered Content Creation System[/green]
• Trend Analysis & Research
• SEO-Optimized Content Writing  
• Visual Concept Generation
• Social Media Content Creation
• Automated Publishing Pipeline
    """
    
    console.print(Panel(welcome_text, title="Welcome", border_style="blue"))


def check_environment():
    """Check if required environment variables are set."""
    required_vars = ["SERPER_API_KEY"]
    ai_vars = ["GEMINI_API_KEY", "OPENAI_API_KEY"]
    
    missing_required = [var for var in required_vars if not os.getenv(var)]
    missing_ai = all(not os.getenv(var) for var in ai_vars)
    
    if missing_required or missing_ai:
        console.print("\n[red]❌ Missing Required Environment Variables:[/red]")
        
        if missing_required:
            for var in missing_required:
                console.print(f"   • {var}")
        
        if missing_ai:
            console.print(f"   • At least one AI API key: {' or '.join(ai_vars)}")
        
        console.print("\n[yellow]Please update your .env file with the required API keys.[/yellow]")
        return False
    
    # Display configured services
    services = []
    if os.getenv("GEMINI_API_KEY"):
        services.append("✅ Gemini AI")
    if os.getenv("OPENAI_API_KEY"):
        services.append("✅ OpenAI")
    if os.getenv("SERPER_API_KEY"):
        services.append("✅ Serper Search")
    
    console.print(f"\n[green]Configured Services:[/green] {' | '.join(services)}")
    return True


def get_content_inputs():
    """Collect content creation inputs from user."""
    console.print("\n[bold cyan]📝 Content Creation Setup[/bold cyan]")
    
    # Topic input
    topic = Prompt.ask(
        "[yellow]What topic would you like to create content about?[/yellow]",
        default="AI and Machine Learning Trends"
    )
    
    # Content type selection
    content_types = {
        "1": "blog_post",
        "2": "video_script", 
        "3": "social_thread",
        "4": "infographic_script",
        "5": "newsletter"
    }
    
    console.print("\n[cyan]Content Types:[/cyan]")
    for key, value in content_types.items():
        console.print(f"  {key}. {value.replace('_', ' ').title()}")
    
    content_type_choice = Prompt.ask(
        "Choose content type",
        choices=list(content_types.keys()),
        default="1"
    )
    content_type = content_types[content_type_choice]
    
    # Target audience
    target_audience = Prompt.ask(
        "[yellow]Who is your target audience?[/yellow]",
        default="tech professionals and marketers"
    )
    
    # Keywords
    keywords = Prompt.ask(
        "[yellow]Enter target keywords (comma-separated)[/yellow]",
        default=topic
    )
    
    # Brand voice selection
    brand_voices = ["professional", "casual", "authoritative", "friendly", "technical", "conversational"]
    console.print(f"\n[cyan]Brand Voice Options:[/cyan] {', '.join(brand_voices)}")
    brand_voice = Prompt.ask(
        "Choose brand voice",
        choices=brand_voices,
        default="professional"
    )
    
    # Content length
    length_options = ["short", "medium", "long", "extensive"]
    console.print(f"\n[cyan]Content Length Options:[/cyan]")
    specs = {opt: get_content_length_specs(opt) for opt in length_options}
    for opt in length_options:
        spec = specs[opt]
        console.print(f"  • {opt.title()}: {spec['min_words']}-{spec['max_words']} words, {spec['sections']} sections")
    
    content_length = Prompt.ask(
        "Choose content length",
        choices=length_options,
        default="medium"
    )
    
    return {
        "topic": topic,
        "content_type": content_type,
        "target_audience": target_audience,
        "keywords": keywords,
        "brand_voice": brand_voice,
        "content_length": content_length
    }


def display_progress_summary(inputs):
    """Display a summary of the content creation job."""
    table = Table(title="Content Creation Job Summary", border_style="green")
    table.add_column("Parameter", style="cyan", no_wrap=True)
    table.add_column("Value", style="white")
    
    table.add_row("Topic", inputs["topic"])
    table.add_row("Content Type", inputs["content_type"].replace("_", " ").title())
    table.add_row("Target Audience", inputs["target_audience"])
    table.add_row("Keywords", inputs["keywords"])
    table.add_row("Brand Voice", inputs["brand_voice"].title())
    table.add_row("Length", inputs["content_length"].title())
    table.add_row("Publication Date", inputs["publication_date_formatted"])
    
    console.print(table)


def save_results(result, inputs, output_dir):
    """Save the crew results to files."""
    timestamp = inputs["creation_timestamp"]
    base_filename = format_filename(inputs["topic"], inputs["content_type"], timestamp)
    
    # Save main content
    content_file = os.path.join(output_dir, "content", f"{base_filename}_final.md")
    with open(content_file, 'w', encoding='utf-8') as f:
        f.write(f"# {inputs['topic']}\n\n")
        f.write(f"**Content Type:** {inputs['content_type'].replace('_', ' ').title()}\n")
        f.write(f"**Target Audience:** {inputs['target_audience']}\n")
        f.write(f"**Keywords:** {inputs['keywords']}\n")
        f.write(f"**Brand Voice:** {inputs['brand_voice']}\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        f.write(str(result))
    
    # Calculate and save metadata
    content_text = str(result)
    readability = calculate_readability_score(content_text)
    
    metadata = {
        **inputs,
        "output_file": content_file,
        "generation_timestamp": datetime.now().isoformat(),
        "readability": readability,
        "word_count": readability["word_count"],
        "estimated_read_time": max(1, readability["word_count"] // 200)  # 200 words per minute
    }
    
    save_content_metadata(content_file, metadata)
    
    return content_file, metadata


def main():
    """Main execution function."""
    try:
        # Display welcome message
        display_welcome()
        
        # Check environment setup
        if not check_environment():
            return
        
        # Create output directories
        output_dir = create_output_directory()
        console.print(f"\n[green]📁 Output directory created: {output_dir}[/green]")
        
        # Get user inputs
        raw_inputs = get_content_inputs()
        
        # Validate inputs
        try:
            inputs = validate_content_inputs(**raw_inputs)
        except ValueError as e:
            console.print(f"\n[red]❌ Input Validation Error: {e}[/red]")
            return
        
        # Display summary
        display_progress_summary(inputs)
        
        # Confirm execution
        if not Confirm.ask("\n[yellow]Proceed with content creation?[/yellow]", default=True):
            console.print("[yellow]Content creation cancelled.[/yellow]")
            return
        
        # Initialize content creator
        console.print("\n[blue]🤖 Initializing AI Content Creation System...[/blue]")
        try:
            creator = ContentCreator()
        except ValueError as e:
            console.print(f"[red]❌ {e}[/red]")
            return
        
        # Create and run crew
        console.print("[blue]🚀 Starting content creation process...[/blue]")
        console.print("[dim]This may take several minutes depending on content length and complexity.[/dim]\n")
        
        try:
            crew = creator.crew(inputs)
            result = crew.kickoff(inputs=inputs)
        except Exception as crew_error:
            if "database" in str(crew_error).lower():
                console.print("[yellow]⚠️ Database issue detected. Retrying without memory...[/yellow]")
                # Retry without memory
                crew = creator.crew_without_memory(inputs)
                result = crew.kickoff(inputs=inputs)
            else:
                raise crew_error
        
        # Save results
        content_file, metadata = save_results(result, inputs, output_dir)
        
        # Display success message
        console.print("\n[green]✅ Content Creation Complete![/green]")
        console.print(f"[green]📄 Content saved to: {content_file}[/green]")
        console.print(f"[green]📊 Word count: {metadata['word_count']} words[/green]")
        console.print(f"[green]⏱️  Estimated read time: {metadata['estimated_read_time']} minutes[/green]")
        console.print(f"[green]📈 Readability score: {metadata['readability']['score']}/100 ({metadata['readability']['level']})[/green]")
        
        # Display file structure
        console.print(f"\n[cyan]📁 Generated files in {output_dir}/:[/cyan]")
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                if inputs["creation_timestamp"] in file:
                    rel_path = os.path.relpath(os.path.join(root, file), output_dir)
                    console.print(f"   • {rel_path}")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️  Process interrupted by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]❌ Unexpected error: {e}[/red]")
        console.print("[dim]Check your API keys and internet connection.[/dim]")


if __name__ == "__main__":
    main()