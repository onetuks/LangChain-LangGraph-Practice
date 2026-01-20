import os
from typing import Annotated, TypedDict, List, Literal, Optional
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

load_dotenv()

class UserIntent(BaseModel):
    action: Literal["book", "chat"] = Field(description="The user's action. 'book' if they want to reserve a specific room, 'chat' otherwise.")
    room_name: Optional[str] = Field(description="The name of the room to book (e.g., 'Room A'). Only required if action is 'book'.")

def update_reserved_rooms(current: List[str], new: List[str]) -> List[str]:
    if current is None:
        current = []
    if new is None:
        return current
    return current + new

class ReservationState(TypedDict):
    # 'messages' will store the conversation history
    messages: Annotated[List[BaseMessage], add_messages]
    # 'reserved_rooms' stores the list of booked rooms. 
    # We use a reducer to append new rooms instead of overwriting.
    reserved_rooms: Annotated[List[str], update_reserved_rooms]
    # Temporary state fields for logic flow (overwritten each step)
    current_intent: str
    current_room: Optional[str]

class GraphReservationService:
    def __init__(self):
        self.meeting_rooms_info = """
Available Meeting Rooms:
1. Room A: Capacity 4, Projector available, Whiteboard available.
2. Room B: Capacity 10, TV available, Video conferencing available.
3. Room C: Capacity 20, Projector available, Sound system available.
"""

        # Use Claude 3 Haiku for a cost-effective and fast model suitable for demos
        self.model = ChatAnthropic(model=os.getenv("CLAUDE_MODEL"),
                                   temperature=os.getenv("TEMPERATURE"))

        self.app = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(ReservationState)

        # --- Nodes ---

        def analyze_request(state: ReservationState):
            """Analyzes the user's input to determine intent and target room."""
            # Define prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an intent classifier. Analyze the conversation to determine if the user wants to book a room or just chat."),
                MessagesPlaceholder(variable_name="messages")
            ])
            
            # Create chain: Prompt -> Model (with structured output)
            chain = prompt | self.model.with_structured_output(UserIntent)
            
            # Invoke chain
            result = chain.invoke({"messages": state["messages"]})

            return {
                "current_intent": result.action,
                "current_room": result.room_name
            }

        def book_room(state: ReservationState):
            """Registers the reservation and generates a confirmation message."""
            room = state["current_room"]

            # Define prompt template
            prompt = ChatPromptTemplate.from_template(
                """The user successfully booked {room}. Confirm this to the user politely.
                
                CRITICAL LANGUAGE INSTRUCTION:
                - If the user's request is in Korean, YOU MUST RESPOND IN KOREAN.
                - If the user's request is in English, respond in English.
                - Match the language of the user's last message exactly.
                """
            )
            
            # Create chain: Prompt -> Model -> OutputParser
            chain = prompt | self.model | StrOutputParser()
            
            # Invoke chain
            response = chain.invoke({"room": room})
            
            return {
                "reserved_rooms": [room],
                "messages": [AIMessage(content=response)]
            }

        def suggest_alternative(state: ReservationState):
            """Suggests an alternative room when the requested one is unavailable."""
            room = state["current_room"]
            reserved = state.get("reserved_rooms", [])
            
            # Define prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a helpful assistant.
The user wants to book {room}, but it is already reserved.
The currently reserved rooms are: {reserved_rooms}.

Here is the room info:
{meeting_rooms_info}

Please apologize, explain that {room} is unavailable, and recommend the best available alternative room based on the room info.

CRITICAL LANGUAGE INSTRUCTION:
- If the user's request is in Korean, YOU MUST RESPOND IN KOREAN.
- If the user's request is in English, respond in English.
- Match the language of the user's last message exactly."""),
                MessagesPlaceholder(variable_name="messages")
            ])
            
            # Create chain
            chain = prompt | self.model | StrOutputParser()
            
            # Invoke chain
            response = chain.invoke({
                "room": room,
                "reserved_rooms": ', '.join(reserved),
                "meeting_rooms_info": self.meeting_rooms_info,
                "messages": state["messages"]
            })
            
            return {"messages": [AIMessage(content=response)]}

        def general_chat(state: ReservationState):
            """Handles general queries or chat."""
            # Define prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a smart meeting room reservation assistant.
Here is the room info:
{meeting_rooms_info}

The currently reserved rooms are: {reserved_rooms}.

Answer the user's question or help them find a room. 
If they ask for a recommendation, suggest available rooms.

CRITICAL LANGUAGE INSTRUCTION:
- If the user's request is in Korean, YOU MUST RESPOND IN KOREAN.
- If the user's request is in English, respond in English.
- Match the language of the user's last message exactly."""),
                MessagesPlaceholder(variable_name="messages")
            ])
            
            # Create chain
            chain = prompt | self.model | StrOutputParser()
            
            # Invoke chain
            response = chain.invoke({
                "meeting_rooms_info": self.meeting_rooms_info,
                "reserved_rooms": ', '.join(state.get("reserved_rooms", [])),
                "messages": state["messages"]
            })
            
            return {"messages": [AIMessage(content=response)]}

        # --- Edges ---

        def route_request(state: ReservationState):
            """Decides the next node based on intent and availability."""
            intent = state.get("current_intent")
            room = state.get("current_room")
            reserved_rooms = state.get("reserved_rooms", [])

            if intent == "book" and room:
                if any(r in room for r in ["Room A", "Room B", "Room C"]):
                    is_reserved = False
                    for r in reserved_rooms:
                        if room in r or r in room:
                            is_reserved = True
                            break
                    
                    if is_reserved:
                        return "suggest_alternative"
                    else:
                        return "book_room"

            return "general_chat"

        # Add nodes
        builder.add_node("analyze_request", analyze_request)
        builder.add_node("book_room", book_room)
        builder.add_node("suggest_alternative", suggest_alternative)
        builder.add_node("general_chat", general_chat)

        # Add edges
        builder.add_edge(START, "analyze_request")
        
        builder.add_conditional_edges(
            "analyze_request",
            route_request,
            {
                "book_room": "book_room",
                "suggest_alternative": "suggest_alternative",
                "general_chat": "general_chat"
            }
        )
        
        builder.add_edge("book_room", END)
        builder.add_edge("suggest_alternative", END)
        builder.add_edge("general_chat", END)

        # Compile
        memory = MemorySaver()
        return builder.compile(checkpointer=memory)

    def chat_stream(self, user_request: str, session_id: str):
        config = {"configurable": {"thread_id": session_id}}
        input_state = {"messages": [HumanMessage(content=user_request)]}

        final_response = ""

        for event in self.app.stream(input_state, config=config, stream_mode="values"):
            messages = event.get("messages")
            if messages:
                last_msg = messages[-1]
                if isinstance(last_msg, AIMessage):
                    final_response = last_msg.content

        chunk_size = 5
        for i in range(0, len(final_response), chunk_size):
            yield final_response[i:i+chunk_size]
