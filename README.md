# Hotel Room Service Order Agent

An AI-powered room service agent that handles guest orders with natural language processing, dietary preferences, and multi-turn conversations.

## Tech Stack

- **Backend**: Python 3.8+, FastAPI
- **AI Agent Framework**: LangChain + Google Gemini API
- **Database**: MongoDB
- **Frontend**: HTML, CSS, JavaScript (Vanilla)

## Features

✅ Natural language order processing  
✅ Multi-turn conversations with context retention  
✅ Dietary preference and allergen management  
✅ Item availability checking with alternatives  
✅ Order confirmation and history tracking  
✅ Real-time chat interface  

## Architecture

### System Design

```
┌─────────────┐      HTTP/REST      ┌──────────────┐
│   Frontend  │ ◄─────────────────► │   FastAPI    │
│ (HTML/JS)   │                     │   Backend    │
└─────────────┘                     └──────┬───────┘
                                           │
                                           │
                    ┌──────────────────────┼──────────────────────┐
                    │                      │                      │
                    ▼                      ▼                      ▼
            ┌───────────────┐     ┌──────────────┐      ┌──────────────┐
            │  LangChain    │     │   MongoDB    │      │  Agent Tools │
            │  + Gemini     │     │  - menu      │      │  - get_menu  │
            │  (Agent)      │     │  - orders    │      │  - check_*   │
            └───────────────┘     │  - convos    │      └──────────────┘
                                  └──────────────┘
```

### Components

1. **database.py**: MongoDB operations
   - Menu management
   - Conversation history
   - Order tracking
   - Allergen checking

2. **agent.py**: LangChain Agent with Gemini
   - LangChain tools (get_menu, check_availability, place_order, check_allergens)
   - ConversationBufferMemory for context retention
   - AgentExecutor for multi-turn dialogue handling
   - Tool calling agent pattern

3. **app.py**: FastAPI server
   - REST API endpoints
   - Static file serving
   - CORS configuration

4. **frontend/**: Simple web interface
   - Chat UI
   - Guest information form
   - Quick action buttons
   - Order history display

### Database Schema

**Collections:**

1. `menu_items`
```json
{
  "name": "Paneer Tikka Masala",
  "category": "Main Course",
  "price": 380,
  "dietary_tags": ["vegetarian", "spicy"],
  "allergens": ["dairy"],
  "spice_level": "medium",
  "available": true,
  "description": "Cottage cheese in rich tomato gravy"
}
```

2. `conversations`
```json
{
  "guest_id": "guest_001",
  "messages": [
    {"role": "user", "content": "I want something vegetarian"},
    {"role": "assistant", "content": "Great! We have..."}
  ],
  "context": {
    "dietary_restrictions": ["vegetarian"],
    "allergens": ["nuts"]
  },
  "updated_at": "2024-01-01T12:00:00"
}
```

3. `orders`
```json
{
  "guest_id": "guest_001",
  "items": [
    {"name": "Paneer Tikka Masala", "quantity": 1, "price": 380}
  ],
  "special_instructions": "Extra spicy",
  "status": "confirmed",
  "total_price": 380,
  "created_at": "2024-01-01T12:00:00"
}
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- MongoDB (running locally or remote)
- Google Gemini API key

### Installation

1. **Clone and navigate to project**
```bash
cd Room-agent
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r backend/requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```
GEMINI_API_KEY=your_gemini_api_key_here
MONGODB_URI=mongodb://localhost:27017/
DATABASE_NAME=hotel_room_service
```

5. **Start MongoDB** (if running locally)
```bash
mongod
```

6. **Run the application**
```bash
cd backend && python app.py
```

Or use the convenience script:
```bash
./run.sh
```

7. **Access the application**
Open browser: `http://localhost:8000`

## Usage Examples

### Conversation Flow 1: Simple Order with Clarification

**User:** "I want something vegetarian and spicy"

**Agent:** "Great choice! We have several vegetarian and spicy options:

- Paneer Tikka Masala (Main Course) - ₹380
  Cottage cheese in rich tomato gravy
  Spice Level: medium

Would you like to order the Paneer Tikka Masala, or would you prefer something with a different spice level?"

**User:** "Yes, I'll take the Paneer Tikka Masala"

**Agent:** "Excellent! I'll add Paneer Tikka Masala to your order. Would you like to add any drinks or desserts with that?"

**User:** "Add a Masala Chai please"

**Agent:** "Perfect! Here's your order summary:
- Paneer Tikka Masala (1x) - ₹380
- Masala Chai (1x) - ₹80
Total: ₹460

Shall I confirm this order?"

**User:** "Yes, confirm it"

**Agent:** "Order placed successfully! Total: ₹460. Estimated delivery: 30-40 minutes. Your order will arrive shortly!"

---

### Conversation Flow 2: Dietary Restriction with Conflict

**User:** "I'm allergic to dairy. What can I eat?"

**Agent:** "I understand you have a dairy allergy. Let me show you our dairy-free options:

- Vegan Buddha Bowl (Main Course) - ₹420
  Quinoa, roasted vegetables, and tahini dressing
  Dietary: vegan, gluten-free, healthy

- Fresh Fruit Platter (Dessert) - ₹250
  Seasonal fresh fruits
  Dietary: vegan, gluten-free, healthy

- Fresh Orange Juice (Beverage) - ₹120
  Freshly squeezed orange juice

Would any of these interest you?"

**User:** "I'll take the Buddha Bowl and can I also get the Margherita Pizza?"

**Agent:** "I can definitely get you the Vegan Buddha Bowl! However, I need to warn you - the Margherita Pizza contains dairy (mozzarella cheese), which you mentioned you're allergic to. 

Would you like to skip the pizza, or would you prefer a different item?"

**User:** "Oh right, skip the pizza. Just the Buddha Bowl then"

**Agent:** "Smart choice! Your order:
- Vegan Buddha Bowl (1x) - ₹420
Total: ₹420

Would you like to add a dairy-free beverage?"

---

### Conversation Flow 3: Unavailable Item with Alternatives

**User:** "I want Thai Green Curry"

**Agent:** "I apologize, but Thai Green Curry is currently unavailable. However, I can suggest some similar alternatives:

- Paneer Tikka Masala - A spicy vegetarian curry
- Vegan Buddha Bowl - Healthy with vegetables

Would you like to try one of these instead?"

**User:** "What about the Paneer Tikka? Is it very spicy?"

**Agent:** "The Paneer Tikka Masala has a medium spice level - it's flavorful and aromatic but not extremely hot. It's our popular vegetarian curry option. Would you like to order it?"

**User:** "Yes please, and add a Fresh Orange Juice"

**Agent:** "Excellent choice! Order summary:
- Paneer Tikka Masala (1x) - ₹380
- Fresh Orange Juice (1x) - ₹120
Total: ₹500

Shall I place this order?"

---

### Conversation Flow 4: Complex Multi-item Order

**User:** "Show me the menu"

**Agent:** *[Displays full menu with categories]*

**User:** "I want a Grilled Chicken Sandwich, Caesar Salad, and Chocolate Lava Cake"

**Agent:** "Great selections! Let me confirm your order:
- Grilled Chicken Sandwich (Main Course) - ₹450
- Caesar Salad (Appetizer) - ₹280
- Chocolate Lava Cake (Dessert) - ₹320
Total: ₹1050

Would you like to add any beverages? We have Masala Chai, Fresh Orange Juice, and more."

**User:** "Add a Masala Chai. Also, can you make the sandwich less spicy?"

**Agent:** "Perfect! I've added Masala Chai to your order. I'll note your special instruction for the sandwich.

Final order:
- Grilled Chicken Sandwich (1x) - ₹450
- Caesar Salad (1x) - ₹280
- Chocolate Lava Cake (1x) - ₹320
- Masala Chai (1x) - ₹80
Special Instructions: Make sandwich less spicy
Total: ₹1130

Shall I confirm this order?"

**User:** "Yes"

**Agent:** "Order placed successfully! Total: ₹1130. Estimated delivery: 30-40 minutes. Enjoy your meal!"

## API Endpoints

### POST `/api/chat`
Process chat message with agent
```json
{
  "guest_id": "guest_001",
  "message": "I want something vegetarian",
  "context": {
    "dietary_restrictions": ["vegetarian"],
    "allergens": ["nuts"]
  }
}
```

### GET `/api/menu`
Get complete menu

### POST `/api/orders/history`
Get order history for guest
```json
{
  "guest_id": "guest_001"
}
```

### POST `/api/conversation/reset`
Reset conversation for guest
```json
{
  "guest_id": "guest_001"
}
```

### GET `/api/health`
Health check endpoint

## Key Features Implementation

### 1. Natural Language Understanding
- Gemini API processes ambiguous requests
- Extracts intent (view menu, order, dietary preferences)
- Handles conversational queries

### 2. Multi-turn Conversations
- Conversation history stored in MongoDB
- Context maintained across messages
- Agent remembers dietary restrictions and preferences

### 3. Dietary & Allergen Management
- Menu items tagged with dietary information
- Automatic allergen conflict detection
- Proactive warnings before order placement

### 4. Availability Handling
- Real-time availability checking
- Alternative suggestions for unavailable items
- Category-based recommendations

### 5. Order Confirmation Flow
- Multi-step order building
- Summary before confirmation
- Special instructions support

## Design Decisions

### Why LangChain + Gemini?
- **Industry-standard framework** - LangChain is widely used in production
- **Agent abstraction** - Handles tool calling, memory, and conversation flow
- **Built-in memory management** - ConversationBufferMemory for context retention
- **Better for interview demonstration** - Shows understanding of agent frameworks
- **Gemini integration** - Fast, cost-effective LLM with good reasoning
- **Easier to extend** - Can add more tools, different LLMs, or RAG later

### Why FastAPI?
- **Modern and fast** Python web framework
- **Automatic API documentation** (Swagger UI)
- **Type hints** for better code quality
- **Async support** for scalability

### Why MongoDB?
- **Flexible schema** for menu items and conversations
- **Easy to query** with dietary tags and filters
- **Document-based** fits conversation history well
- **Simple setup** for development

### Simple Folder Structure
- **No complex nesting** - easy to navigate
- **Separation of concerns** - database, agent, API, frontend
- **Single-file components** - easier to review in interview

## Testing

### Manual Testing Checklist

- [ ] View complete menu
- [ ] Filter by dietary preferences (vegetarian, vegan, gluten-free)
- [ ] Check unavailable item handling
- [ ] Test allergen conflict detection
- [ ] Place simple order (1 item)
- [ ] Place complex order (multiple items)
- [ ] Add special instructions
- [ ] View order history
- [ ] Reset conversation
- [ ] Test context retention across messages

### Sample Test Commands

```bash
# Test API health
curl http://localhost:8000/api/health

# Test menu endpoint
curl http://localhost:8000/api/menu

# Test chat endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"guest_id":"guest_001","message":"Show me vegetarian options"}'
```

## Future Enhancements

- [ ] User authentication and room number validation
- [ ] Real-time order status updates (WebSocket)
- [ ] Payment integration
- [ ] Multi-language support
- [ ] Voice input/output
- [ ] Order modification/cancellation
- [ ] Nutrition information display
- [ ] Chef's recommendations based on time of day
- [ ] Integration with hotel PMS system

## Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running: `mongod`
- Check `MONGODB_URI` in `.env`

### Gemini API Error
- Verify API key in `.env`
- Check API quota/limits
- Ensure internet connection

### Frontend Not Loading
- Check if FastAPI is running on port 8000
- Verify `frontend/` directory exists
- Check browser console for errors

## License

This project is created for interview assignment purposes.

## Author

Developed as part of AI Engineer interview assignment demonstrating:
- Agent development with LLM APIs
- Database integration
- Full-stack development
- Problem-solving with real-world constraints
