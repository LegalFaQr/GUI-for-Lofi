import json
import spacy
import os
import ast
import inspect
import re
from utils import (
    is_hinglish, is_abusive, extract_name_and_age, generate_introduction, 
    save_knowledge_base, load_knowledge_base, find_best_match, 
    get_answer_for_question, is_similar, add_new_knowledge
)
from datetime import datetime
from googletrans import Translator
import wolframalpha
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox

# Initialize the spacy model and Translator
nlp = spacy.load("en_core_web_md")
translator = Translator()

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

# Initialize Wolfram Alpha API client with your API key
WOLFRAM_ALPHA_API_KEY = 'HR4UUE-3JKVQT7JUW'  
client = wolframalpha.Client(WOLFRAM_ALPHA_API_KEY)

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
        self.update_chat_display("Lofi: Hello! I'm Lofi, your personal chatbot. How can I assist you today?")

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
        self.update_chat_display(f"{response}")

    def update_chat_display(self, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, message + "\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.yview(tk.END)

    def process_message(self, user_input):
        context = self.context
        knowledge_base = self.knowledge_base
        original_user_input = user_input  # Save original input for learning purposes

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

        # Exit commands
        if user_input_lower in ["stop", "bye", "quit", "end", "finish"]:
            return "It was nice chatting with you! If you need any other help, feel free to ask."
        if user_input_lower in ["khatam", "shukriya", "chalo", "badmei"]:
            return "आपसे बात करके अच्छा लगा! अगर आपको और कोई मदद चाहिए हो तो, मैं यहाँ हूँ :)"

        if is_abusive(user_input):
            return "कृपया सभ्य भाषा का प्रयोग करें! Please speak respectfully!"

        # Extract entities and intents from user_input
        entities, intents = self.extract_entities_intents(user_input)

        # Handle date, time, and day queries
        if "date" in user_input_lower:
            current_date = datetime.now().strftime("%d %B %Y")
            response = f"Today's date is {current_date}."
            return self.translate_response(response)
        
        if "time" in user_input_lower:
            current_time = datetime.now().strftime("%I:%M %p")
            response = f"The current time is {current_time}."
            return self.translate_response(response)
        
        if "day" in user_input_lower:
            current_weekday = datetime.now().strftime("%A")
            response = f"Today is {current_weekday}."
            return self.translate_response(response)

        # Handle Wolfram Alpha queries
        if "calculate" in intents or "compute" in intents or "evaluate" in intents:
            try:
                res = client.query(user_input)
                answer = next(res.results).text
                return self.translate_response(answer)
            except Exception:
                return self.translate_response("Sorry, I couldn't compute that. Could you please rephrase or provide more details?")

        # Handle introduction generation
        if "introduce" in intents or "introduction" in intents:
            try:
                name, age = self.extract_name_and_age(user_input)
                if name:
                    context["name"] = name
                if age:
                    context["age"] = age
                introduction = generate_introduction(name, age)
                return self.translate_response(introduction)
            except ValueError as e:
                return self.translate_response(str(e))

        # Check for user's name and age queries
        if context["name"] and ("what is my name" in user_input_lower or "my name" in user_input_lower):
            response = f"Your name is {context['name']}."
            return self.translate_response(response)
        
        if context["age"] and ("how old am i" in user_input_lower or "my age" in user_input_lower):
            response = f"You are {context['age']} years old."
            return self.translate_response(response)

        # If "Ok" or similar short acknowledgments
        if user_input_lower in ["ok", "okay", "sure", "fine", "alright"]:
            if self.last_question and self.last_response:
                return f"Understood. {self.last_response}"
            else:
                return "Ok!"

        # Find the best match from the knowledge base
        best_match = find_best_match(user_input, [q["question"] for q in knowledge_base.get("questions", [])])

        if best_match and is_similar(user_input, best_match):
            answer = get_answer_for_question(best_match, knowledge_base)
            self.last_question = best_match
            self.last_response = answer
            return self.translate_response(answer)

        # If no match found, initiate learning process
        return self.initiate_learning(original_user_input)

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

    def translate_response(self, response):
        if self.context["language"] != "en":
            try:
                translated = translator.translate(response, dest=self.context["language"])
                response = translated.text
            except Exception as e:
                response = f"Error during translation: {e}"
        return response

    def extract_entities_intents(self, user_input):
        """
        Extracts entities and intents from user input using NLP and custom logic.
        """
        doc = nlp(user_input)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        intents = []

        for token in doc:
            if token.dep_ == "ROOT":
                intents.append(token.lemma_)

        return entities, intents

    def extract_name_and_age(self, user_input):
        """
        Extracts name and age from user input using advanced NLP techniques.
        Supports varied sentence structures and informal language.
        """
        # Initialize variables to store name and age
        name = None
        age = None
        
        # Use Spacy to parse the input
        doc = nlp(user_input)
        
        # Extract name entities (PERSON) from the input
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                name = ent.text
        
        # Use regular expressions to find the age
        age_pattern = re.compile(r'(\b\d{1,2}\b)\s*(years?\s*old|y/o|yo|years)')
        age_match = age_pattern.search(user_input.lower())
        
        if age_match:
            age = int(age_match.group(1))
        
        # Attempt to infer age if directly mentioned as a number without context
        if not age:
            for token in doc:
                if token.like_num and 0 < int(token.text) < 120:  # Consider plausible human age range
                    age = int(token.text)
        
        # If Spacy fails to identify a name, try to find it heuristically
        if not name:
            for token in doc:
                if token.pos_ == "PROPN":  # PROPN stands for proper noun (typically names)
                    name = token.text
                    break

        # Return the extracted name and age
        if name or age:
            return name, age
        else:
            raise ValueError("Could not extract name or age from input.")

    def explain_code(self):
        """
        Explains the code and functionality of the chatbot.
        """
        explanation = """
        I'm a chatbot designed to assist with various tasks. Here's how I work:

        1. **NLP and Spacy**: I use Spacy for Natural Language Processing (NLP) to understand and extract information from your input, such as your name and age.

        2. **Google Translate**: I can translate conversations in various languages using Google Translate.

        3. **Knowledge Base**: I have a knowledge base where I store information. If I don't know the answer to a question, you can teach me, and I'll remember it for future conversations.

        4. **Wolfram Alpha**: I can compute and calculate complex queries using the Wolfram Alpha API.

        5. **Learning**: If I don't know something, I can learn from you. You'll be prompted to teach me, and I'll save this new knowledge.

        6. **GUI**: I have a simple GUI built with Tkinter to interact with you more comfortably.

        I hope this helps you understand how I function! Let me know if you have any more questions.
        """
        return self.translate_response(explanation)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatBotApp(root)
    root.mainloop()
