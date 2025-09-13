import os
import requests
import yaml
import tempfile
import shutil
from pathlib import Path
from crewai import Crew, Agent, Task, LLM
from typing import Dict, Any


class SerperSearch:
    """Minimal replacement for SerperDevTool using Serper API directly."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.endpoint = "https://google.serper.dev/search"

    def search(self, query: str) -> dict:
        headers = {"X-API-KEY": self.api_key, "Content-Type": "application/json"}
        payload = {"q": query, "num": 10}
        resp = requests.post(self.endpoint, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()


class GoogleTrendsAPI:
    """Simple Google Trends integration."""
    
    def __init__(self):
        try:
            from pytrends.request import TrendReq
            self.pytrends = TrendReq(hl='en-US', tz=360)
        except ImportError:
            self.pytrends = None
    
    def get_trending_topics(self, geo='US', category=0) -> list:
        if not self.pytrends:
            return ["AI and Machine Learning", "Sustainable Technology", "Remote Work Tools"]
        
        try:
            trending = self.pytrends.trending_searches(pn='united_states')
            return trending[0].tolist()[:10]
        except:
            return ["AI and Machine Learning", "Sustainable Technology", "Remote Work Tools"]


class ContentCreator:
    def __init__(self):
        # Get API keys
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        openai_api_key = os.getenv("OPENAI_API_KEY")
        serper_api_key = os.getenv("SERPER_API_KEY")

        # Check for required keys
        if not (gemini_api_key or openai_api_key):
            raise ValueError("⚠️ Missing AI API key. Set either GEMINI_API_KEY or OPENAI_API_KEY")
        if not serper_api_key:
            raise ValueError("⚠️ Missing SERPER_API_KEY in environment")

        # Initialize LLM (prefer Gemini, fallback to OpenAI)
        if gemini_api_key:
            self.llm = LLM(
                model="gemini/gemini-1.5-flash",
                api_key=gemini_api_key,
            )
        else:
            self.llm = LLM(
                model="gpt-4o-mini",
                api_key=openai_api_key,
            )

        # Initialize tools
        self.search_tool = SerperSearch(serper_api_key)
        self.trends_api = GoogleTrendsAPI()
        
        # Load agent and task configurations
        self.agents_config = self._load_yaml_config("content_creator/agents.yaml")
        self.tasks_config = self._load_yaml_config("content_creator/tasks.yaml")
        
        # Setup temp directory for database
        self.temp_dir = None

    def _load_yaml_config(self, filepath: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            print(f"⚠️ Warning: {filepath} not found. Using default configuration.")
            return {}

    def _setup_temp_directory(self) -> str:
        """Create a temporary directory for database files."""
        if not self.temp_dir:
            self.temp_dir = tempfile.mkdtemp(prefix="content_creator_")
        return self.temp_dir

    def _cleanup_temp_directory(self):
        """Clean up temporary directory."""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)
            self.temp_dir = None

    def create_agents(self, inputs: Dict[str, Any]) -> Dict[str, Agent]:
        """Create all content creation agents."""
        agents = {}

        # Trend Analyst Agent
        agents["trend_analyst"] = Agent(
            role=self.agents_config.get("trend_analyst_agent", {}).get("role", "Trend Research Specialist"),
            goal=self.agents_config.get("trend_analyst_agent", {}).get("goal", "Identify trending topics and content gaps").format(**inputs),
            backstory=self.agents_config.get("trend_analyst_agent", {}).get("backstory", "Expert in trend analysis and market research"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # SEO Strategist Agent
        agents["seo_strategist"] = Agent(
            role=self.agents_config.get("seo_strategist_agent", {}).get("role", "SEO and Keyword Specialist"),
            goal=self.agents_config.get("seo_strategist_agent", {}).get("goal", "Optimize content for search engines").format(**inputs),
            backstory=self.agents_config.get("seo_strategist_agent", {}).get("backstory", "Expert in SEO and content optimization"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # Lead Researcher Agent
        agents["lead_researcher"] = Agent(
            role=self.agents_config.get("lead_researcher_agent", {}).get("role", "Content Research Specialist"),
            goal=self.agents_config.get("lead_researcher_agent", {}).get("goal", "Conduct comprehensive research on the topic").format(**inputs),
            backstory=self.agents_config.get("lead_researcher_agent", {}).get("backstory", "Expert researcher with access to multiple sources"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # Chief Editor Agent
        agents["chief_editor"] = Agent(
            role=self.agents_config.get("chief_editor_agent", {}).get("role", "Content Structure Architect"),
            goal=self.agents_config.get("chief_editor_agent", {}).get("goal", "Create detailed content outlines").format(**inputs),
            backstory=self.agents_config.get("chief_editor_agent", {}).get("backstory", "Experienced editor and content strategist"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # Content Writer Agent
        agents["content_writer"] = Agent(
            role=self.agents_config.get("content_writer_agent", {}).get("role", "Professional Content Writer"),
            goal=self.agents_config.get("content_writer_agent", {}).get("goal", "Write engaging, high-quality content").format(**inputs),
            backstory=self.agents_config.get("content_writer_agent", {}).get("backstory", "Expert writer with strong storytelling skills"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # SEO Optimizer Agent
        agents["seo_optimizer"] = Agent(
            role=self.agents_config.get("seo_optimizer_agent", {}).get("role", "SEO Content Optimizer"),
            goal=self.agents_config.get("seo_optimizer_agent", {}).get("goal", "Optimize content for search engines").format(**inputs),
            backstory=self.agents_config.get("seo_optimizer_agent", {}).get("backstory", "SEO specialist focused on content optimization"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # Visual Concept Creator Agent
        agents["visual_creator"] = Agent(
            role=self.agents_config.get("visual_concept_creator_agent", {}).get("role", "Visual Content Designer"),
            goal=self.agents_config.get("visual_concept_creator_agent", {}).get("goal", "Create visual concepts and prompts").format(**inputs),
            backstory=self.agents_config.get("visual_concept_creator_agent", {}).get("backstory", "Creative visual designer and AI art specialist"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        # Social Media Copywriter Agent
        agents["social_copywriter"] = Agent(
            role=self.agents_config.get("social_media_copywriter_agent", {}).get("role", "Social Media Content Specialist"),
            goal=self.agents_config.get("social_media_copywriter_agent", {}).get("goal", "Create engaging social media content").format(**inputs),
            backstory=self.agents_config.get("social_media_copywriter_agent", {}).get("backstory", "Social media expert and copywriter"),
            allow_delegation=False,
            llm=self.llm,
            verbose=True
        )

        return agents

    def create_tasks(self, agents: Dict[str, Agent], inputs: Dict[str, Any]) -> list:
        """Create all content creation tasks."""
        tasks = []

        # Trend Analysis Task
        tasks.append(Task(
            description=self.tasks_config.get("trend_analysis_task", {}).get("description", "Analyze trending topics").format(**inputs),
            agent=agents["trend_analyst"],
            expected_output=self.tasks_config.get("trend_analysis_task", {}).get("expected_output", "Trend analysis report"),
        ))

        # SEO Strategy Task
        tasks.append(Task(
            description=self.tasks_config.get("seo_strategy_task", {}).get("description", "Develop SEO strategy").format(**inputs),
            agent=agents["seo_strategist"],
            expected_output=self.tasks_config.get("seo_strategy_task", {}).get("expected_output", "SEO strategy document"),
        ))

        # Research Task
        tasks.append(Task(
            description=self.tasks_config.get("research_task", {}).get("description", "Conduct comprehensive research").format(**inputs),
            agent=agents["lead_researcher"],
            expected_output=self.tasks_config.get("research_task", {}).get("expected_output", "Research report"),
        ))

        # Content Outline Task
        tasks.append(Task(
            description=self.tasks_config.get("content_outline_task", {}).get("description", "Create content outline").format(**inputs),
            agent=agents["chief_editor"],
            expected_output=self.tasks_config.get("content_outline_task", {}).get("expected_output", "Detailed content outline"),
        ))

        # Content Writing Task
        tasks.append(Task(
            description=self.tasks_config.get("content_writing_task", {}).get("description", "Write the content").format(**inputs),
            agent=agents["content_writer"],
            expected_output=self.tasks_config.get("content_writing_task", {}).get("expected_output", "Complete written content"),
        ))

        # SEO Optimization Task
        tasks.append(Task(
            description=self.tasks_config.get("seo_optimization_task", {}).get("description", "Optimize content for SEO").format(**inputs),
            agent=agents["seo_optimizer"],
            expected_output=self.tasks_config.get("seo_optimization_task", {}).get("expected_output", "SEO-optimized content"),
        ))

        # Visual Concepts Task
        tasks.append(Task(
            description=self.tasks_config.get("visual_concepts_task", {}).get("description", "Create visual concepts").format(**inputs),
            agent=agents["visual_creator"],
            expected_output=self.tasks_config.get("visual_concepts_task", {}).get("expected_output", "Visual concept prompts"),
        ))

        # Social Media Content Task
        tasks.append(Task(
            description=self.tasks_config.get("social_media_task", {}).get("description", "Create social media content").format(**inputs),
            agent=agents["social_copywriter"],
            expected_output=self.tasks_config.get("social_media_task", {}).get("expected_output", "Social media posts"),
        ))

        return tasks

    def crew(self, inputs: Dict[str, Any]) -> Crew:
        """Build and return the content creation Crew with memory."""
        agents = self.create_agents(inputs)
        tasks = self.create_tasks(agents, inputs)

        try:
            # Try with memory first
            temp_dir = self._setup_temp_directory()
            return Crew(
                agents=list(agents.values()),
                tasks=tasks,
                verbose=True,
                memory=True,
                embedder={
                    "provider": "google",
                    "config": {
                        "model": "models/embedding-001",
                        "api_key": os.getenv("GEMINI_API_KEY")
                    }
                } if os.getenv("GEMINI_API_KEY") else None,
                # Use temp directory for database
                output_log_file=os.path.join(temp_dir, "crew.log")
            )
        except Exception as e:
            print(f"⚠️ Warning: Could not initialize crew with memory: {e}")
            return self.crew_without_memory(inputs)

    def crew_without_memory(self, inputs: Dict[str, Any]) -> Crew:
        """Build and return the content creation Crew without memory (fallback)."""
        agents = self.create_agents(inputs)
        tasks = self.create_tasks(agents, inputs)

        return Crew(
            agents=list(agents.values()),
            tasks=tasks,
            verbose=True,
            memory=False,  # Disable memory to avoid database issues
            # No embedder to avoid database dependencies
        )

    def __del__(self):
        """Cleanup when object is destroyed."""
        self._cleanup_temp_directory()