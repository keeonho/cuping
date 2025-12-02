import logging
import random
from telegram import InlineQueryResultArticle, InputTextMessageContent, Update
from telegram.ext import Application, InlineQueryHandler, CommandHandler, ContextTypes
import re

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class CupingTranslator:
    def __init__(self):
        # Font mapping yang lebih variatif - SETIAP HURUF PAKAI FONT CUPING
        self.font_map = {
            'a': ['α', 'ᥲ', 'ɑ', 'а'], 'b': ['ϐ', 'ᑲ'], 'c': ['ɕ', 'ᥴ', '𝗰'], 
            'd': ['ⅾ', 'ძ', 'Ꮷ'], 'e': ['ᧉ', 'ᥱ', 'е'], 'f': ['f', 'ᖴ', 'ƒ'], 
            'g': ['ɡ', 'ᶃ', '𝗀'], 'h': ['h', 'һ', 'ℎ'], 'i': ['ⅰ', 'і', '𝗂'], 
            'j': ['ʝ', 'ȷ', '𝗃'], 'k': ['k', '𝗄', '𝓴'], 'l': ['ߊ', 'ᥣ', 'ⅼ'], 
            'm': ['𑜀', 'm', '𝗆'], 'n': ['ი', 'ᥒ', '𝗇'], 'o': ['ᜊ', '᥆', '𝗈'], 
            'p': ['℘', '⍴', '𝗉'], 'q': ['q', 'ᑫ', '𝗊'], 'r': ['r', 'ɾ', '𝗋'], 
            's': ['꯱', '𝗌', 'ѕ'], 't': ['t', '𝗍'], 'u': ['u', 'ᥙ', '𝗎'], 
            'v': ['ѵ', 'Ꮙ', '𝗏'], 'w': ['ω', 'ᥕ', '𝗐'], 'x': ['x', '᙭', '𝗑'], 
            'y': ['ყ', 'у', '𝗒'], 'z': ['ʑ', 'ᤁ', '𝗓']
        }
        
        # Word dictionary yang lebih natural dan advanced - SEMUA KATA PAKAI FONT CUPING
        self.word_dict = {
            'aku': 'αthu', 'kamu': 'thαᜊu', 'juga': 'ʝʝuωɡα',
            'lagi': 'ߊߊαωɡⅰ', 'lucu': 'ߊuω꯱꯱ყuu', 'love you': 'ߊωuϐϐყuu',
            'kangen': 'thαωიᧉი', 'tidak': 'ttωⅰⅾαk', 'gak': 'ttωⅰⅾαk',
            'cium': 'thⅰuᜊ', 'peluk': '℘ωᧉყuk', 'dusel': 'ⅾuuɕᧉߊߊ',
            'adek': 'αⅾᧉ ϐϐωαყⅰ', 'bayi': 'αⅾᧉ ϐϐωαყⅰ', 'nunduk': 'იωuიⅾuk',
            'sering': 'ɕωᧉߊⅰიɡ', 'mau': 'ᜊαωu', 'jangan': 'ʝωαიαი', 'boleh': 'ϐωᜊყᧉh',
            'keras': 'kωᧉߊα꯱', 'jelek': 'ʝωᧉყᧉk', 'sorry': '꯱ωᜊߊߊყ', 'maaf': '꯱ωᜊߊߊყ',
            'berisik': 'ϐωᧉყⅰɕⅰk', 'semua': 'ɕωᧉᜊuα', 'sendiri': 'ɕωᧉიⅾⅰrⅰ',
            'gendong': 'ɡωᧉიⅾᜊიɡ', 'baby': 'ϐωαϐყ', 'daddy': 'ⅾωαⅾⅾყ', 'oke': 'ᜊωkᧉყყ',
            'iya': 'ⅰყყα', 'apa': 'α℘ωα', 'yang': 'ყყαი', 'itu': 'ⅰtωu', 'halo': 'hαωᜊᜊ',
            'adik': 'αⅾⅰk ϐωαყⅰ', 'leher': 'ߊᧉhᧉr', 'nutella': 'იutᧉωα',
            'nunggu': 'იuიⅾu', 'loh': 'ߊhᜊω', 'lepas': 'ყᧉ℘α꯱h', 'dulu': 'ⅾuყu', 'besar': 'ϐᧉɕαߊ',
            'tau': 'tαωu', 'lupa': 'ωu℘α', 'bicik': 'ϐⅰɕⅰk', 'takut': 'αtut', 'cerita': 'ɕᧉყⅰtα',
            'marah': 'ᜊαყαh', 'hilang': 'ⅰყαიɡ', 'masih': 'ᜊαɕⅰ', 'ngantuk': 'αიtuk',
            'nanti': 'იαიtωⅰ', 'sini': 'ɕⅰიⅰ', 'mana': 'ᜊωαიα', 'embul': 'ᧉᜊϐωuߊ',
            'terserah': 'ɕᧉߊ꯱ᧉߊαh', 'sayang': 'tαყαიɡ', 'banget': 'αიიᧉt',
            # TAMBAHAN KATA-KATA BARU
            'ya': 'ყყα-!!', 'y': 'ყყ', 'yes': 'ყყᥱ𝗌', 'iya': 'ⅰყყα',
            'bestie': 'ᑲᥱs𝗍іᥱ', 'cantic': 'ᥴαᥒ𝗍іᥴ', 'cammo': 'ᥴαmm᥆', 
            'pastie': '⍴α𝗌𝗍іᥱ', 'dong': 'ძ᥆ᥒg', 'sih': '𝗌іһ', 'nih': 'ᥒіһ',
            'deh': 'ძᥱһ', 'lah': 'ᥣαһ', 'kan': 'kαᥒ', 'tuh': '𝗍ᥙһ',
            'dong': 'ძ᥆ᥒg', 'sih': '𝗌іһ', 'ya': 'ყყα', 'yuk': 'ყᥙk',
            'hayuk': 'һαყᥙk', 'ayok': 'αყ᥆k', 'yoi': 'ყ᥆і',
            'cie': 'ᥴіᥱ', 'wih': 'ᥕіһ', 'waduh': 'ᥕαძᥙһ',
            'aduh': 'αძᥙһ', 'astaga': 'α𝗌𝗍αɡα', 'masyaallah': 'mα𝗌ყααᥣᥣαһ',
            'subhanallah': '𝗌ᥙᑲһαᥒαᥣᥣαһ', 'alhamdulillah': 'αᥣһαmძᥙᥣіᥣᥣαһ',
            'cape': 'ᥴα⍴ᥱ', 'capek': 'ᥴα⍴ᥱk', 'lelah': 'ᥣᥱᥣαһ',
            'lapar': 'ᥣα⍴αɾ', 'haus': 'һαᥙ𝗌', 'ngantuk': 'ᥒɡαᥒ𝗍ᥙk',
            'ngopi': 'ᥒɡ᥆⍴і', 'ngemil': 'ᥒɡᥱmіᥣ', 'mager': 'mαɡᥱɾ',
            'galau': 'ɡαᥣαᥙ', 'baper': 'ᑲα⍴ᥱɾ', 'santai': '𝗌αᥒ𝗍αі',
            'rebahan': 'ɾᥱᑲαһαᥒ', 'malas': 'mαᥣα𝗌', 'semangat': '𝗌ᥱmαᥒɡα𝗍'
        }
        
        # Emoji dan icon lucu yang lebih variatif
        self.cute_emojis = [
            '🥺', '🐰', '🐣', '🍓', '🍭', '🍫', '🍼', '🧸', '🐇', '🍬', '🎀'
        ]
        
        self.kaomoji_emojis = [
            '( ´-｀)', '( ；∀；)', '＼(^^)／', '( ・∀・)',
            '(＃・∀・)', 'o(*｀ω´*)o', '(っ｀Д´)っ･:∴',
            '(‌ ‾᷄⌂‾᷅)‌', '( ˋ-ࡇ-ˊ )', '(´；ω；｀)', '(´･ω･`)',
            '(╥﹏╥)', '(´-﹏-`；)', '(๑•́ ₃ •̀๑)', '(｡•́︿•̀｡)',
            '(〒﹏〒)', '(；一_一)', '(´･_･`)'
        ]
        
        # Variasi sapaan untuk "hi"
        self.hi_variations = [
            "hayyie-!!", "hawoo", "hawwoo", "haii", "heyy", "haloo", 
            "helloo", "hii", "hyy", "hay", "heyyy"
        ]

    def apply_font(self, text):
        """Apply custom font styling dengan variasi - SEMUA TEKS PAKAI FONT CUPING"""
        result = ""
        for char in text:
            if char.lower() in self.font_map:
                variations = self.font_map[char.lower()]
                selected_font = random.choice(variations)
                # Untuk huruf kapital, tetap gunakan font cuping (tidak ada kapital khusus)
                result += selected_font
            else:
                result += char
        return result

    def apply_cuping_style(self, text):
        """Apply advanced cuping styling dengan pattern natural"""
        # Tambahkan stuttering effect (c—cudα)
        if random.random() < 0.4:
            words = text.split()
            if len(words) > 0:
                first_word = words[0]
                if len(first_word) > 2:
                    stuttered = f"{first_word[0]}—{first_word}"
                    words[0] = stuttered
                text = ' '.join(words)
        
        # Tambahkan cute suffix
        cute_suffixes = [' yyα', ' ᧉuიɡɡ ', ' -!! ', '~', '!', '!!']
        if random.random() < 0.6:
            text += random.choice(cute_suffixes)
        
        return text

    def apply_cuping_rules(self, text):
        text = text.lower()
        
        # Ganti kata "ya" dan "y" khusus
        text = re.sub(r'\bya\b', 'ყყα-!!', text)
        text = re.sub(r'\by\b', 'ყყ', text)
        
        # Replace words from dictionary
        for word, replacement in self.word_dict.items():
            if word in text:
                text = re.sub(r'\b' + re.escape(word) + r'\b', replacement, text)
        
        # Untuk SEMUA kata yang tersisa, terapkan font cuping
        words = text.split()
        processed_words = []
        
        for word in words:
            # TERAPKAN FONT CUPING UNTUK SEMUA KATA
            word = self.apply_font(word)
            
            # Add cute effects - doubling consonants
            if len(word) > 2 and word[0].isalpha() and word[0] not in 'aeiou' and random.random() < 0.4:
                word = word[0] + word
            
            processed_words.append(word)
        
        text = ' '.join(processed_words)
        
        # Apply advanced cuping styling
        text = self.apply_cuping_style(text)
        
        # Add emoji atau kaomoji
        if random.random() < 0.9:  # Hampir selalu ada emoji
            if random.random() < 0.6:
                text += f' {random.choice(self.cute_emojis)}'
            else:
                text += f' {random.choice(self.kaomoji_emojis)}'
        
        return text

    def translate_to_cuping(self, text):
        if not text.strip():
            random_hi = random.choice(self.hi_variations)
            return f"{random_hi}!! {random.choice(self.kaomoji_emojis)}"
        
        text_lower = text.lower().strip()
        
        # Special case untuk sapaan
        if text_lower in ['hi', 'hello', 'halo', 'hai', 'hey']:
            random_hi = random.choice(self.hi_variations)
            return f"{random_hi}!! {random.choice(self.cute_emojis)} {random.choice(self.kaomoji_emojis)}"
        
        translated = self.apply_cuping_rules(text)
        return translated

class AlphaWolfTranslator:
    def __init__(self):
        # Mapping pronouns
        self.pronoun_map = {
            'aku': 'alpha', 'saya': 'alpha', 'gw': 'alpha', 'gue': 'alpha',
            'kamu': 'kitten', 'anda': 'kitten', 'lu': 'kitten', 'lo': 'kitten',
            'dia': 'beta', 'mereka': 'the pack', 'kita': 'alpha and kitten',
            'kami': 'alpha and the pack'
        }
        
        # Kata-kata khas alpha wolf
        self.alpha_words = {
            'sayang': 'will protect', 'cinta': 'will claim', 'rindu': 'howls for',
            'marah': 'growls at', 'sedih': 'mourns for', 'senang': 'prowls happily around',
            'baik': 'will guard', 'jahat': 'will hunt', 'cantik': 'moon-blessed',
            'ganteng': 'moon-touched', 'pintar': 'hunt-smart', 'lucu': 'precious',
            'pergi': 'joins the pack', 'tinggal': 'guards the den', 'makan': 'hunts for',
            'minum': 'drinks moonlight', 'tidur': 'rests under the moon'
        }
        
        # Actions dan sounds
        self.wolf_actions = [
            "*growls*", "*howls at the moon*", "*paws the ground*", 
            "*bares teeth*", "*licks snout*", "*ears perk up*",
            "*tail wags*", "*eyes glow red*", "*transforms partially*"
        ]
        
        self.wolf_sounds = [
            "RAWRRR", "AUUUU", "ARRGH", "GRRR", "GHRRR", "BARK", "WOOF",
            "RAWRRR 🐺", "AUUUU 🌕", "ARRGH 🍷", "GRRR ⛓️"
        ]
        
        # Emojis khas alpha wolf
        self.wolf_emojis = ['🐺', '🍷', '🌹', '⛓️', '🚬', '🥀', '🦌', '🩸', '🖤', '🐈', '☠️', '🔥', '🔞', '🍺', '⚔️', '🌕']
        
        # Dramatic phrases
        self.dramatic_phrases = [
            "THIS IS NOT ME...!!", "I TRANSFORMED...!!", "THE MOON CALLS ME...!!",
            "MY WOLF SIDE EMERGES...!!", "THE PACK AWAITS...!!", "FULL MOON TONIGHT...!!"
        ]

    def apply_stutter(self, text):
        """Apply stuttering effect like 'I-IM... T-THIS...'"""
        words = text.split()
        if len(words) > 0 and random.random() < 0.3:
            first_word = words[0]
            if len(first_word) > 2:
                stuttered = f"{first_word[0]}-{first_word.upper()}"
                words[0] = stuttered
        return ' '.join(words)

    def translate_to_alpha_wolf(self, text):
        """Translate normal text to alpha wolf language"""
        if not text.strip():
            return "A-ALPHA... *grows restless* WHERE IS KITTEN? 🐺🍷"
        
        text = text.lower()
        
        # Ganti pronouns
        for word, replacement in self.pronoun_map.items():
            text = re.sub(r'\b' + re.escape(word) + r'\b', replacement, text)
        
        # Ganti kata-kata dengan versi alpha wolf
        for word, replacement in self.alpha_words.items():
            text = re.sub(r'\b' + re.escape(word) + r'\b', replacement, text)
        
        # Tambahkan efek dramatis
        if random.random() < 0.4:
            dramatic = random.choice(self.dramatic_phrases)
            text = f"{dramatic} {text}"
        
        # Apply stutter effect
        if random.random() < 0.3:
            text = self.apply_stutter(text)
        
        # Tambahkan wolf actions
        if random.random() < 0.6:
            action = random.choice(self.wolf_actions)
            text += f" {action}"
        
        # Tambahkan wolf sounds
        if random.random() < 0.5:
            sound = random.choice(self.wolf_sounds)
            text += f" {sound}"
        
        # Tambahkan emojis
        emoji_count = random.randint(1, 3)
        selected_emojis = random.sample(self.wolf_emojis, emoji_count)
        text += ' ' + ''.join(selected_emojis)
        
        # Kapitalisasi untuk dramatic effect
        words = text.split()
        if len(words) > 0:
            words[0] = words[0].upper()
        text = ' '.join(words)
        
        return text

class BTSLanguageTranslator:
    def __init__(self):
        # Pronoun mapping
        self.pronoun_map = {
            'aku': 'ARMY', 'saya': 'ARMY', 'gw': 'ARMY', 'gue': 'ARMY',
            'kamu': 'OPPA', 'anda': 'OPPA', 'lu': 'OPPA', 'lo': 'OPPA',
            'dia': 'BTS MEMBER', 'mereka': 'BTS', 'kita': 'ARMY AND BTS',
            'kami': 'ARMY AND BTS'
        }
        
        # BTS vocabulary
        self.bts_words = {
            'sayang': 'PURPLE YOU', 'cinta': 'I PURPLE YOU', 'rindu': 'MISSING BTS',
            'marah': 'ANNYEONGHASEYO ANGRY', 'sedih': 'BORABAE SAD', 'senang': 'DAECHWITA HAPPY',
            'baik': 'BTS-STYLE GOOD', 'jahat': 'NOT ARMY BEHAVIOR', 'cantik': 'VISUAL OF BTS',
            'ganteng': 'VISUAL KING', 'pintar': 'BRAIN LIKE RM', 'lucu': 'AEGYO LIKE JIMIN',
            'pergi': 'GO TO BTS CONCERT', 'tinggal': 'STAY WITH BTS', 'makan': 'EAT LIKE JIN',
            'minum': 'DRINK WITH SUGA', 'tidur': 'DREAM OF BTS', 'kerja': 'WORK LIKE BTS',
            'main': 'DANCE LIKE J-HOPE', 'nyanyi': 'SING LIKE JUNGKOOK', 'nari': 'DANCE LIKE JIMIN',
            'baca': 'READ LIKE RM', 'tulis': 'WRITE LIKE YOONGI', 'dengar': 'LISTEN TO BTS',
            'lihat': 'WATCH BTS MV', 'belajar': 'LEARN FROM BTS', 'jalan': 'WALK LIKE MODEL TAEHYUNG',
            'halo': 'ANNYEONGHASEYO', 'hi': 'ANNYEONGHASEYO', 'hello': 'ANNYEONGHASEYO',
            'ya': 'YES BTS-STYLE', 'tidak': 'NOT BTS-STYLE', 'oke': 'OKE BORABAE',
            'maaf': 'SORRY BTS-STYLE', 'terima kasih': 'THANKS TO BTS', 'tolong': 'HELP LIKE ARMY'
        }
        
        # BTS members and their characteristics
        self.bts_members = {
            'jin': ['WORLDWIDE HANDSOME', 'KIM SEOKJIN', 'ELDER OF BTS'],
            'suga': ['MIN YOONGI', 'AGUST D', 'CAT-LIKE'],
            'jhope': ['JUNG HOSEOK', 'SUNSHINE', 'DANCE LEADER'],
            'rm': ['KIM NAMJOON', 'LEADER', 'BRAIN'],
            'jimin': ['PARK JIMIN', 'MOCHI', 'AEGYO KING'],
            'taehyung': ['KIM TAEHYUNG', 'V', 'GUCCI MODEL'],
            'jungkook': ['JEON JUNGKOOK', 'GOLDEN MAKNAE', 'BUNNY']
        }
        
        # BTS songs and albums
        self.bts_songs = [
            "DYNAMITE", "BUTTER", "SPRING DAY", "BOY WITH LUV", "FAKE LOVE",
            "BLOOD SWEAT & TEARS", "IDOL", "MIC DROP", "DNA", "SAVE ME",
            "FIRE", "DOPE", "I NEED U", "RUN", "NO MORE DREAM"
        ]
        
        # BTS quotes
        self.bts_quotes = [
            "I PURPLE YOU 😭💜", "LOVE YOURSELF 😭💜", "SPEAK YOURSELF 😭💜",
            "WE ARE BTS! ANNYEONGHASEYO! 😭💜", "BORAHAE 😭💜",
            "ARMY FOREVER 😭💜", "BTS AND ARMY TOGETHER FOREVER 😭💜",
            "YOU ARE MY HOPE 😭💜", "STAY GOLD 😭💜"
        ]

    def add_emoji_to_words(self, text):
        """Add 😭💜 after every word"""
        words = text.split()
        result = []
        for word in words:
            result.append(word + '😭💜')
        return ' '.join(result)

    def translate_to_bts_language(self, text):
        """Translate normal text to BTS ARMY language with 😭💜 after every word"""
        if not text.strip():
            return self.generate_bts_greeting()
        
        original_text = text
        text = text.lower()
        
        # Replace pronouns
        for word, replacement in self.pronoun_map.items():
            text = re.sub(r'\b' + re.escape(word) + r'\b', replacement, text)
        
        # Replace common words with BTS vocabulary
        for word, replacement in self.bts_words.items():
            text = re.sub(r'\b' + re.escape(word) + r'\b', replacement, text)
        
        # Add BTS flavor randomly
        if random.random() < 0.3:
            # Add member mention
            member = random.choice(list(self.bts_members.keys()))
            member_trait = random.choice(self.bts_members[member])
            text += f" LIKE {member.upper()} - {member_trait}"
        
        if random.random() < 0.4:
            # Add song reference
            song = random.choice(self.bts_songs)
            text += f" IN {song} STYLE"
        
        # Add BTS quote
        if random.random() < 0.5:
            quote = random.choice(self.bts_quotes)
            text += f" | {quote}"
        
        # Convert to ALL CAPS
        text = text.upper()
        
        # Add 😭💜 after every word
        text = self.add_emoji_to_words(text)
        
        # Add extra purple emojis at the end
        extra_emojis = '😭💜' * random.randint(2, 4)
        text += ' ' + extra_emojis
        
        return text

    def generate_bts_greeting(self):
        """Generate BTS-themed greeting with 😭💜 after every word"""
        greetings = [
            "ANNYEONGHASEYO ARMY BTS IMNIDA",
            "HELLO ARMY WE PURPLE YOU",
            "BORAHAE ARMY",
            "I PURPLE YOU DEK",
            "WE ARE BTS WE LOVE ARMY"
        ]
        greeting = random.choice(greetings)
        greeting = greeting.upper()
        return self.add_emoji_to_words(greeting) + ' 😭💜'

class RojaliTranslator:
    def __init__(self):
        # HANYA emoji yang ditentukan - digunakan sebagai PEMISAH kata
        self.emojis = [
            '😀', '😃', '😄', '😁', '😆', '😅', '🤣', '😂', '🙂', '🙃', '🫠', '😉', '😊', '😇', '🥰', '😍', '🤩', '😘', '😗', '☺️', '😚', '😙', '🥲', '😋', '😛', '😜', '🤪', '😝', '🤑', '🤗', '🤭', '🫣', '🤫', '🤔', '🫡', '🤐', '🤨', '😐', '😑', '😶', '🫥', '😶‍🌫️', '😏', '😒', '🙄', '😬', '😮‍💨', '🤥', '🫨', '🙂‍↔️', '🙂‍↕️', '😌', '😔', '😬', '🤤', '😴', '🫩', '😷', '🤒', '🤕', '🤢', '🤮', '🤧', '🥵', '🥶', '🥴', '😵', '😵‍💫', '🤯', '🤠', '🥳', '🥸', '😎', '🤓', '🧐', '😕', '😟', '🙁', '😧', '😨', '😰', '😥', '😢', '😭', '😱', '😖', '☹️', '😮', '😯', '😲', '😳', '🥺', '🥹', '😦', '😣', '😞', '😓', '😩', '😫', '🥱', '😤', '😡', '😠', '🤬', '😈', '👿', '💀', '☠️', '💩', '🤡', '👹', '👺', '👻', '👽', '👾', '🤖', '😺', '😸', '😹', '😻', '😼', '😽', '🙀', '😾', '😿', '🙈', '🙉', '🙊', '💋', '👌', '👋', '🤚', '🖐', '✋️', '🖖', '🫱', '🫲', '🫳', '🫴', '🤞', '✌️', '🤏', '👇', '🫰', '🤟', '🤙', '💅', '👶', '🧒', '👦', '👧', '🧑', '👱', '👨', '🧔‍♂️', '🧔‍♀️', '👄', '🫦', '🧑‍🦱', '🧑‍🦳', '🤰', '🫃', '🫄', '🤱', '👨‍🍼', '👩‍🍼', '🧑‍🍼', '👼', '🧑‍🤝‍🧑', '👨‍❤️‍💋‍👨', '👩‍❤️‍💋‍👩', '💏', '👨‍❤️‍👨', '💑'
        ]
        
        # Dictionary untuk typo-style words
        self.typo_dict = {
            'aku': ['aKu', 'AKu', 'aKKu', 'AkU', 'AKUu'],
            'suka': ['sUKa', 'SUka', 'sUka', 'SUKa', 'sUkA'],
            'nonton': ['nOntON', 'NoNtOn', 'nONtOn', 'NonToN', 'NONTONn'],
            'son': ['sOn', 'SOn', 'SoN', 'SONn', 'sON'],
            'hore': ['HorE', 'HOre', 'hoRe', 'HOREe', 'HoRe'],
            'berangkat': ['bErNGkat', 'BeRnGkAt', 'bERnGkaT', 'BERangkat', 'bErangKAT'],
            'normal': ['NORmaL', 'NoRmAl', 'nORmal', 'NORMal', 'NoRMal'],
            'pulang': ['PulAnG', 'PuLanG', 'pULang', 'PULang', 'PuLaNg'],
            'budek': ['bUdEK', 'BuDek', 'bUDEk', 'BUdek', 'BuDEK'],
            'gemetar': ['gGetARan', 'GgemetaR', 'gGEMETAR', 'GGeMeTaR', 'ggetaRan'],
            'nafas': ['nAfAs', 'NaFas', 'nAFAS', 'NAfas', 'NaFaS'],
            'jadi': ['JaDi', 'jADi', 'JAdi', 'jaDI', 'JADI'],
            'sesak': ['sEseK', 'SeSak', 'sESAK', 'SEsak', 'SeSaK'],
            'tapi': ['TapI', 'tAPi', 'TApi', 'taPI', 'TAPI'],
            'halo': ['haLo', 'HAlo', 'hALO', 'HALo', 'HalO'],
            'guys': ['gUys', 'GUys', 'GuYs', 'GUYS', 'gUYS'],
            'nama': ['naMa', 'NAma', 'nAMA', 'NAMa', 'NaMa'],
            'kamu': ['kaMu', 'KAmu', 'kAMU', 'KAMu', 'KaMu'],
            'siapa': ['siApa', 'SIapa', 'sIAPA', 'SIApa', 'SiApA'],
            'sayang': ['saYanG', 'SAyang', 'sAYANG', 'SAYang', 'SaYaNg'],
            'cinta': ['ciNta', 'CInta', 'cINTA', 'CINta', 'CiNtA'],
            'rindu': ['riNdu', 'RIndu', 'rINDU', 'RINdu', 'RiNdU'],
            'marah': ['maRah', 'MArah', 'mARAH', 'MARah', 'MaRaH'],
            'sedih': ['seDih', 'SEdih', 'sEDIH', 'SEdih', 'SeDiH'],
            'senang': ['seNang', 'SEnang', 'sENANG', 'SENang', 'SeNaNg'],
            'baik': ['baIk', 'BAik', 'bAIK', 'BAik', 'BaIk'],
            'jahat': ['jaHat', 'JAhat', 'jAHAT', 'JAHat', 'JaHaT'],
            'cantik': ['caNtik', 'CAntik', 'cANTIK', 'CANtik', 'CaNtIk'],
            'ganteng': ['gaNteng', 'GAnteng', 'gANTENG', 'GANteng', 'GaNtEnG'],
            'pintar': ['piNtar', 'PIntar', 'pINTAR', 'PINtar', 'PiNtAr'],
            'lucu': ['luCu', 'LUcu', 'lUCU', 'LUcu', 'LuCu'],
            'pergi': ['peRgi', 'PERgi', 'pERGI', 'PERgi', 'PeRgI'],
            'tinggal': ['tiNggal', 'TINGgal', 'tINGGAL', 'TINGgal', 'TiNgGaL'],
            'makan': ['maKan', 'MAkan', 'mAKAN', 'MAkan', 'MaKaN'],
            'minum': ['miNum', 'MInum', 'mINUM', 'MInum', 'MiNuM'],
            'tidur': ['tiDur', 'TIdur', 'tIDUR', 'TIdur', 'TiDuR']
        }

    def apply_typo_style(self, word):
        """Apply typo style berdasarkan dictionary"""
        word_lower = word.lower()
        if word_lower in self.typo_dict:
            return random.choice(self.typo_dict[word_lower])
        return word

    def translate_to_rojali(self, text):
        """Translate normal text to Bahasa Rojali - SETIAP KATA DIPISAH EMOJI"""
        if not text.strip():
            # Generate random Rojali greeting
            words = ["Haloo", "guys", "apa", "kabar", "kalian"]
            return self._join_words_with_emojis(words)
        
        # Split text into words
        words = text.split()
        processed_words = []
        
        for word in words:
            # Apply typo style
            word = self.apply_typo_style(word)
            processed_words.append(word)
        
        # Join words with emojis (bukan spasi)
        result = self._join_words_with_emojis(processed_words)
        return result

    def _join_words_with_emojis(self, words):
        """Join words with random emojis as separators"""
        if not words:
            return ""
        
        result = words[0]  # Kata pertama tanpa emoji di depan
        
        for i in range(1, len(words)):
            random_emoji = random.choice(self.emojis)
            result += random_emoji + words[i]
        
        return result

# Initialize translators - HAPUS TemplateJamet
cuping_translator = CupingTranslator()
alpha_wolf_translator = AlphaWolfTranslator()
bts_translator = BTSLanguageTranslator()
rojali_translator = RojaliTranslator()
# TemplateJamet DIHAPUS

async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline queries - DIUPDATE tanpa Template Jamet"""
    try:
        query = update.inline_query.query
        
        if not query:
            # Show options when no query - HANYA 4 OPSI
            results = [
                InlineQueryResultArticle(
                    id='1',
                    title='Bahasa Cuping 🥺',
                    description='Translate ke bahasa Cuping yang lucu',
                    input_message_content=InputTextMessageContent(
                        "hαωᜊᜊ! 🐰\nKetik @bottcupingbot diikuti teks yang mau ditranslate"
                    )
                ),
                InlineQueryResultArticle(
                    id='2',
                    title='Alpha Wolf Language 🐺',
                    description='Translate ke bahasa Alpha Wolf yang seram',
                    input_message_content=InputTextMessageContent(
                        "A-ALPHA WOLF BOT...!! 🐺🍷\nKetik @bottcupingbot diikuti teks yang mau ditranslate"
                    )
                ),
                InlineQueryResultArticle(
                    id='3',
                    title='BTS ARMY Language 😭💜',
                    description='Translate ke bahasa BTS ARMY',
                    input_message_content=InputTextMessageContent(
                        "ANNYEONGHASEYO😭💜 ARMY😭💜 BTS😭💜 IMNIDA😭💜 😭💜"
                    )
                ),
                InlineQueryResultArticle(
                    id='4',
                    title='Bahasa Rojali 😝',
                    description='Translate ke bahasa Rojali - kata dipisah emoji!',
                    input_message_content=InputTextMessageContent(
                        rojali_translator.translate_to_rojali("halo guys nama kamu siapa")
                    )
                )
                # Template Jamet DIHAPUS dari sini
            ]
            await update.inline_query.answer(results, cache_time=1)
            return
        
        # Normal translation mode - HANYA 4 MODE (Template Jamet dihapus)
        cuping_result = cuping_translator.translate_to_cuping(query)
        wolf_result = alpha_wolf_translator.translate_to_alpha_wolf(query)
        bts_result = bts_translator.translate_to_bts_language(query)
        rojali_result = rojali_translator.translate_to_rojali(query)
        
        results = [
            InlineQueryResultArticle(
                id='1',
                title=f'🥺 Cuping: {query[:20]}...',
                description='Hasil translate bahasa Cuping',
                input_message_content=InputTextMessageContent(
                    cuping_result,
                    parse_mode=None
                )
            ),
            InlineQueryResultArticle(
                id='2',
                title=f'🐺 Alpha Wolf: {query[:20]}...',
                description='Hasil translate bahasa Alpha Wolf',
                input_message_content=InputTextMessageContent(
                    wolf_result,
                    parse_mode=None
                )
            ),
            InlineQueryResultArticle(
                id='3',
                title=f'😭💜 BTS: {query[:20]}...',
                description='Hasil translate bahasa BTS ARMY',
                input_message_content=InputTextMessageContent(
                    bts_result,
                    parse_mode=None
                )
            ),
            InlineQueryResultArticle(
                id='4',
                title=f'😝 Rojali: {query[:20]}...',
                description='Hasil translate bahasa Rojali - kata dipisah emoji!',
                input_message_content=InputTextMessageContent(
                    rojali_result,
                    parse_mode=None
                )
            )
            # Template Jamet DIHAPUS dari sini
        ]
        
        await update.inline_query.answer(results, cache_time=1)
        
    except Exception as e:
        logger.error(f"Error in inline query: {e}")
        return

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send welcome message when command /start is issued - DIUPDATE tanpa Template Jamet"""
    welcome_text = """
hαωᜊᜊ!!! 🐰🍭

ini bot translate buat bahasa cuping and alpha wolf

CARA PAKAI:
1. Ketik @bottcupingbot di chat mana saja
2. Ketik teks yang mau ditranslate
3. Akan muncul 4 opsi:
   - 🥺 Bahasa Cuping (lucu dan imut)
   - 🐺 Alpha Wolf (seram)
   - 😭💜 BTS ARMY Language
   - 😝 Bahasa Rojali (kata dipisah emoji, no spasi!)

CONTOH:
@bottcupingbot aku sayang kamu
@bottcupingbot halo kitten
@bottcupingbot jangan pergi

Pilih gaya bahasa favoritmu! ^~^
    this bot owned by @foocl
    """
    
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send help message - DIUPDATE tanpa Template Jamet"""
    help_text = """
🤖 INI BOT TRANSLATOR BUAT BAHASA CUPING, ALPHA WOLF, BTS ARMY, DAN ROJALI

CARA MENGGUNAKAN:
1. Di chat mana saja, ketik: `@bottcupingbot [teks]`
2. Akan muncul 4 pilihan:
   - 🥺 Bahasa Cuping - lucu dan imut
   - 🐺 Alpha Wolf - seram
   - 😭💜 BTS ARMY - bahasa BTS dengan 😭💜
   - 😝 Bahasa Rojali - kata dipisah emoji, TANPA spasi!
3. Pilih salah satu dan kirim!

CONTOH HASIL:
- 🥺 Cuping: "hαߊᜊ αthu thαωიᧉი 🥺"
- 🐺 Alpha Wolf: "ALPHA HOWLS FOR KITTEN *growls* RAWRRR 🐺🍷"
- 😭💜 BTS: "ARMY😭💜 PURPLE😭💜 YOU😭💜 OPPA😭💜 😭💜"
- 😝 Rojali: "aKu😝sUKa🤗nOntON😖sOn🙄HorEg😜" (TANPA spasi!)

   this bot owned by @foocl 
    """
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

def main() -> None:
    """Start the bot"""
    TOKEN = "8404689730:AAE1ACLo_h0iH1BlHe5iv4GpPTdLJ5HMNPs"
    
    application = Application.builder().token(TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(InlineQueryHandler(inline_query))
    
    # Start bot
    print("🤖 Bot Mode (Cuping + Alpha Wolf + BTS ARMY + Rojali) sedang berjalan...")
    print("✅ Template Jamet DIHAPUS - Bot lebih ringan!")
    application.run_polling()

if __name__ == '__main__':
    main()