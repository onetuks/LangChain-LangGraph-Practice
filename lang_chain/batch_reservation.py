import os

from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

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
    user_requests = [
        "We need a room for 8 people with video conferencing capabilities.",
        "I need a small room for a quick brainstorming session with 2 colleagues. We need a whiteboard.",
        "We are hosting a large presentation for 18 people and need a sound system."
    ]
    
    print(f"Processing {len(user_requests)} requests in batch...\n")
    
    # Prepare inputs for batch processing
    inputs = [
        {"meeting_rooms_info": meeting_rooms_info, "user_request": req}
        for req in user_requests
    ]
    
    # Execute batch processing
    results = chain.batch(inputs)
    
    for i, result in enumerate(results):
        print(f"--- Request {i+1} ---")
        print(f"User Request: {user_requests[i]}")
        print(f"Result: {result}\n")
