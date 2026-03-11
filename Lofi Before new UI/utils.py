import json
from difflib import get_close_matches
import random
import spacy
from fuzzywuzzy import fuzz

nlp = spacy.load("en_core_web_sm")

def is_hinglish(text: str) -> bool:
    hindi_words = {"kisliye","kya","khana","patakha","chand","pyaar","college","kursi","naya","roza","vaise","nahi","dost","mujhe",
    "tujhe","hai", "ka", "ke", "ki", "ko", "mein", "se", "kar", "karne", "nahi", "ho", "to", "aur", "bhi", "kyun", "", "kyon", "", "hain", "ab", "bata", "ho", "hum", "tum", "kaise", "jab", "jaise", "agar", "ek", "do", "teen", "char", "paanch", "chhe", "saat", "aath", "nau", "das", "barah", "terah", 
    "chaudah", "pandrah", "solah", "satrah", "atharah", "unnis", "bees", "tees", "chaubees", "pachees", "chhabbis", "sattar", "asi", "nabbe", "so", "ek", "do", "teen", "char", "paanch", "chhah", "saat", "aath", "nau", "das", "gyarah", "baar", "baar", "kab", "kaha", "kaise", "kyon", "kaun", "kahaan", 
    "", "kiske", "kiski", "kiska", "kisko", "kis", "haan", "", "jis", "jise", "jiska", "jisko", "jo", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan","wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote",
    "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", 
    "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", "", 
    "diwali", "holi", "ramzan", "", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan","nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan","puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami", "chacha", "chachi", "phupha","phuphi", "bua", "kaka", "kaki", "", "", "mohabbat", "shadi", "biwi", "pati", "bacha", "bachi", "ladka", "", "", "", "gham", "", "", "sochna", "jaanna", 
    "dekhte", "sunte", "padhte", "likhte", "gaaate", "naachte", "kudte", "kaante", "phool", "mitti", "paani", "aasman", "zameen", "hawa", "dharti", "surya", "", "taara", "ratri", "din", "saal", "mahina", "hafte", "din", 
    "subah", "shaam", "dopahar", "raat", "kal", "aaj", "parson", "kaun", "kahan", "kaise", "kyun", "", "kis", "kiska", "kisko", "kiski", "kaunsa", "kaunsi", "kaunse", "kitna", "kitne", "kaise", "kyun", "kab", "kahan", "kaise", "", "", "kyon", "kab", "kahan", 
    "kaise", "", "kiske", "kiski", "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote", "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar",
    "shaam", "raat", "din", "sab", "kuch", "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", 
    "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar","raasta", "bus", "train", "", "diwali", "holi", "ramzan", "", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan", "nak", 
    "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami", "chacha", "chachi", "phupha", 
    "phuphi", "bua", "kaka", "kaki", "", "", "mohabbat", "shadi", "biwi", "pati", "bacha", "bachi", "ladka", "", "", "", "", "", "", "pass", "", "", "", "gham", "", "", "sochna", "jaanna", "dekhte", "sunte", "padhte", "likhte", "gaaate", "naachte", "kudte", "kaante", "phool", "mitti", "paani", 
    "aasman", "zameen", "hawa", "dharti", "surya", "", "taara", "ratri", "din", "saal", "mahina", "hafte", "din", "subah", "shaam", "dopahar", "raat", "kal", "aaj", "parson", "kaun", "kahan", "kaise", "kyun", 
    "", "kis", "kiska", "kisko", "kiski", "kaunsa", "kaunsi", "kaunse", "kitna", "kitne", "kaise", "kyun", "kab", "kahan", "kaise", "", "", "kyon", "kab", "kahan", "kaise", "", "kiske", "kiski", "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", 
    "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote", "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", "tez", 
    "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", "", "diwali", "holi", "ramzan", "", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan", "nak", 
    "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani","mama", "mami", "chacha", "chachi", "phupha", "phuphi", "bua", "kaka", "kaki",
    "","", "mohabbat", "shadi", "biwi","pati", "bacha", "bachi", "ladka", "", "", "", "","", "", "pass", "","", "", "gham", "","", "sochna", "jaanna", "dekhte", "sunte", "padhte","likhte", "gaaate","naachte", "kudte", "kaante", "phool", "mitti", "paani", "aasman", "zameen", "hawa", "dharti", "surya", "", "taara", "ratri", "din", "saal", "mahina", "hafte", 
    "din", "subah", "shaam", "dopahar",    "raat", "kal", "aaj", "parson", "kaun", "kahan", "kaise", "kyun", "", "kis", "kiska", "kisko", "kiski", "kaunsa", "kaunsi", "kaunse", "kitna", "kitne", "kaise", "kyun", 
    "kab", "kahan", "kaise", "", "", "kyon", "kab", "kahan", "kaise", "", "kiske", "kiski", "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote", "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", 
    "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", 
    "", "diwali", "holi", "ramzan", "", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan", "nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", 
    "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami", "chacha", "chachi", "phupha", "phuphi", "bua", "kaka", "kaki", "", "", "mohabbat", "shadi", "biwi", 
    "pati", "bacha", "bachi", "ladka", "", "", "", "gham", "","", "sochna","jaanna", "dekhte", "sunte", "padhte", "likhte", "gaaate", "naachte", "kudte", "kaante", "phool", "mitti", "paani", "aasman", "zameen", "hawa", "dharti", 
    "surya", "", "taara", "ratri", "din", "saal", "mahina", "hafte", "din", "subah", "shaam", "dopahar", "raat", "kal", "aaj", "parson", "kaun", "kahan", "kaise", "kyun", "", "kis", "kiska", "kisko", "kiski", "kaunsa", "kaunsi", "kaunse", 
    "kitna", "kitne","kaise", "kyun", "kab", "kahan","kaise", "", "", "kyon", "kab", "kahan", "kaise", "", "kiske", "kiski", "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar","peena", "", "sote", "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", 
    "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho","deko", "kharidna", "bikri", "garam", "thanda", "bada", 
    "chhota", "mehnga", "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", "", "diwali", "holi", "ramzan", "", "purana", "", "namaaz", "haath", "paon",    "aankh", "kaan", "nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja","mandir", "masjid", "church", "dharm", 
    "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami","chacha", "chachi", "phupha", "phuphi", "bua", "kaka", "kaki", "", "", "mohabbat", "shadi", "biwi", "pati", "bacha", "bachi", "ladka",  
    "", "sote", "uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch",     "kuchh", "aur",    "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", 
    "sasta", "", "tez", "dhyaan",    "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train","", "diwali", "holi", "ramzan","", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan", "nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", 
    "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "likho", "padho", "deko", "kharidna","bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook","bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", "", "diwali", "holi", "ramzan", "", "purana", 
    "", "namaaz","haath", "paon", "aankh", "kaan", "nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami", "chacha", "chachi", "phupha", "phuphi", "bua", "kaka", 
    "kaki", "", "", "mohabbat", "shadi", "biwi", "pati", "bacha", "bachi", "ladka", "", "", "", "", "", "", "pass", "", "", "", "gham", "", "", "sochna", "jaanna", "dekhte", "sunte", "padhte", "likhte", "gaaate", "naachte", "kudte", "kaante", "phool", "mitti", "paani", "aasman", "zameen", "hawa", "dharti", "surya", "", "taara", "ratri", "din", "saal","mahina", "hafte", 
    "din", "subah", "shaam", "dopahar", "raat", "kal", "aaj", "parson","kaun", "kahan", "kaise", "kyun", "", "kis", "kiska", "kisko", "kiski", "kaunsa","kaunsi", "kaunse", "kitna", "kitne", "kaise", "kyun","kab", "kahan", 
    "kaise", "", "", "kyon", "kab", "kahan", "kaise", "", "kiske", "kiski", "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote", "uthate", "jaate", "aate", "hote","aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", "kuchh", "aur", "bhi", "kuchh", 
    "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", 
    "tez", "dhyaan", "dil", "dimag", "", "soch", "jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train", "", "diwali", "holi", "ramzan","", "purana", "", "namaaz", "haath", "paon", "aankh", "kaan", "nak", "munh", "gal", "gala", "", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", 
    "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami","chacha", "chachi", "phupha", "phuphi", "bua", "kaka", "kaki", "", "", "mohabbat", "shadi", "biwi", "pati", "bacha","bachi", "ladka", 
    "pass","gham","sochna", "jaanna", "dekhte", "sunte", "padhte", "likhte", "gaaate","naachte", "kudte", "kaante", "phool", "mitti", "paani", "aasman", "zameen", "hawa", "dharti", "surya", "", "taara", "ratri", "din", "saal", "mahina", "hafte", "din", "subah", "shaam", "dopahar", "raat", "kal", "aaj", "parson","kaun", "kahan", 
    "kaise", "kyun", "kis", "kiska", "kisko", "kiski", "kaunsa", "kaunsi", "kaunse", "kitna", "kitne", "kaise", "kyun", "kab", "kahan","kaise", "", "", "kyon", "kab", "kahan", "kaise", "", "kiske", "kiski", 
    "kiska", "kisko", "kis", "kaafi", "bahut", "thoda", "adha", "poora", "kuchh", "aur", "", "yahaan", "wahaan", "kaam", "gadi", "bimaar", "", "", "", "peena", "", "sote","uthate", "jaate", "aate", "hote", "aaj", "kal", "parson", "din", "raat", "subah", "dopahar", "shaam", "raat", "din", "sab", "kuch", "kuchh", "aur", "bhi", "kuchh", "", "", "", "usko", "mujhko", "tujhko", "hamko", "hamhein", 
    "tumko", "usko", "unhein", "batao", "kaho", "", "likho", "padho", "deko", "kharidna", "bikri", "garam", "thanda", "bada", "chhota", "mehnga", "sasta", "", "tez", "dhyaan", "dil", "dimag", "", "soch","jaan", "bandook", "bomb", "kaam", "paisa", "kutta", "billi", "gaaon", "shahar", "raasta", "bus", "train","diwali","holi", "ramzan","", "purana","", "namaaz", "haath", "paon",
    "aankh", "kaan", "nak", "munh", "gal", "gala", "baal", "daant", "haddi", "khoon", "garam", "thand", "bhagwan", "puja", "mandir", "masjid", "church", "dharm", "sabse", "badi", "", "bahan", "mummy", "papa", "dada", "dadi", "nana", "nani", "mama", "mami", "chacha", "chachi", "phupha", "phuphi", "bua", "kaka", "kaki", "mohabbat", "shadi", "biwi", "pati", "bacha", "bachi", "ladka", 
    "pass", "ladki", "sunao", "khushi", "gham", "dukh", "samajhna", "sochna", "jaanna", "dekhte", "sunte", "padhte", "likhte", "gaaate", "naachte", "kudte", "kaante", "phool", "kisliye","kya","khana","patakha","chand","pyaar","college","kursi","naya","roza","vaise","nahi","dost","mujhe",
    "tujhe","meri","behen","bhai","maza","mazaa","samajh","gali","gaali"}

    english_chars = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()_+{}|:\"<>?-=[]\\;',./`~")
    words = text.lower().split()
    hindi_word_count = sum((1 for word in words if word in hindi_words))
    english_char_count = sum((1 for char in text if char in english_chars))
    total_chars = hindi_word_count + english_char_count
    return hindi_word_count > 0.1 * len(words) and english_char_count > 0.1 * len(text)

def is_abusive(user_input: str) -> bool:
    abusive_words =["lund","lode" , "lole", "chuttad", "jahil", "motherfucker", "sisterfucker",
                    "fuck", "gawar", "unpadh", "dumbfuck", "gand", "gandu"]
    for word in abusive_words:
        if word in user_input.lower():
            return True
    return False

def extract_name_and_age(user_input: str) -> tuple[str, int]:
    doc = nlp(user_input.lower())
    name = None
    age = None

    for token in doc:
        if token.text == "name":
            next_token_index = token.i + 1
            # Skip 'is' token
            if next_token_index < len(doc) and doc[next_token_index].text == 'is':
                next_token_index += 1
            while next_token_index < len(doc) and not doc[next_token_index].is_alpha:
                next_token_index += 1
            if next_token_index < len(doc):
                name = doc[next_token_index].text.capitalize()

        if token.text == "age":
            next_token_index = token.i + 1
            # Skip 'is' token
            if next_token_index < len(doc) and doc[next_token_index].text == 'is':
                next_token_index += 1
            while next_token_index < len(doc) and not doc[next_token_index].text.isdigit():
                next_token_index += 1
            if next_token_index < len(doc):
                age_str = ""
                while next_token_index < len(doc) and doc[next_token_index].text.isdigit():
                    age_str += doc[next_token_index].text
                    next_token_index += 1
                if age_str:
                    age = int(age_str)

    if name is None or age is None:
        raise ValueError("Name or age not found in input.")

    return name, age

def generate_introduction(name: str, age: int) -> str:
    templates = [
        f"Hello, my name is {name} and I am {age} years old.",
        f"My name is {name}. I am {age} years old.",
        f"I'm {name} and I'm {age} years old.",
        f"Hello, I am {name}, and I am {age} years old.",
        f"{name} here. Age? Oh, just {age} years young!",
        f"{name}, age {age}. Pleasure to meet you!",
        f"{name} reporting in at {age} years old!",
        f"Age is just a number! I'm {name}, {age} years young.",
        f"{name} is the name, and {age} is the game!"
    ]
    return random.choice(templates)

def load_knowledge_base(file_path: str) -> dict:
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {"questions": []}
    return data

def save_knowledge_base(file_path: str, data: dict):
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=2)

from difflib import get_close_matches

from difflib import get_close_matches

def find_best_match(user_question: str, questions: list[str]) -> str:
    matches = get_close_matches(user_question, questions, n=1, cutoff=0.8)
    return matches[0] if matches else None


def get_answer_for_question(question: str, knowledge_base: dict) -> str | None:
    for q in knowledge_base["questions"]:
        if q["question"] == question:
            return q["answer"]
    return None

def is_similar(user_input: str, best_match: str) -> bool:
    similarity = fuzz.token_set_ratio(user_input, best_match)
    return similarity >= 85  # Adjust the threshold as needed

def add_new_knowledge(question: str, answer: str, knowledge_base: dict) -> dict:
    knowledge_base["questions"].append({"question": question, "answer": answer})
    return knowledge_base