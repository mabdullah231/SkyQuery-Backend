from fastapi import APIRouter, HTTPException
from controllers.chat_controller import get_chatbot_response, get_weather_data, get_news_data, UserInput
router = APIRouter()

@router.post("/chat")
async def chat(user_input: UserInput):
    try:
        chatbot_response = get_chatbot_response(user_input.user_input)
        return {"response": chatbot_response}  # Return chatbot response in JSON format

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.post("/get-weather")
async def get_weather(location: str):
    """Just Get weather."""
    try:
        response = get_weather_data(location)
        return {"response": response}
    except Exception as e:
        return {"error": str(e)}
    
@router.get("/get-news")
def news_endpoint(topic: str = "bitcoin"):
    return {"response": get_news_data(topic)}
