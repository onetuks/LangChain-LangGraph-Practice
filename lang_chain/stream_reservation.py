import os

from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
import sys

# Load environment variables
load_dotenv()

# Define meeting room information
meeting_rooms_info = """
Available Meeting Rooms:
1. Room A: Capacity 4, Projector available, Whiteboard available.
2. Room B: Capacity 10, TV available, Video conferencing available.
3. Room C: Capacity 20, Projector available, Sound system available.
"""

# Define the prompt template
template = """
You are a smart meeting room reservation assistant.
Based on the following meeting room information, recommend the best meeting room for the user's request.

{meeting_rooms_info}

User Request: {user_request}

Recommendation:
"""

prompt = PromptTemplate.from_template(template)

# Initialize the model
# Ensure GOOGLE_API_KEY is set in your .env file
model = ChatGoogleGenerativeAI(model=os.getenv("LLM_MODEL"),
                               temperature=float(os.getenv("TEMPERATURE")))

# Create the chain using LCEL
chain = prompt | model | StrOutputParser()

if __name__ == "__main__":
    user_input = "We need a room for 8 people with video conferencing capabilities."
    print(f"User Request: {user_input}")
    print("Streaming Result: ", end="", flush=True)
    
    # Execute streaming
    for chunk in chain.stream({
        "meeting_rooms_info": meeting_rooms_info,
        "user_request": user_input
    }):
        print(chunk, end="", flush=True)
    
    print("\n\nStreaming complete.")
