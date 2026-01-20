import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

class MeetingRoomReservationService:
    def __init__(self):
        load_dotenv()
        
        self.meeting_rooms_info = """
Available Meeting Rooms:
1. Room A: Capacity 4, Projector available, Whiteboard available.
2. Room B: Capacity 10, TV available, Video conferencing available.
3. Room C: Capacity 20, Projector available, Sound system available.
"""
        
        self.template = """
You are a smart meeting room reservation assistant.
Based on the following meeting room information, recommend the best meeting room for the user's request.

{meeting_rooms_info}

User Request: {user_request}

Recommendation:
"""
        self._init_chain()

    def _init_chain(self):
        prompt = PromptTemplate.from_template(self.template)
        self.model = ChatAnthropic(model=os.getenv("CLAUDE_MODEL"),
                                   temperature=os.getenv("TEMPERATURE"))
        self.chain = prompt | self.model | StrOutputParser()

    def invoke(self, user_request: str):
        return self.chain.invoke({
            "meeting_rooms_info": self.meeting_rooms_info,
            "user_request": user_request
        })

    def batch(self, user_requests: list[str]):
        inputs = [
            {"meeting_rooms_info": self.meeting_rooms_info, "user_request": req}
            for req in user_requests
        ]
        return self.chain.batch(inputs)

    def stream(self, user_request: str):
        return self.chain.stream({
            "meeting_rooms_info": self.meeting_rooms_info,
            "user_request": user_request
        })
