import httpx
from langchain_core.tools import InjectedToolArg, tool
from markdownify import markdownify
from tavily import TavilyClient
from typing import List
from typing_extensions import Annotated, Literal

tavily_client = TavilyClient()

def fetch_webpage_content(url: str, timeout: float = 10.0) -> str:
    """Fetch and convert webpage content to markdown.

    Args:
        url: URL to fetch
        timeout: Request timeout in seconds

    Returns:
        Webpage content as markdown
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = httpx.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return markdownify(response.text)
    except Exception as e:
        return f"Error fetching content from {url}: {str(e)}"
    

# Difine search tool to get the trending social media post on given topic


@tool(parse_docstring=True)
def search_trending_social_posts(
    topic: str, max_results: int = 5
) -> List[dict]:
    """Search the web for trending social media posts on a given topic.

    Args:
        topic: The topic or keyword to search for.
        max_results: Maximum number of results to return.

    Returns:
        A list of dictionaries containing title, url, and snippet for each hit.
    """
    query = f"trending social media posts about {topic}"
    search_data = tavily_client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False,
    )

    results = []
    for item in search_data.get("results", []):
        results.append(
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "snippet": item.get("content"),
            }
        )

    return results


@tool(parse_docstring=True)
def generate_social_post_samples(
    topic: str,
    tone: Literal["informative", "casual", "persuasive", "humorous"] = "informative",
    platform: Literal["twitter", "linkedin", "facebook", "instagram"] = "twitter",
    count: int = 3,
) -> List[str]:
    """Generate sample social media posts for a topic.

    Args:
        topic: The subject to post about.
        tone: Voice of the post.
        platform: Target platform to shape length and style.
        count: Number of samples to return.

    Returns:
        List of crafted post strings.
    """
    platform_rules = {
        "twitter": {"prefix": "", "max_len": 260, "suffix": " #Trending"},
        "linkedin": {
            "prefix": "",
            "max_len": 600,
            "suffix": " | Insights welcome.",
        },
        "facebook": {"prefix": "", "max_len": 500, "suffix": ""},
        "instagram": {"prefix": "", "max_len": 2200, "suffix": " ✨"},
    }

    rules = platform_rules.get(platform, platform_rules["twitter"])

    tone_openers = {
        "informative": "Quick insight:",
        "casual": "Just noticed:",
        "persuasive": "You should check this out:",
        "humorous": "Hot take:",
    }

    base = f"{tone_openers[tone]} {topic}"
    suffix = rules["suffix"]
    samples = []
    for i in range(count):
        body = f"{base} ({tone.title()} take #{i+1})"
        candidate = f"{rules['prefix']}{body}{suffix}"
        samples.append(candidate[: rules["max_len"]])

    return samples

