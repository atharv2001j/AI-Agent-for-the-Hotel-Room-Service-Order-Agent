from pymongo import MongoClient
from datetime import datetime
from typing import List, Dict, Optional
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

class Database:
    def __init__(self):
        self.client = MongoClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017/"))
        self.db = self.client[os.getenv("DATABASE_NAME", "hotel_room_service")]
        self.menu_items = self.db.menu_items
        self.conversations = self.db.conversations
        self.orders = self.db.orders
    
    # Initialize the sample menu    
    def initialize_menu(self):
        if self.menu_items.count_documents({}) == 0:
            menu_data = [
                {
                    "name": "Grilled Chicken Sandwich",
                    "category": "Main Course",
                    "price": 450,
                    "dietary_tags": ["non-vegetarian", "gluten"],
                    "allergens": ["gluten"],
                    "spice_level": "mild",
                    "available": True,
                    "description": "Juicy grilled chicken with lettuce and tomato"
                },
                {
                    "name": "Paneer Tikka Masala",
                    "category": "Main Course",
                    "price": 380,
                    "dietary_tags": ["vegetarian", "spicy"],
                    "allergens": ["dairy"],
                    "spice_level": "medium",
                    "available": True,
                    "description": "Cottage cheese in rich tomato gravy"
                },
                {
                    "name": "Vegan Buddha Bowl",
                    "category": "Main Course",
                    "price": 420,
                    "dietary_tags": ["vegan", "gluten-free", "healthy"],
                    "allergens": [],
                    "spice_level": "mild",
                    "available": True,
                    "description": "Quinoa, roasted vegetables, and tahini dressing"
                },
                {
                    "name": "Margherita Pizza",
                    "category": "Main Course",
                    "price": 500,
                    "dietary_tags": ["vegetarian", "gluten"],
                    "allergens": ["gluten", "dairy"],
                    "spice_level": "none",
                    "available": True,
                    "description": "Classic pizza with mozzarella and basil"
                },
                {
                    "name": "Thai Green Curry",
                    "category": "Main Course",
                    "price": 460,
                    "dietary_tags": ["vegetarian", "spicy"],
                    "allergens": ["nuts"],
                    "spice_level": "hot",
                    "available": False,
                    "description": "Spicy coconut curry with vegetables"
                },
                {
                    "name": "Caesar Salad",
                    "category": "Appetizer",
                    "price": 280,
                    "dietary_tags": ["vegetarian"],
                    "allergens": ["dairy", "gluten"],
                    "spice_level": "none",
                    "available": True,
                    "description": "Crisp romaine with parmesan and croutons"
                },
                {
                    "name": "Chocolate Lava Cake",
                    "category": "Dessert",
                    "price": 320,
                    "dietary_tags": ["vegetarian"],
                    "allergens": ["dairy", "gluten", "eggs"],
                    "spice_level": "none",
                    "available": True,
                    "description": "Warm chocolate cake with molten center"
                },
                {
                    "name": "Fresh Fruit Platter",
                    "category": "Dessert",
                    "price": 250,
                    "dietary_tags": ["vegan", "gluten-free", "healthy"],
                    "allergens": [],
                    "spice_level": "none",
                    "available": True,
                    "description": "Seasonal fresh fruits"
                },
                {
                    "name": "Masala Chai",
                    "category": "Beverage",
                    "price": 80,
                    "dietary_tags": ["vegetarian"],
                    "allergens": ["dairy"],
                    "spice_level": "mild",
                    "available": True,
                    "description": "Traditional Indian spiced tea"
                },
                {
                    "name": "Fresh Orange Juice",
                    "category": "Beverage",
                    "price": 120,
                    "dietary_tags": ["vegan", "gluten-free"],
                    "allergens": [],
                    "spice_level": "none",
                    "available": True,
                    "description": "Freshly squeezed orange juice"
                }
            ]
            self.menu_items.insert_many(menu_data)
            print("Menu initialized with sample data")
    
    def get_menu_items(self, filters: Optional[Dict] = None) -> List[Dict]:
        query = filters if filters else {}
        return list(self.menu_items.find(query, {"_id": 0}))
    
    def get_available_items(self) -> List[Dict]:
        return self.get_menu_items({"available": True})
    
    def search_menu(self, dietary_tags: List[str] = None, category: str = None) -> List[Dict]:
        query = {"available": True}
        if dietary_tags:
            query["dietary_tags"] = {"$in": dietary_tags}
        if category:
            query["category"] = category
        return list(self.menu_items.find(query, {"_id": 0}))
    
    def check_allergens(self, item_name: str, user_allergens: List[str]) -> Dict:
        item = self.menu_items.find_one({"name": item_name}, {"_id": 0})
        if not item:
            return {"safe": False, "reason": "Item not found"}
        
        conflicts = [a for a in user_allergens if a in item.get("allergens", [])]
        if conflicts:
            return {"safe": False, "conflicts": conflicts, "item": item}
        return {"safe": True, "item": item}
    
    def save_conversation(self, guest_id: str, messages: List[Dict], context: Dict = None):
        self.conversations.update_one(
            {"guest_id": guest_id},
            {
                "$set": {
                    "messages": messages,
                    "context": context or {},
                    "updated_at": datetime.utcnow()
                }
            },
            upsert=True
        )
    
    def get_conversation(self, guest_id: str) -> Optional[Dict]:
        return self.conversations.find_one({"guest_id": guest_id}, {"_id": 0})
    
    def create_order(self, guest_id: str, items: List[Dict], special_instructions: str = None) -> str:
        order = {
            "guest_id": guest_id,
            "items": items,
            "special_instructions": special_instructions,
            "status": "confirmed",
            "total_price": sum(item.get("price", 0) * item.get("quantity", 1) for item in items),
            "created_at": datetime.utcnow()
        }
        result = self.orders.insert_one(order)
        return str(result.inserted_id)
    
    def get_guest_orders(self, guest_id: str) -> List[Dict]:
        return list(self.orders.find({"guest_id": guest_id}, {"_id": 0}))

# Initialize database instance
db = Database()
