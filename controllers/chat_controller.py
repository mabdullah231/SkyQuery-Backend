from fastapi import HTTPException
from langchain_groq import ChatGroq
from langchain.agents import initialize_agent, AgentType, Tool
import requests
from pydantic import BaseModel
from dotenv import load_dotenv
import os

# Load .env file
load_dotenv()
# --- API KEYS ---
groq_api_key = os.getenv("GROQ_API_KEY")
weather_api_key = os.getenv("WEATHER_API_KEY")
news_api_key = os.getenv("NEWS_API_KEY")
weather_base_url = "https://api.weatherapi.com/v1/current.json"
news_base_url = "https://newsapi.org/v2/everything"

class UserInput(BaseModel):
    user_input: str

# --- Weather Tool ---
def get_weather_data(location: str) -> str:
    try:
        url = f"{weather_base_url}?key={weather_api_key}&q={location}&aqi=no"
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return f"Error: Unable to fetch data (status {response.status_code})"

        data = response.json()
        city = data['location']['name']
        country = data['location']['country']
        temp_c = data['current']['temp_c']
        condition = data['current']['condition']['text']
        humidity = data['current']['humidity']

        return f"Weather in {city}, {country}: {condition}, {temp_c}°C, Humidity: {humidity}%"

    except Exception as e:
        return f"Error occurred: {str(e)}"

# --- News Tool ---
def get_news_data(query: str) -> str:
    """
    Fetch top 5 articles relevant to a query/topic.
    """
    try:
        url = f"{news_base_url}?q={query}&apiKey={news_api_key}"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "ok":
            return f"Error: {data.get('message', 'Unknown error')}"
        
        articles = data.get("articles", [])[:5]  # Top 5
        result = []
        for art in articles:
            result.append(
                f"- {art.get('title')} ({art.get('source', {}).get('name')}) - {art.get('url')}"
            )
        return "\n".join(result) if result else "No articles found."
    except Exception as e:
        return f"Error occurred: {str(e)}"
    
# --- Unified Chat + Tools Agent ---
def get_chatbot_response(user_input: str) -> str:
    try:
        tools = [
            Tool(
                name="Weather Tool",
                func=get_weather_data,
                description=(
                    "Use this tool ONLY for weather-related questions about specific locations. "
                    "Return the response in Markdown format, e.g., **City, Country:** Condition, Temp°C, Humidity%"
                ),
            ),
            Tool(
                name="News Tool",
                func=get_news_data,
                description=(
                    "Use only for current news-related questions. Accepts a topic name. "
                    "Return the top 5 news items in Markdown format: - [Title](URL)"
                ),
            ),
        ]

        llm = ChatGroq(
            groq_api_key=groq_api_key,
            model="meta-llama/llama-4-maverick-17b-128e-instruct",
            temperature=0.3,
            max_tokens=500,
        )

        # Adjust system prompt to enforce Markdown output
        system_prompt = """
        You are a helpful assistant. Always respond in Markdown format.
        - For news: provide a list like `- [Title](URL)`
        - For weather: provide `**City, Country:** Condition, Temp°C, Humidity%`
        - For general questions: use Markdown paragraphs and lists if needed
        Never return plain text or HTML.
        """

        # Initialize agent with system prompt
        agent = initialize_agent(
            tools=tools,
            llm=llm,
            agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3,
            early_stopping_method="generate",
            system_message=system_prompt
        )

        response = agent.invoke({"input": user_input})
        return response.get('output', str(response))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
