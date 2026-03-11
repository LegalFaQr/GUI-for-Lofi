import json
import spacy
import os
from datetime import datetime
from googletrans import Translator
from textblob import TextBlob
import wolframalpha
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox
from utils import is_abusive, load_knowledge_base, get_answer_for_question, find_best_match, add_new_knowledge, save_knowledge_base

# Initialize the Spacy model and Translator
nlp_spacy = spacy.load("en_core_web_trf")  # Using transformer-based Spacy model
translator = Translator()

# Initialize Wolfram Alpha API client with your API key
WOLFRAM_ALPHA_API_KEY = 'HR4UUE-3JKVQT7JUW'  
client = wolframalpha.Client(WOLFRAM_ALPHA_API_KEY)

# Memory to store user information
memory = {
    'bot_name': 'Lofi'
}

# Mapping of common language names to ISO 639-1 language codes
language_map = {
    "english": "en",
    "hindi": "hi",
    'arabic': 'ar',
    'bengali': 'bn',
    'chinese': 'zh-cn',
    'chinese (traditional)': 'zh-tw',
    'french': 'fr',
    'german': 'de',
    'gujarati': 'gu',
    'italian': 'it',
    'japanese': 'ja',
    'kannada': 'kn',
    'korean': 'ko',
    'marathi': 'mr',
    'portuguese': 'pt',
    'russian': 'ru',
    'spanish': 'es',
    'tamil': 'ta',
    'telugu': 'te',
    'urdu': 'ur',
    'punjabi': 'pa',
}

# Slang dictionary for handling informal language
slang_dict = {
    "bro": "Hey, what's up?",
    "wth": "I'm not sure what you're asking, can you clarify?",
    "yay": "That sounds exciting!",
    "nah": "Alright, no problem.",
    "nope": "Alright, no problem.",
    "no": "I'm sorry if something's wrong.",
    "yes": "Great! Let's continue.",
    "yum": "That sounds tasty!"
}

class ChatBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lofi Chatbot")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # Initialize context and knowledge base
        self.context = {"name": None, "age": None, "language": "en"}
        self.knowledge_base = load_knowledge_base("knowledge_base.json")
        self.last_question = None
        self.last_response = None

        # Create GUI components
        self.create_widgets()
        self.update_chat_display(f"{memory['bot_name']}: Hello! I'm {memory['bot_name']}, your personal chatbot. How can I assist you today?")

    def create_widgets(self):
        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, state=tk.DISABLED, font=("Helvetica", 12))
        self.chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Frame for entry and send button
        entry_frame = tk.Frame(self.root)
        entry_frame.pack(padx=10, pady=10, fill=tk.X)

        # User input entry box
        self.entry_var = tk.StringVar()
        self.entry_box = tk.Entry(entry_frame, textvariable=self.entry_var, font=("Helvetica", 12))
        self.entry_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,10))
        self.entry_box.bind("<Return>", self.process_input)

        # Send button
        self.send_button = tk.Button(entry_frame, text="Send", width=10, command=self.process_input)
        self.send_button.pack(side=tk.RIGHT)

    def set_language(self, language):
        language = language.lower().strip()
        if language in language_map:
            self.context["language"] = language_map[language]
            return f"Language preference set to {language.capitalize()}."
        else:
            return f"Sorry, I don't recognize the language '{language}'."

    def process_input(self, event=None):
        user_input = self.entry_var.get().strip()
        if not user_input:
            return

        # Display user input in chat
        self.update_chat_display(f"You: {user_input}")
        self.entry_var.set('')  # Clear input box

        # Process the user input
        response = self.process_message(user_input)
        self.update_chat_display(f"{memory['bot_name']}: {response}")

    def update_chat_display(self, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, message + "\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.yview(tk.END)

    def process_message(self, user_input):
        context = self.context
        original_user_input = user_input  # Save original input for learning purposes

        # Handle slang and informal phrases
        if user_input.lower() in slang_dict:
            return slang_dict[user_input.lower()]

        # Detect filler words and respond accordingly
        fillers = ["umm", "uhh", "ohh", "hmm", "ahh"]
        if user_input.lower() in fillers:
            return "I see, take your time. How can I assist you?"

        # Add detection for more conversational acknowledgments
        acknowledgments = ["ok", "okay", "sure", "fine", "alright", "yep", "yeah", "got it"]
        if user_input.lower() in acknowledgments:
            if self.last_question and self.last_response:
                return f"Understood. {self.last_response}"
            else:
                return "Ok!"

        # Check for greetings and common phrases
        if user_input.lower() in ["hi", "hello", "hey", "what's up", "howdy"]:
            return f"Hello! How can I help you today?"

        if user_input.lower() in ["what is your name?", "who are you?"]:
            return f"My name is {memory['bot_name']}. I'm here to assist you!"

        # Check if the user wants to ask about the bot's own code
        if "what can you do" in user_input.lower() or "explain your code" in user_input.lower():
            return self.explain_code()

        # Check for language setting
        if "set language to" in user_input.lower():
            language = user_input.lower().split("set language to")[1].strip()
            return self.set_language(language)

        # Translate user input to English if necessary
        if context["language"] != "en":
            try:
                translated = translator.translate(user_input, dest="en")
                user_input = translated.text
            except Exception as e:
                return f"Error during translation: {e}"

        # Normalize user input
        user_input_lower = user_input.lower()

        # Check for date, time, and day queries
        if "date" in user_input_lower:
            current_date = datetime.now().strftime("%d %B %Y")
            return f"Today's date is {current_date}."
        if "time" in user_input_lower:
            current_time = datetime.now().strftime("%I:%M %p")
            return f"The current time is {current_time}."
        if "day" in user_input_lower:
            current_weekday = datetime.now().strftime("%A")
            return f"Today is {current_weekday}."

        # Exit commands
        if user_input_lower in ["stop", "bye", "quit", "end", "finish"]:
            return "It was nice chatting with you! If you need any other help, feel free to ask."
        if user_input_lower in ["khatam", "shukriya", "chalo", "badmei"]:
            return "आपसे बात करके अच्छा लगा! अगर आपको और कोई मदद चाहिए हो तो, मैं यहाँ हूँ :)"

        if is_abusive(user_input):
            return "कृपया सभ्य भाषा का प्रयोग करें! Please speak respectfully!"

        # Handle Wolfram Alpha queries
        if "calculate" in user_input_lower or "compute" in user_input_lower or "evaluate" in user_input_lower:
            return self.calculate_response(user_input)

        # Handle introduction generation
        if "introduce" in user_input_lower or "introduction" in user_input_lower:
            return self.generate_introduction(user_input)

        # Find the best match from the knowledge base
        best_match = find_best_match(user_input, [q["question"] for q in self.knowledge_base.get("questions", [])])
        if best_match:
            response = get_answer_for_question(best_match, self.knowledge_base)
            if response:
                self.last_question = best_match
                self.last_response = response
                return self.translate_response(response)

        # Handle name-related interactions
        name_response = self.remember_name(user_input)
        if name_response:
            return name_response

        # If no known response, initiate learning process
        return self.initiate_learning(original_user_input)

    def analyze_sentiment(self, user_input):
        # Analyze sentiment using TextBlob
        analysis = TextBlob(user_input)
        sentiment = analysis.sentiment.polarity
        if sentiment > 0:
            return "You seem to be in a good mood!"
        elif sentiment < 0:
            return "I'm sorry if something's bothering you."
        else:
            return "I'm here to listen."

    def initiate_learning(self, user_question):
        prompt_message = "I don't know the answer to that question. Would you like to teach me?"
        if self.context["language"] != "en":
            prompt_message = translator.translate(prompt_message, dest=self.context["language"]).text

        # Ask user if they want to teach the bot
        should_learn = messagebox.askyesno("Teach Lofi", prompt_message)

        if should_learn:
            # Prompt user to enter the correct answer
            answer_prompt = "Please provide the correct answer:"
            if self.context["language"] != "en":
                answer_prompt = translator.translate(answer_prompt, dest=self.context["language"]).text

            user_answer = simpledialog.askstring("Teach Lofi", answer_prompt)
            
            if user_answer:
                add_new_knowledge(user_question, user_answer, self.knowledge_base)
                save_knowledge_base("knowledge_base.json", self.knowledge_base)
                return self.translate_response("Thank you! I've learned something new.")
            else:
                return self.translate_response("No answer provided. That's okay!")
        else:
            return self.translate_response("Alright, feel free to ask me something else!")

    def calculate_response(self, user_input):
        try:
            res = client.query(user_input)
            answer = next(res.results).text
            return self.translate_response(answer)
        except Exception:
            return self.translate_response("Sorry, I couldn't compute that. Could you please rephrase or provide more details?")

    def remember_name(self, user_input):
        doc = nlp_spacy(user_input)
        name = None

        # Attempt to extract name using Spacy
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                name = ent.text
                break

        # Fallback to pattern matching if Spacy fails
        if not name and "my name is" in user_input.lower():
            name = user_input.lower().split("my name is")[-1].strip().capitalize()

        if name:
            memory['user_name'] = name
            return f"Nice to meet you, {name}!"

        if "what is my name" in user_input.lower():
            if 'user_name' in memory:
                return f"Your name is {memory['user_name']}."
            else:
                return "I don't know your name yet. What is your name?"

        return None

    def generate_introduction(self, user_input):
        name = memory.get('user_name', "I don't know your name yet. What is your name?")
        age = memory.get('user_age', "You haven't told me your age yet.")
        return f"Hello, my name is {name} and I am {age} years old."

    def translate_response(self, response):
        if self.context["language"] != "en":
            try:
                translated = translator.translate(response, dest=self.context["language"])
                response = translated.text
            except Exception as e:
                response = f"Error during translation: {e}"
        return response

    def explain_code(self):
        explanation = """
        I'm a chatbot designed to assist with various tasks. Here's how I work:

        1. NLP and Spacy: I use Spacy for Natural Language Processing (NLP) to understand and extract information from your input, such as your name and age.

        2. Google Translate: I can translate conversations in various languages using Google Translate.

        3. Knowledge Base: I have a knowledge base where I store information. If I don't know the answer to a question, you can teach me, and I'll remember it for future conversations.

        4. Wolfram Alpha: I can compute and calculate complex queries using the Wolfram Alpha API.

        5. Learning: If I don't know something, I can learn from you. You'll be prompted to teach me, and I'll save this new knowledge.

        6. GUI: I have a simple GUI built with Tkinter to interact with you more comfortably.

        I hope this helps you understand how I function! Let me know if you have any more questions.
        """
        return self.translate_response(explanation)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatBotApp(root)
    root.mainloop()
