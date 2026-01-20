import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

class ChatReservationService:
    def __init__(self):
        load_dotenv()
        
        self.meeting_rooms_info = """
Available Meeting Rooms:
1. Room A: Capacity 4, Projector available, Whiteboard available.
2. Room B: Capacity 10, TV available, Video conferencing available.
3. Room C: Capacity 20, Projector available, Sound system available.
"""
        
        self.model = ChatAnthropic(model=os.getenv("CLAUDE_MODEL"),
                                   temperature=os.getenv("TEMPERATURE"))
        
        # Store for chat histories
        self.store = {}
        
        self._init_chain()

    def _init_chain(self):
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a smart meeting room reservation assistant. 
            
            Here is the information about available meeting rooms: 
            {meeting_rooms_info}
            
            CRITICAL INSTRUCTION FOR RESERVATION MANAGEMENT:
            1. Analyze the conversation history to identify which rooms have already been reserved.
            2. If a user has confirmed a reservation for a room (e.g., "I'll take Room A", "Book Room B"), consider that room UNAVAILABLE.
            3. When the user makes a new request, check if the best matching room is already UNAVAILABLE.
            4. If the best room is UNAVAILABLE, you MUST recommend the next best AVAILABLE room.
            5. Explicitly state why you are recommending the alternative (e.g., "Since Room A is already reserved, I recommend Room B...").
            """),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{user_request}"),
        ])

        chain = self.prompt | self.model | StrOutputParser()

        self.runnable_with_history = RunnableWithMessageHistory(
            chain,
            self.get_session_history,
            input_messages_key="user_request",
            history_messages_key="history",
        )

    def get_session_history(self, session_id: str) -> BaseChatMessageHistory:
        if session_id not in self.store:
            self.store[session_id] = ChatMessageHistory()
        return self.store[session_id]

    def chat_stream(self, user_request: str, session_id: str):
        return self.runnable_with_history.stream(
            {"meeting_rooms_info": self.meeting_rooms_info, "user_request": user_request},
            config={"configurable": {"session_id": session_id}}
        )
