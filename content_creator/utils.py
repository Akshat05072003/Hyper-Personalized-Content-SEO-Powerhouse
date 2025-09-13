import os
import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any


def validate_content_inputs(
    topic: str,
    content_type: str,
    target_audience: str,
    keywords: str,
    brand_voice: str,
    content_length: str
) -> Dict[str, Any]:
    """Validate and sanitize content creation inputs."""
    validated = {}

    # Validate topic
    topic = topic.strip()
    if not topic:
        raise ValueError("Topic cannot be empty")
    if len(topic) < 5:
        raise ValueError("Topic must be at least 5 characters long")
    validated["topic"] = topic

    # Validate content type
    valid_types = ["blog_post", "video_script", "social_thread", "infographic_script", "newsletter"]
    if content_type not in valid_types:
        raise ValueError(f"Content type must be one of: {', '.join(valid_types)}")
    validated["content_type"] = content_type

    # Validate target audience
    target_audience = target_audience.strip()
    if not target_audience:
        validated["target_audience"] = "general_audience"
    else:
        validated["target_audience"] = target_audience

    # Validate keywords (can be comma-separated)
    keywords = keywords.strip()
    if keywords:
        # Split and clean keywords
        keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
        validated["keywords"] = ', '.join(keyword_list)
    else:
        validated["keywords"] = topic  # Use topic as primary keyword

    # Validate brand voice
    valid_voices = ["professional", "casual", "authoritative", "friendly", "technical", "conversational"]
    if brand_voice not in valid_voices:
        validated["brand_voice"] = "professional"
    else:
        validated["brand_voice"] = brand_voice

    # Validate content length
    valid_lengths = ["short", "medium", "long", "extensive"]
    if content_length not in valid_lengths:
        validated["content_length"] = "medium"
    else:
        validated["content_length"] = content_length

    # Set publication date (today + 1 day for review)
    publication_date = datetime.now() + timedelta(days=1)
    validated["publication_date"] = publication_date.strftime("%Y-%m-%d")
    validated["publication_date_formatted"] = publication_date.strftime("%B %d, %Y")

    # Set creation timestamp
    validated["creation_timestamp"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    return validated


def create_output_directory(base_dir: str = "output") -> str:
    """Create output directory structure."""
    directories = [
        base_dir,
        f"{base_dir}/content",
        f"{base_dir}/research",
        f"{base_dir}/seo",
        f"{base_dir}/social",
        f"{base_dir}/visuals",
        f"{base_dir}/analytics"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    return base_dir


def format_filename(topic: str, content_type: str, timestamp: str) -> str:
    """Create a formatted filename for content files."""
    # Clean topic for filename
    clean_topic = re.sub(r'[^\w\s-]', '', topic)
    clean_topic = re.sub(r'[-\s]+', '-', clean_topic)
    clean_topic = clean_topic.strip('-').lower()[:50]  # Limit length
    
    return f"{timestamp}_{content_type}_{clean_topic}"


def load_brand_guidelines() -> Dict[str, Any]:
    """Load brand guidelines from file or return defaults."""
    try:
        with open("brand_guidelines.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "voice": "professional yet conversational",
            "tone": "helpful and authoritative",
            "style": "clear, concise, and engaging",
            "target_audience": "professionals and enthusiasts",
            "key_messages": ["innovation", "quality", "expertise"],
            "avoid": ["jargon without explanation", "overly promotional language"]
        }


def get_content_length_specs(length: str) -> Dict[str, int]:
    """Get word count specifications for different content lengths."""
    specs = {
        "short": {"min_words": 500, "max_words": 800, "sections": 3},
        "medium": {"min_words": 1000, "max_words": 1500, "sections": 5},
        "long": {"min_words": 1500, "max_words": 2500, "sections": 7},
        "extensive": {"min_words": 2500, "max_words": 4000, "sections": 10}
    }
    return specs.get(length, specs["medium"])


def extract_keywords_from_text(text: str, max_keywords: int = 10) -> List[str]:
    """Extract potential keywords from text (simple implementation)."""
    # Remove common stop words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
        'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
        'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'
    }
    
    # Simple keyword extraction
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    keywords = [word for word in words if word not in stop_words]
    
    # Count frequency
    keyword_counts = {}
    for keyword in keywords:
        keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
    
    # Sort by frequency and return top keywords
    sorted_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
    return [kw[0] for kw in sorted_keywords[:max_keywords]]


def save_content_metadata(filepath: str, metadata: Dict[str, Any]) -> None:
    """Save content metadata to JSON file."""
    metadata_file = filepath.replace('.md', '_metadata.json').replace('.txt', '_metadata.json')
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)


def calculate_readability_score(text: str) -> Dict[str, Any]:
    """Calculate basic readability metrics."""
    sentences = len(re.findall(r'[.!?]+', text))
    words = len(text.split())
    
    if sentences == 0:
        return {"score": 0, "level": "unknown", "avg_words_per_sentence": 0}
    
    avg_words_per_sentence = words / sentences
    
    # Simple readability scoring
    if avg_words_per_sentence <= 15:
        level = "easy"
        score = 90
    elif avg_words_per_sentence <= 20:
        level = "medium"
        score = 75
    elif avg_words_per_sentence <= 25:
        level = "difficult"
        score = 60
    else:
        level = "very_difficult"
        score = 40
    
    return {
        "score": score,
        "level": level,
        "avg_words_per_sentence": round(avg_words_per_sentence, 1),
        "word_count": words,
        "sentence_count": sentences
    }