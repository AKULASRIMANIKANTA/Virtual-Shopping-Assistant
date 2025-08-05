import speech_recognition as sr
from gtts import gTTS
from pydub import AudioSegment
from pydub.playback import play
import pandas as pd

# Product Class
class Product:
    def __init__(self, product_id, name, category, price, in_stock=True):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.in_stock = in_stock

    def __repr__(self):
        return f"{self.name} - {self.category} - ${self.price}"

# Cart Class
class Cart:
    def __init__(self):
        self.items = []

    def add_to_cart(self, product):
        self.items.append(product)

    def remove_from_cart(self, product_name):
        self.items = [item for item in self.items if item.name != product_name]

    def view_cart(self):
        return [str(item) for item in self.items]

# User Class
class User:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.cart = Cart()

# Sample Product Data
products_data = [
    {'id': 1, 'name': 'Running Shoes', 'category': 'Footwear', 'price': 60.00, 'in_stock': True},
    {'id': 2, 'name': 'T-shirt', 'category': 'Apparel', 'price': 20.00, 'in_stock': True},
    {'id': 3, 'name': 'Jeans', 'category': 'Apparel', 'price': 40.00, 'in_stock': False},
    {'id': 4, 'name': 'Headphones', 'category': 'Electronics', 'price': 100.00, 'in_stock': True}
]

# Creating DataFrame for products
products_df = pd.DataFrame(products_data)

# Recognize voice input using SpeechRecognition
def recognize_speech():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    with mic as source:
        print("Listening for a command...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
        
    try:
        command = recognizer.recognize_google(audio)
        print(f"User said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        speak_text("Sorry, I didn't catch that.")
        return None
    except sr.RequestError:
        speak_text("Sorry, I'm having trouble connecting to the service.")
        return None

# Text-to-Speech output using gTTS
def speak_text(text):
    print(f"Assistant: {text}")
    tts = gTTS(text=text, lang='en')
    tts.save("response.mp3")
    sound = AudioSegment.from_mp3("response.mp3")
    play(sound)

# Search for products in the catalog
def search_products(query, products_df):
    results = products_df[products_df['name'].str.contains(query, case=False, na=False) | 
                          products_df['category'].str.contains(query, case=False, na=False)]
    return results

# New function to show all items in products_data
def show_items(products_df):
    items = products_df[['name', 'category', 'price', 'in_stock']].to_dict('records')
    for item in items:
        stock_status = "In stock" if item['in_stock'] else "Out of stock"
        speak_text(f"{item['name']}, {item['category']}, price: ${item['price']}, {stock_status}.")
    return items

# Virtual Shopping Assistant function
def virtual_shopping_assistant():
    user = User(user_id=1, username='John Doe')
    
    while True:
        command = recognize_speech()  # Get user input via speech
        
        if command is None:
            continue
        
        # Quit command
        if 'quit' in command or "exit" in command or "stop" in command:
            speak_text("Thank you for using the shopping assistant. Goodbye!")
            break
        
        # Show all items
        if 'show items' in command:
            speak_text("Here are the available items:")
            items = show_items(products_df)
            print("Available items:", items)
        
        # Search products
        elif 'search for' in command:
            query = command.replace('search for ', '')
            results = search_products(query, products_df)
            if not results.empty:
                speak_text(f"I found {len(results)} products matching {query}.")
                print(results)
            else:
                speak_text(f"No products found matching {query}.")
        
        # Add to cart
        elif 'add to cart' in command:
            product_name = command.replace('add to cart ', '')
            product_row = products_df[products_df['name'].str.contains(product_name, case=False, na=False)]
            if not product_row.empty and product_row.iloc[0]['in_stock']:
                product = Product(product_row.iloc[0]['id'], product_row.iloc[0]['name'], 
                                  product_row.iloc[0]['category'], product_row.iloc[0]['price'])
                user.cart.add_to_cart(product)
                speak_text(f"Added {product.name} to your cart.")
            else:
                speak_text(f"{product_name} is either not found or out of stock.")
        
        # View cart
        elif 'view cart' in command or 'show cart' in command:
            cart_items = user.cart.view_cart()
            if cart_items:
                speak_text(f"You have {len(cart_items)} items in your cart.")
                print("Your cart contains:", cart_items)
            else:
                speak_text("Your cart is empty.")
        
        # Remove from cart
        elif 'remove from cart' in command:
            product_name = command.replace('remove from cart ', '')
            user.cart.remove_from_cart(product_name)
            speak_text(f"Removed {product_name} from your cart.")
        
        else:
            speak_text("I didn't understand that command.")

# Run the Assistant
if __name__ == "__main__":
    virtual_shopping_assistant()
