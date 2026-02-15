# task3_chatbot_gui.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import random
import json
import datetime
from tkinter import font as tkfont
import os
import sys

# Try to import NLTK with better error handling
try:
    import nltk
    NLTK_AVAILABLE = True
    
    # Download NLTK data if not present
    try:
        nltk.data.find('tokenizers/punkt')
        print("NLTK punkt is available")
    except LookupError:
        print("Downloading NLTK punkt...")
        nltk.download('punkt', quiet=True)
    
    try:
        nltk.data.find('corpora/stopwords')
        print("NLTK stopwords is available")
    except LookupError:
        print("Downloading NLTK stopwords...")
        nltk.download('stopwords', quiet=True)
    
    try:
        nltk.data.find('corpora/wordnet')
        print("NLTK wordnet is available")
    except LookupError:
        print("Downloading NLTK wordnet...")
        nltk.download('wordnet', quiet=True)
        
except Exception as e:
    print(f"NLTK initialization error: {e}")
    print("Running in simple mode without NLTK...")
    NLTK_AVAILABLE = False

class ChatBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 AI ChatBot - Task 3")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1a1a2e')
        
        # Try to set icon
        try:
            self.root.iconbitmap('chatbot.ico')
        except:
            pass
        
        # Color scheme
        self.colors = {
            'bg_dark': '#1a1a2e',
            'bg_light': '#16213e',
            'bot_msg': '#0f3460',
            'user_msg': '#e94560',
            'accent': '#00b4d8',
            'text_light': '#ffffff',
            'text_dark': '#b0b0b0',
            'sidebar': '#0d1b2a'
        }
        
        # Chat history
        self.chat_history = []
        self.user_name = "User"
        
        # Initialize chatbot engine
        self.chatbot_engine = SimpleChatBotEngine()
        
        # Create GUI
        self.setup_gui()
        
        # Welcome message
        self.add_bot_message("Hello! I'm your AI Assistant. How can I help you today? 🤖")
    
    def setup_gui(self):
        # Create custom fonts
        title_font = tkfont.Font(family="Helvetica", size=20, weight="bold")
        heading_font = tkfont.Font(family="Helvetica", size=14, weight="bold")
        chat_font = tkfont.Font(family="Arial", size=12)
        small_font = tkfont.Font(family="Arial", size=10)
        
        # Header Frame
        header_frame = tk.Frame(self.root, bg=self.colors['accent'], height=100)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Title with emoji
        title_label = tk.Label(header_frame,
                              text="🤖 AI CHATBOT WITH NLP",
                              font=title_font,
                              bg=self.colors['accent'],
                              fg='white',
                              pady=20)
        title_label.pack(side=tk.LEFT, padx=30)
        
        # Status indicator
        self.status_label = tk.Label(header_frame,
                                    text="● Online",
                                    font=small_font,
                                    bg=self.colors['accent'],
                                    fg='#00ff00')
        self.status_label.pack(side=tk.RIGHT, padx=30)
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left sidebar
        sidebar = tk.Frame(main_container, bg=self.colors['sidebar'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar.pack_propagate(False)
        
        # Sidebar title
        sidebar_title = tk.Label(sidebar,
                                text="CHAT SETTINGS",
                                font=heading_font,
                                bg=self.colors['sidebar'],
                                fg=self.colors['accent'],
                                pady=20)
        sidebar_title.pack()
        
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=20)
        
        # User info section
        user_frame = tk.Frame(sidebar, bg=self.colors['sidebar'], pady=20)
        user_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(user_frame,
                text="Your Name:",
                bg=self.colors['sidebar'],
                fg=self.colors['text_light'],
                font=small_font).pack(anchor='w')
        
        self.user_entry = tk.Entry(user_frame,
                                  font=small_font,
                                  bg=self.colors['bg_light'],
                                  fg=self.colors['text_light'],
                                  insertbackground='white')
        self.user_entry.insert(0, "User")
        self.user_entry.pack(fill=tk.X, pady=(5, 10))
        
        tk.Button(user_frame,
                 text="Update Name",
                 command=self.update_user_name,
                 bg=self.colors['accent'],
                 fg='white',
                 relief=tk.FLAT,
                 padx=10,
                 pady=5).pack()
        
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=20, pady=10)
        
        # Bot personality settings
        personality_frame = tk.Frame(sidebar, bg=self.colors['sidebar'])
        personality_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(personality_frame,
                text="Bot Personality:",
                bg=self.colors['sidebar'],
                fg=self.colors['text_light'],
                font=small_font).pack(anchor='w')
        
        self.personality_var = tk.StringVar(value="Friendly")
        personalities = ["Friendly", "Professional", "Funny", "Technical", "Casual"]
        
        for personality in personalities:
            rb = tk.Radiobutton(personality_frame,
                              text=personality,
                              variable=self.personality_var,
                              value=personality,
                              bg=self.colors['sidebar'],
                              fg=self.colors['text_light'],
                              selectcolor=self.colors['sidebar'],
                              activebackground=self.colors['sidebar'],
                              command=self.change_personality)
            rb.pack(anchor='w')
        
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=20, pady=10)
        
        # Quick questions
        quick_frame = tk.Frame(sidebar, bg=self.colors['sidebar'])
        quick_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(quick_frame,
                text="Quick Questions:",
                bg=self.colors['sidebar'],
                fg=self.colors['text_light'],
                font=small_font).pack(anchor='w')
        
        quick_questions = [
            "Hello!",
            "What is your name?",
            "What can you do?",
            "Tell me a joke",
            "How are you?",
            "What's the weather?",
            "Tell me about Python",
            "Goodbye"
        ]
        
        for question in quick_questions:
            btn = tk.Button(quick_frame,
                          text=question,
                          command=lambda q=question: self.send_quick_question(q),
                          bg=self.colors['bg_light'],
                          fg=self.colors['text_light'],
                          relief=tk.FLAT,
                          padx=10,
                          pady=5,
                          width=20,
                          anchor='w')
            btn.pack(pady=2)
        
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=20, pady=10)
        
        # Action buttons
        action_frame = tk.Frame(sidebar, bg=self.colors['sidebar'])
        action_frame.pack(fill=tk.X, padx=20, pady=10)
        
        buttons = [
            ("💾 Save Chat", self.save_chat, '#00b4d8'),
            ("📤 Export", self.export_chat, '#2ecc71'),
            ("🧹 Clear", self.clear_chat, '#e74c3c'),
            ("ℹ️ Help", self.show_help, '#f39c12'),
            ("📊 Stats", self.show_stats, '#9b59b6')
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(action_frame,
                          text=text,
                          command=command,
                          bg=color,
                          fg='white',
                          relief=tk.RAISED,
                          padx=10,
                          pady=8,
                          width=15)
            btn.pack(pady=5)
        
        # Chat area (right side)
        chat_container = tk.Frame(main_container, bg=self.colors['bg_dark'])
        chat_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(chat_container,
                                                     height=20,
                                                     font=chat_font,
                                                     bg=self.colors['bg_light'],
                                                     fg=self.colors['text_light'],
                                                     insertbackground='white',
                                                     wrap=tk.WORD,
                                                     relief=tk.FLAT)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=(0, 0), pady=(0, 10))
        self.chat_display.config(state=tk.DISABLED)
        
        # Input area
        input_frame = tk.Frame(chat_container, bg=self.colors['bg_dark'])
        input_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Message entry
        self.message_entry = tk.Entry(input_frame,
                                     font=chat_font,
                                     bg=self.colors['bg_light'],
                                     fg=self.colors['text_light'],
                                     insertbackground='white',
                                     relief=tk.SUNKEN,
                                     bd=2)
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.message_entry.bind('<Return>', lambda e: self.send_message())
        self.message_entry.focus_set()
        
        # Send button
        send_btn = tk.Button(input_frame,
                            text="Send ✈️",
                            command=self.send_message,
                            bg=self.colors['accent'],
                            fg='white',
                            font=heading_font,
                            relief=tk.RAISED,
                            padx=20,
                            pady=10)
        send_btn.pack(side=tk.RIGHT)
        
        # Typing indicator
        self.typing_label = tk.Label(chat_container,
                                    text="",
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['accent'],
                                    font=small_font)
        self.typing_label.pack(anchor='w')
    
    def add_message(self, message, sender="Bot", color=None):
        """Add a message to the chat display"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Get timestamp
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        # Configure tag for message styling
        tag_name = f"msg_{len(self.chat_history)}"
        
        if sender == "Bot":
            bg_color = self.colors['bot_msg']
            fg_color = self.colors['text_light']
            prefix = "🤖 Bot: "
            justify = 'left'
        else:
            bg_color = self.colors['user_msg']
            fg_color = self.colors['text_light']
            prefix = f"👤 {self.user_name}: "
            justify = 'right'
        
        if color:
            bg_color = color
        
        # Configure tag for this message
        self.chat_display.tag_config(tag_name,
                                    background=bg_color,
                                    foreground=fg_color,
                                    justify=justify,
                                    lmargin1=20,
                                    lmargin2=20,
                                    rmargin=20,
                                    spacing1=5,
                                    spacing3=5,
                                    relief=tk.RIDGE,
                                    borderwidth=2)
        
        # Insert message
        self.chat_display.insert(tk.END, f"[{timestamp}] {prefix}\n", tag_name)
        self.chat_display.insert(tk.END, f"{message}\n\n", tag_name)
        
        # Scroll to bottom
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
        # Add to history
        self.chat_history.append({
            'timestamp': timestamp,
            'sender': sender,
            'message': message,
            'user': self.user_name
        })
    
    def add_bot_message(self, message):
        """Add a message from the bot"""
        self.add_message(message, "Bot")
    
    def add_user_message(self, message):
        """Add a message from the user"""
        self.add_message(message, "User")
    
    def update_user_name(self):
        """Update the user's name"""
        new_name = self.user_entry.get().strip()
        if new_name:
            self.user_name = new_name
            messagebox.showinfo("Success", f"Name updated to: {new_name}")
    
    def change_personality(self):
        """Change bot personality"""
        personality = self.personality_var.get()
        self.chatbot_engine.set_personality(personality)
        self.add_bot_message(f"Personality changed to: {personality} mode! 😊")
    
    def send_quick_question(self, question):
        """Send a quick question from sidebar"""
        self.message_entry.delete(0, tk.END)
        self.message_entry.insert(0, question)
        self.send_message()
    
    def simulate_typing(self):
        """Show typing indicator"""
        self.typing_label.config(text="Bot is typing...")
        self.root.update()
    
    def send_message(self):
        """Send a message from the user"""
        message = self.message_entry.get().strip()
        
        if not message:
            return
        
        # Clear input
        self.message_entry.delete(0, tk.END)
        
        # Add user message
        self.add_user_message(message)
        
        # Show typing indicator
        self.simulate_typing()
        
        # Get bot response
        response = self.chatbot_engine.get_response(message)
        
        # Remove typing indicator
        self.typing_label.config(text="")
        
        # Add bot response
        self.add_bot_message(response)
        
        # Auto-learn from conversation
        self.chatbot_engine.learn_from_conversation(message, response)
    
    def save_chat(self):
        """Save chat history to file"""
        try:
            filename = f"chat_history_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(self.chat_history, f, indent=4)
            
            messagebox.showinfo("Success", f"Chat saved to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save chat:\n{str(e)}")
    
    def export_chat(self):
        """Export chat in multiple formats"""
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Export as JSON
            json_file = f"chat_export_{timestamp}.json"
            with open(json_file, 'w') as f:
                json.dump(self.chat_history, f, indent=4)
            
            # Export as TXT
            txt_file = f"chat_export_{timestamp}.txt"
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("CHAT CONVERSATION EXPORT\n")
                f.write("=" * 60 + "\n\n")
                for msg in self.chat_history:
                    f.write(f"[{msg['timestamp']}] {msg['sender']}: {msg['message']}\n")
                f.write("\n" + "=" * 60 + "\n")
            
            messagebox.showinfo("Export Complete",
                              f"Chat exported in 2 formats:\n\n"
                              f"1. 📄 {json_file}\n"
                              f"2. 📝 {txt_file}")
        
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export:\n{str(e)}")
    
    def clear_chat(self):
        """Clear the chat history"""
        if messagebox.askyesno("Clear Chat", "Are you sure you want to clear the chat history?"):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state=tk.DISABLED)
            self.chat_history = []
            self.add_bot_message("Chat cleared! How can I help you today? 🧹")
    
    def show_help(self):
        """Show help information"""
        help_text = """
🤖 AI CHATBOT HELP GUIDE

📌 HOW TO USE:
1. Type your message in the input box
2. Press Enter or click Send
3. Use Quick Questions for common queries
4. Change bot personality from sidebar

💡 FEATURES:
- Natural Language Processing (NLP)
- Multiple personality modes
- Conversation learning
- Chat history saving
- Export in multiple formats
- Quick question buttons

🎯 SUGGESTED TOPICS:
- Greetings (hello, hi, hey)
- Ask about capabilities
- Tell me a joke
- Ask about Python/AI
- Weather queries
- General knowledge

⚙️ TIPS:
- Be specific with questions
- Use proper grammar
- Try different personalities
- Save important conversations
        """
        
        # Create help window
        help_window = tk.Toplevel(self.root)
        help_window.title("ChatBot Help")
        help_window.geometry("500x600")
        help_window.configure(bg=self.colors['bg_dark'])
        
        help_text_widget = scrolledtext.ScrolledText(help_window,
                                                    font=("Arial", 11),
                                                    bg=self.colors['bg_light'],
                                                    fg=self.colors['text_light'],
                                                    wrap=tk.WORD)
        help_text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        help_text_widget.insert(1.0, help_text)
        help_text_widget.config(state=tk.DISABLED)
    
    def show_stats(self):
        """Show chat statistics"""
        total_messages = len(self.chat_history)
        user_messages = sum(1 for msg in self.chat_history if msg['sender'] == 'User')
        bot_messages = total_messages - user_messages
        
        if total_messages > 0:
            user_percent = (user_messages / total_messages) * 100
            bot_percent = (bot_messages / total_messages) * 100
        else:
            user_percent = bot_percent = 0
        
        stats_text = f"""
📊 CHAT STATISTICS

Total Messages: {total_messages}
User Messages: {user_messages} ({user_percent:.1f}%)
Bot Messages: {bot_messages} ({bot_percent:.1f}%)

Current Personality: {self.personality_var.get()}
User Name: {self.user_name}

💭 CONVERSATION INSIGHTS:
- {'Active conversation' if total_messages > 10 else 'Getting started'}
- {'Learning from patterns' if user_messages > 5 else 'Ready to learn'}
- {'Multiple topics covered' if total_messages > 20 else 'Exploring capabilities'}

🎯 TIP: Keep chatting to improve the bot's responses!
        """
        
        messagebox.showinfo("Chat Statistics", stats_text)


class SimpleChatBotEngine:
    """Simple chatbot engine without NLTK dependency"""
    
    def __init__(self):
        self.personality = "Friendly"
        self.conversation_history = []
        self.setup_knowledge_base()
    
    def setup_knowledge_base(self):
        """Setup chatbot knowledge base"""
        self.knowledge_base = {
            'greeting': {
                'patterns': ['hello', 'hi', 'hey', 'good morning', 'good evening', 'good afternoon'],
                'responses': {
                    'Friendly': ["Hello! How can I assist you today? 😊", "Hi there! What can I do for you? 🌟"],
                    'Professional': ["Hello. How may I assist you?", "Good day. What can I help you with?"],
                    'Funny': ["Hey there! Ready for some fun? 😄", "Hello! Let's have an awesome chat! 🎉"],
                    'Technical': ["System online. How can I assist? 🤖", "Hello user. State your query."],
                    'Casual': ["Hey! What's up? 👋", "Yo! How's it going?"]
                }
            },
            'farewell': {
                'patterns': ['bye', 'goodbye', 'see you', 'quit', 'exit', 'talk later'],
                'responses': {
                    'Friendly': ["Goodbye! Have a great day! 🌈", "See you later! Come back anytime! 👋"],
                    'Professional': ["Thank you for chatting. Goodbye.", "Session ending. Have a productive day."],
                    'Funny': ["Bye bye! Don't forget to smile! 😁", "See ya! Would you like a joke before you go?"],
                    'Technical': ["Session terminated. Shutting down.", "Logging off. Goodbye."],
                    'Casual': ["Catch you later! ✌️", "Peace out! 🕶️"]
                }
            },
            'thanks': {
                'patterns': ['thank you', 'thanks', 'appreciate it', 'thank you so much'],
                'responses': {
                    'Friendly': ["You're welcome! Happy to help! 😊", "Anytime! Glad I could assist! 🌟"],
                    'Professional': ["You're welcome. Is there anything else?", "My pleasure to assist."],
                    'Funny': ["No problemo! 😎", "You're welcome! That's what I'm here for! 🤖"],
                    'Technical': ["Acknowledgement received. Query resolved.", "Assistance provided. Next task?"],
                    'Casual': ["No worries! 👍", "Sure thing! 😄"]
                }
            },
            'name': {
                'patterns': ['what is your name', 'who are you', 'your name', 'what should i call you'],
                'responses': {
                    'Friendly': ["I'm ChatBot, your friendly AI assistant! 🤖", "You can call me ChatBot! Nice to meet you! 😊"],
                    'Professional': ["I am ChatBot, an AI assistant designed to help with queries."],
                    'Funny': ["I'm ChatBot, but you can call me AwesomeBot! 😎", "I go by many names, but ChatBot works! 🤪"],
                    'Technical': ["Designation: ChatBot v3.0. Function: AI assistant.", "Identity: ChatBot. Purpose: Query resolution."],
                    'Casual': ["I'm ChatBot, your digital buddy! 👋", "Name's ChatBot! What's yours?"]
                }
            },
            'capabilities': {
                'patterns': ['what can you do', 'help', 'features', 'capabilities', 'abilities'],
                'responses': {
                    'Friendly': ["I can help with: \n• Answering questions\n• Having conversations\n• Telling jokes\n• Providing information\n• Learning from our chat! 🌟"],
                    'Professional': ["Capabilities include:\n- Query resolution\n- Information provision\n- Conversation management\n- Data processing"],
                    'Funny': ["I can:\n• Chat with awesome people like you! \n• Tell hilarious jokes \n• Answer questions (sometimes seriously) \n• Basically, be your digital friend! 😄"],
                    'Technical': ["Functions: \n1. NLP processing\n2. Pattern matching\n3. Response generation\n4. Learning algorithms"],
                    'Casual': ["I can chat about stuff, answer questions, tell jokes, and just hang out! 😎"]
                }
            },
            'joke': {
                'patterns': ['tell me a joke', 'joke', 'make me laugh', 'funny'],
                'responses': {
                    'Friendly': ["Why don't scientists trust atoms?\nBecause they make up everything! 😄", 
                               "What do you call a fake noodle?\nAn impasta! 🤣"],
                    'Professional': ["I appreciate humor but my primary function is assistance. However: Why did the computer go to the doctor? It had a virus!"],
                    'Funny': ["Why don't eggs tell jokes?\nThey'd crack each other up! 🥚😂",
                            "I told my wife she was drawing her eyebrows too high.\nShe looked surprised! 🤨"],
                    'Technical': ["Binary joke: There are 10 types of people in the world: those who understand binary and those who don't."],
                    'Casual': ["Why did the scarecrow win an award?\nHe was outstanding in his field! 🌾😄"]
                }
            },
            'python': {
                'patterns': ['python', 'programming', 'code', 'developer', 'coding'],
                'responses': {
                    'Friendly': ["Python is amazing! It's great for AI, data science, and web development! 🐍✨", 
                               "I love Python! It's so readable and powerful. Perfect for beginners and experts!"],
                    'Professional': ["Python is a high-level, interpreted programming language known for its simplicity and versatility in various domains."],
                    'Funny': ["Python? More like Py-fun! 🐍😄 It's the language that's taking over the world, one indentation at a time!"],
                    'Technical': ["Python: Interpreted, high-level, general-purpose. Key features: dynamic typing, garbage collection, extensive libraries."],
                    'Casual': ["Python's cool! Easy to learn, powerful to use. Great for everything from web apps to AI! 👨‍💻"]
                }
            },
            'weather': {
                'patterns': ['weather', 'temperature', 'forecast', 'rain', 'sunny'],
                'responses': {
                    'Friendly': ["I'd love to tell you about weather, but I don't have real-time data. You might want to check a weather app! 🌤️"],
                    'Professional': ["For accurate weather information, please consult meteorological services or weather APIs."],
                    'Funny': ["If I could predict weather, I'd be a millionaire! But seriously, check your weather app! ⛈️😄"],
                    'Technical': ["Weather queries require real-time data access. Suggest using OpenWeatherMap API or similar services."],
                    'Casual': ["Weather talk? I'm more of a chat bot than a weather bot! 🌦️😅"]
                }
            },
            'internship': {
                'patterns': ['internship', 'project', 'task', 'assignment', 'college'],
                'responses': {
                    'Friendly': ["Internships are awesome for learning! Working on real projects helps build your skills and portfolio! 🎓💼"],
                    'Professional': ["Internships provide practical industry experience and enhance employability through hands-on projects."],
                    'Funny': ["Internships: Where you get coffee and learn stuff! Just kidding, they're great for experience! ☕😄"],
                    'Technical': ["Internships offer practical application of theoretical knowledge in professional environments."],
                    'Casual': ["Internship projects? Cool! Great way to learn real-world skills! 👨‍🎓"]
                }
            },
            'ai': {
                'patterns': ['artificial intelligence', 'ai', 'machine learning', 'ml', 'neural network'],
                'responses': {
                    'Friendly': ["AI is fascinating! It's changing the world in amazing ways. I'm an example of AI in action! 🤖✨"],
                    'Professional': ["Artificial Intelligence involves creating systems that perform tasks requiring human intelligence."],
                    'Funny': ["AI? That's me! Well, a simple version. Don't worry, I'm not planning world domination... yet! 😄"],
                    'Technical': ["AI: Field of computer science focused on creating intelligent machines that mimic human cognitive functions."],
                    'Casual': ["AI is pretty cool stuff! It's everywhere these days - from chatbots to self-driving cars! 🚗"]
                }
            }
        }
    
    def set_personality(self, personality):
        """Set chatbot personality"""
        self.personality = personality
    
    def get_response(self, user_input):
        """Get response for user input"""
        user_input = user_input.lower()
        
        # Check for special commands
        if user_input in ['quit', 'exit', 'bye', 'goodbye']:
            return self.get_random_response('farewell')
        
        # Check for greeting
        if any(word in user_input for word in ['hello', 'hi', 'hey']):
            return self.get_random_response('greeting')
        
        # Check for thanks
        if any(word in user_input for word in ['thank', 'thanks']):
            return self.get_random_response('thanks')
        
        # Check for joke request
        if any(word in user_input for word in ['joke', 'funny', 'laugh']):
            return self.get_random_response('joke')
        
        # Simple pattern matching
        for intent, data in self.knowledge_base.items():
            for pattern in data['patterns']:
                if pattern in user_input:
                    return self.get_random_response(intent)
        
        # Fallback responses based on personality
        fallback_responses = {
            'Friendly': [
                "That's interesting! Tell me more about that! 😊",
                "I'm not sure I understand completely. Could you rephrase?",
                "That's a great point! What else would you like to know?",
                "I'm learning from our conversation! Could you ask something else?"
            ],
            'Professional': [
                "Could you please rephrase your question?",
                "I need more context to provide an accurate response.",
                "That query requires additional information.",
                "Please clarify your statement for better assistance."
            ],
            'Funny': [
                "Hmm, my circuits are buzzing on that one! Could you try again? 🤔",
                "Even AI gets confused sometimes! What did you mean? 😄",
                "I need a software update for that question! Try asking differently!",
                "My humor circuits are active, but my understanding circuits need tuning!"
            ],
            'Technical': [
                "Query not recognized in current knowledge base.",
                "Insufficient data for meaningful response.",
                "Parameter undefined. Please specify query parameters.",
                "Input does not match any known patterns."
            ],
            'Casual': [
                "Cool question! But I'm not sure about that one. 😅",
                "Hmm, that's beyond my pay grade! Try something else?",
                "I'm drawing a blank on that one! What else you got?",
                "Not my area of expertise, but I'm happy to chat about other stuff!"
            ]
        }
        
        return random.choice(fallback_responses[self.personality])
    
    def get_random_response(self, intent):
        """Get random response for given intent based on personality"""
        responses = self.knowledge_base[intent]['responses'][self.personality]
        return random.choice(responses)
    
    def learn_from_conversation(self, user_input, bot_response):
        """Learn from conversation patterns"""
        self.conversation_history.append({
            'user': user_input,
            'bot': bot_response,
            'timestamp': datetime.datetime.now().isoformat()
        })
        
        # Keep only last 100 conversations
        if len(self.conversation_history) > 100:
            self.conversation_history.pop(0)


def main():
    """Main function to run the chatbot"""
    print("=" * 70)
    print("🤖 AI CHATBOT WITH NLP - TASK 3")
    print("=" * 70)
    print("\nFeatures:")
    print("1. 🎨 Attractive GUI with Tkinter")
    print("2. 🧠 Intelligent conversation")
    print("3. 🎭 Multiple personality modes")
    print("4. 💬 Interactive chat interface")
    print("5. 💾 Save and export conversations")
    print("6. ⚡ Quick question buttons")
    print("=" * 70)
    
    # Create and run application
    root = tk.Tk()
    app = ChatBotGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()