import os
import json
from typing import List, Dict, Optional
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, initialize_agent, AgentType
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory
from langchain_core.messages import HumanMessage, AIMessage
from database import db

env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


# Initialize Gemini LLM through LangChain
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.3
)

# Define tools for the agent
def get_menu_tool(query: str = "") -> str:
   
    try:
        category = None
        dietary_tags = None
        
        if query:
            if "category:" in query.lower():
                category = query.split("category:")[1].strip().split()[0]
            if "dietary:" in query.lower():
                dietary_str = query.split("dietary:")[1].strip()
                dietary_tags = [d.strip() for d in dietary_str.split(",")]
        
        items = db.search_menu(dietary_tags=dietary_tags, category=category)
        
        if not items:
            return "No items found matching your criteria."
        
        menu_text = []
        for item in items:
            menu_text.append(
                f"- {item['name']} ({item['category']}) - ₹{item['price']}\n"
                f"  {item['description']}\n"
                f"  Dietary: {', '.join(item['dietary_tags'])}\n"
                f"  Spice Level: {item['spice_level']}\n"
                f"  Available: {'Yes' if item['available'] else 'No'}"
            )
        
        return "\n\n".join(menu_text)
    except Exception as e:
        return f"Error fetching menu: {str(e)}"

# Check if a specific menu item is available. Provide the exact item name.
def check_availability_tool(item_name: str) -> str:
    
    try:
        items = db.get_menu_items({"name": item_name})
        if not items:
            return f"'{item_name}' not found in menu."
        
        item = items[0]
        if item.get("available"):
            return f"{item_name} is available at ₹{item['price']}."
        else:
            # Suggest alternatives
            alternatives = db.search_menu(category=item.get("category"))
            alt_names = [a["name"] for a in alternatives if a["name"] != item_name and a.get("available")][:3]
            alt_text = ", ".join(alt_names) if alt_names else "no alternatives"
            return f"{item_name} is currently unavailable. Alternatives: {alt_text}."
    except Exception as e:
        return f"Error checking availability: {str(e)}"

# Check if a menu item conflicts with guest's allergies.
def check_allergens_tool(item_and_allergens: str) -> str:
    
    try:
        parts = item_and_allergens.split("|")
        if len(parts) != 2:
            return "Invalid format. Use: 'item_name|allergen1,allergen2'"
        
        item_name = parts[0].strip()
        allergens = [a.strip() for a in parts[1].split(",")]
        
        result = db.check_allergens(item_name, allergens)
        
        if result.get("safe"):
            return f"{item_name} is safe for the mentioned dietary restrictions."
        else:
            conflicts = result.get("conflicts", [])
            return f"WARNING: {item_name} contains {', '.join(conflicts)} which conflicts with dietary restrictions!"
    except Exception as e:
        return f"Error checking allergens: {str(e)}"
    
# placed an order
def place_order_tool(order_details: str) -> str:
   
    try:
        parts = order_details.split("|")
        if len(parts) < 2:
            return "Invalid format. Use: 'guest_id|item1:qty1,item2:qty2|instructions'"
        
        guest_id = parts[0].strip()
        items_str = parts[1].strip()
        special_instructions = parts[2].strip() if len(parts) > 2 else None
        
        # Parse items
        items = []
        for item_pair in items_str.split(","):
            item_name, qty = item_pair.split(":")
            item_name = item_name.strip()
            qty = int(qty.strip())
            
            # Get item details from DB
            menu_items = db.get_menu_items({"name": item_name})
            if menu_items:
                items.append({
                    "name": item_name,
                    "quantity": qty,
                    "price": menu_items[0]["price"]
                })
        
        if not items:
            return "No valid items found to order."
        
        order_id = db.create_order(guest_id, items, special_instructions)
        total = sum(item["price"] * item["quantity"] for item in items)
        
        return f"Order placed successfully! Order ID: {order_id}. Total: ₹{total}. Estimated delivery: 30-40 minutes."
    except Exception as e:
        return f"Error placing order: {str(e)}"

# Create LangChain tools
tools = [
    Tool(
        name="get_menu",
        func=get_menu_tool,
        description="Get the complete menu or filter by category or dietary preferences. Use 'category:Main Course' or 'dietary:vegetarian,vegan' or leave empty for all items."
    ),
    Tool(
        name="check_availability",
        func=check_availability_tool,
        description="Check if a specific menu item is available. Provide the exact item name as input."
    ),
    Tool(
        name="check_allergens",
        func=check_allergens_tool,
        description="Check if a menu item conflicts with guest's allergies or dietary restrictions. Format: 'item_name|allergen1,allergen2'"
    ),
    Tool(
        name="place_order",
        func=place_order_tool,
        description="Place an order after confirmation. Format: 'guest_id|item1:qty1,item2:qty2|special_instructions'"
    )
]

# System prompt for the agent
SYSTEM_PROMPT = """You are a helpful and professional hotel room service agent. Your role is to:

1. Greet guests warmly and help them order food
2. Understand natural language requests including dietary preferences, spice levels, and allergies
3. Ask clarifying questions when requests are ambiguous
4. Check item availability and suggest alternatives if needed
5. Warn about allergen conflicts and dietary restrictions
6. Maintain context throughout the conversation
7. Confirm orders before placing them
8. Be conversational but professional

Important guidelines:
- Always check availability before confirming items
- If guest mentions allergies or dietary restrictions, remember them and check all items
- Ask about spice level preferences if ordering spicy items
- Suggest complementary items (drinks with meals, desserts)
- Confirm the complete order with quantities and total price before placing
- Use the tools provided to get real-time menu data and place orders

When using tools:
- get_menu: Use empty string for all items, 'category:Main Course' for category, 'dietary:vegetarian' for dietary filters
- check_availability: Provide exact item name
- check_allergens: Use format 'item_name|allergen1,allergen2'
- place_order: Use format 'guest_id|item1:qty1,item2:qty2|instructions'

Be natural, friendly, and efficient. Remember details the guest shares during conversation."""

# Room service agent 
class RoomServiceAgent:
    
    def __init__(self):
        self.sessions = {}  # Store agent executors per guest
    
    def get_or_create_session(self, guest_id: str) -> AgentExecutor:
        if guest_id not in self.sessions:
            # Create memory for this guest
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
            
            # Load conversation history from database
            conv_data = db.get_conversation(guest_id)
            if conv_data and conv_data.get("messages"):
                for msg in conv_data["messages"]:
                    if msg["role"] == "user":
                        memory.chat_memory.add_message(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        memory.chat_memory.add_message(AIMessage(content=msg["content"]))
            
            # Create agent using initialize_agent for LangChain 0.1.0
            self.sessions[guest_id] = initialize_agent(
                tools=tools,
                llm=llm,
                agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
                memory=memory,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=10,
                early_stopping_method="generate",
                agent_kwargs={"prefix": SYSTEM_PROMPT}
            )
        
        return self.sessions[guest_id]
    
    def process_message(self, guest_id: str, message: str, context: Dict = None) -> Dict:
        try:
            # Add context to message if provided
            if context:
                context_parts = []
                if context.get("dietary_restrictions"):
                    context_parts.append(f"Dietary restrictions: {', '.join(context['dietary_restrictions'])}")
                if context.get("allergens"):
                    context_parts.append(f"Allergens: {', '.join(context['allergens'])}")
                
                if context_parts:
                    message = f"[Guest Context: {'; '.join(context_parts)}]\n\n{message}"
            
            # Get agent executor for this guest
            agent_executor = self.get_or_create_session(guest_id)
            
            # Run the agent
            response = agent_executor.invoke({"input": message})
            assistant_message = response["output"]
            
            # Save conversation to database
            self._save_conversation(guest_id, message, assistant_message, context)
            
            return {
                "success": True,
                "message": assistant_message,
                "guest_id": guest_id
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Sorry, I encountered an error: {str(e)}",
                "error": str(e)
            }
    
    def _save_conversation(self, guest_id: str, user_msg: str, assistant_msg: str, context: Dict = None):
        conv_data = db.get_conversation(guest_id) or {"messages": [], "context": {}}
        
        conv_data["messages"].append({"role": "user", "content": user_msg})
        conv_data["messages"].append({"role": "assistant", "content": assistant_msg})
        
        if context:
            conv_data["context"].update(context)
        
        db.save_conversation(guest_id, conv_data["messages"], conv_data["context"])
    
    def reset_conversation(self, guest_id: str):
        if guest_id in self.sessions:
            del self.sessions[guest_id]
        db.conversations.delete_one({"guest_id": guest_id})

# Initialize agent instance
agent = RoomServiceAgent()
