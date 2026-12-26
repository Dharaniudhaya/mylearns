"""Seed MyLearns with 12 languages, 10 learning modules, lessons, badges, and daily missions."""

from django.core.management.base import BaseCommand

from apps.gamification.models import Badge, DailyMission
from apps.languages.models import Language
from apps.learning.models import LearningModule, LessonItem

LANGUAGES_DATA = [
    {
        "name": "English",
        "code": "en",
        "speech_code": "en-US",
        "native_name": "English",
        "flag_emoji": "🇬🇧",
        "script_name": "Latin",
        "symbol_char": "A",
        "greeting": "Hello",
        "greeting_phonetic": "heh-LOH",
        "greeting_meaning": "Hello",
        "difficulty": "Beginner Friendly",
        "region_label": "Global",
        "description": "Master global business, travel, academic fluency, and expressive idioms spoken across six continents.",
        "career_note": "Global tech, diplomacy, aviation, finance, and international research.",
        "order": 1,
        "vocab": [
            ("Resilience", "ri-ZIL-yuhns", "Ability to recover quickly from difficulties", "Her resilience inspired the entire team."),
            ("Curiosity", "kyoor-ee-OS-i-tee", "Strong desire to know or learn something", "Curiosity drives every great discovery."),
            ("Horizon", "huh-RY-zuhn", "The line where earth and sky appear to meet", "New opportunities sit on the horizon."),
            ("Harmony", "HAHR-muh-nee", "Pleasing arrangement or agreement", "Music brings people into harmony."),
        ],
        "alpha": [
            ("TH (voiced)", "ð", "Like 'the' or 'this'", "Put tongue gently between teeth and vibrate."),
            ("SH", "ʃ", "Like 'shine' or 'ocean'", "Round lips slightly and push smooth air."),
            ("CH", "tʃ", "Like 'chair' or 'future'", "Release a quick crisp stop into 'sh'."),
        ],
        "grammar": ("Present Perfect", "Have/has + past participle connects past actions to the present.", "I have visited twelve cities.", "Use for life experiences and recent completed events."),
        "speaking": ("Could you recommend a quiet café nearby?", "kood yoo rek-uh-MEND uh KWY-uht ka-FAY neer-BY", "Polite request for local recommendations."),
        "listening": ("Good evening, welcome aboard flight two zero four to London.", "Where is the flight headed?", ["London", "Paris", "Tokyo", "Berlin"], "London"),
        "reading": ("Every morning, Maya reviews five new words before breakfast. After three months of steady effort, she reads news articles with confidence and joins global conversations effortlessly.", "Consistent micro-habits build lasting language confidence."),
        "writing": ("Write a short two-sentence introduction about why you are learning a new language.", "My name is Alex and I am learning English to connect with teams worldwide."),
        "translation": ("Learning opens doors around the world.", "Education creates global opportunities."),
        "challenge": ("Choose the best synonym for 'Eloquent'.", ["Articulate", "Silent", "Ordinary", "Hasty"], "Articulate"),
        "quiz": [
            ("Which word means 'able to speak multiple languages'?", ["Polyglot", "Monologue", "Grammar", "Dialect"], "Polyglot"),
            ("Choose the correct present perfect sentence:", ["She has finished the lesson.", "She have finished the lesson.", "She finishing the lesson.", "She finish the lesson."], "She has finished the lesson."),
        ],
    },
    {
        "name": "Japanese",
        "code": "ja",
        "speech_code": "ja-JP",
        "native_name": "日本語",
        "flag_emoji": "🇯🇵",
        "script_name": "Hiragana · Katakana · Kanji",
        "symbol_char": "あ",
        "greeting": "こんにちは",
        "greeting_phonetic": "Konnichiwa",
        "greeting_meaning": "Hello / Good afternoon",
        "difficulty": "Challenging",
        "region_label": "East Asia",
        "description": "Explore pitch accent, poetic expressions, anime culture, and precision etiquette across three iconic scripts.",
        "career_note": "Robotics, game design, engineering, architecture, and luxury hospitality.",
        "order": 2,
        "vocab": [
            ("ありがとう", "Arigatō", "Thank you", "毎日ありがとうございます。"),
            ("旅", "Tabi", "Journey / Travel", "新しい旅が始まります。"),
            ("夢", "Yume", "Dream", "私の夢は世界を旅することです。"),
            ("光", "Hikari", "Light", "希望の光が見えました。"),
        ],
        "alpha": [
            ("あ", "a", "Pronounced like 'a' in father", "First vowel of Hiragana; smooth open sound."),
            ("い", "i", "Pronounced like 'ee' in see", "Keep it crisp and short."),
            ("う", "u", "Pronounced like 'oo' without strongly rounding lips", "Soft relaxed lip position."),
        ],
        "grammar": ("Topic Marker は (wa)", "Places focus on the topic of the sentence.", "私は学生です。(Watashi wa gakusei desu.)", "Although written は (ha), it is pronounced 'wa' as a particle."),
        "speaking": ("はじめまして、よろしくお願いします。", "Hajimemashite, yoroshiku onegaishimasu.", "Nice to meet you; pleased to work with you."),
        "listening": ("東京駅はどこですか？", "What is the speaker asking for?", ["Tokyo Station", "Tokyo Tower", "The airport", "A hotel"], "Tokyo Station"),
        "reading": ("今日はいい天気です。公園で散歩しながら、日本語の単語を練習します。少しずつ話すのが楽しくなってきました。", "Today the weather is nice. While strolling in the park, I practice Japanese words and enjoy speaking more."),
        "writing": ("Type the Hiragana greeting for 'Good morning' (polite) or its romanization.", "おはようございます"),
        "translation": ("私は毎日日本語を勉強します。", "I study Japanese every day."),
        "challenge": ("What does 'おはよう' mean?", ["Good morning", "Good night", "Excuse me", "Delicious"], "Good morning"),
        "quiz": [
            ("Which Hiragana character represents the sound 'a'?", ["あ", "い", "う", "え"], "あ"),
            ("What does 'ありがとう' mean?", ["Thank you", "Goodbye", "Please", "Sorry"], "Thank you"),
        ],
    },
    {
        "name": "Korean",
        "code": "ko",
        "speech_code": "ko-KR",
        "native_name": "한국어",
        "flag_emoji": "🇰🇷",
        "script_name": "Hangul",
        "symbol_char": "한",
        "greeting": "안녕하세요",
        "greeting_phonetic": "Annyeonghaseyo",
        "greeting_meaning": "Hello",
        "difficulty": "Intermediate",
        "region_label": "East Asia",
        "description": "Learn the remarkably logical Hangul alphabet, polite speech levels, K-drama idioms, and modern Seoul culture.",
        "career_note": "Semiconductors, media & entertainment, design, beauty tech, and e-commerce.",
        "order": 3,
        "vocab": [
            ("감사합니다", "Gamsahamnida", "Thank you (formal)", "도와주셔서 감사합니다."),
            ("친구", "Chingu", "Friend", "좋은 친구를 만났어요."),
            ("미래", "Mirae", "Future", "밝은 미래를 만들어 갑니다."),
            ("언어", "Eoneo", "Language", "한국어는 아름다운 언어입니다."),
        ],
        "alpha": [
            ("ㄱ", "g / k", "Soft g/k consonant", "Shaped like the tongue raised to the back of the palate."),
            ("ㅏ", "a", "Vowel sound like 'a' in father", "A vertical stroke with a short tick pointing right."),
            ("ㅎ", "h", "H consonant", "Combined with vowels to create airy syllables."),
        ],
        "grammar": ("Polite Ending -아요 / -어요", "Attaches to verb stems for polite everyday conversation.", "한국어를 배워요. (Hangugeoreul baewoyo.)", "Choose -아요 after bright vowels (ㅏ, ㅗ) and -어요 elsewhere."),
        "speaking": ("만나서 반갑습니다!", "Mannaseo bangapseumnida!", "Pleasure to meet you!"),
        "listening": ("커피 한 잔 주세요.", "What is being ordered?", ["One cup of coffee", "Two bowls of rice", "A bottle of water", "Green tea"], "One cup of coffee"),
        "reading": ("한글은 매우 과학적인 문자입니다. 하루에 조금씩 연습하면 금방 읽을 수 있습니다.", "Hangul is a remarkably logical script; with brief daily practice you can read it quickly."),
        "writing": ("Write 'Thank you' in Korean (or romanized Gamsahamnida).", "감사합니다"),
        "translation": ("저는 한국어를 좋아합니다.", "I like the Korean language."),
        "challenge": ("What is the Korean alphabet called?", ["Hangul", "Kanji", "Cyrillic", "Devanagari"], "Hangul"),
        "quiz": [
            ("What does '친구' (chingu) mean?", ["Friend", "Teacher", "City", "Book"], "Friend"),
            ("Choose the polite greeting:", ["안녕하세요", "잘 자요", "죄송합니다", "여기요"], "안녕하세요"),
        ],
    },
    {
        "name": "French",
        "code": "fr",
        "speech_code": "fr-FR",
        "native_name": "Français",
        "flag_emoji": "🇫🇷",
        "script_name": "Latin (Accents)",
        "symbol_char": "é",
        "greeting": "Bonjour",
        "greeting_phonetic": "bohn-ZHOOR",
        "greeting_meaning": "Hello / Good day",
        "difficulty": "Beginner Friendly",
        "region_label": "Europe & Africa",
        "description": "Cultivate elegance through nasal vowels, liaisons, literature, cinema, and diplomatic precision.",
        "career_note": "Luxury fashion, culinary arts, international law, aerospace, and UN diplomacy.",
        "order": 4,
        "vocab": [
            ("Merci", "mehr-SEE", "Thank you", "Merci beaucoup pour votre aide."),
            ("Lumière", "loo-MYEHR", "Light", "La lumière entre par la fenêtre."),
            ("Voyage", "vwah-YAHZH", "Journey / Trip", "Bon voyage à Paris !"),
            ("Étoile", "ay-TWAHL", "Star", "Une étoile brille dans la nuit."),
        ],
        "alpha": [
            ("É (é)", "ay", "Acute accent gives crisp 'ay'", "Found in café, été, and étudiant."),
            ("Ç (ç)", "s", "Cedilla softens 'c' before a/o/u", "As in français and garçon."),
            ("R (uvular)", "ʁ", "Soft throat friction", "Gently voiced near the soft palate."),
        ],
        "grammar": ("Gendered Articles (le / la)", "Every French noun is either masculine (le/un) or feminine (la/une).", "Le livre est sur la table.", "Learn each new noun paired with its article."),
        "speaking": ("Enchanté de faire votre connaissance.", "ahn-shahn-TAY duh fehr votr koh-neh-SAHNS", "Delighted to make your acquaintance."),
        "listening": ("Je voudrais un croissant et un café, s'il vous plaît.", "What did the speaker ask for?", ["A croissant and a coffee", "A baguette and tea", "Cheese and soup", "Water and bread"], "A croissant and a coffee"),
        "reading": ("Chaque soir, Claire écoute un podcast en français pendant quinze minutes. Elle comprend déjà les expressions du quotidien.", "Each evening Claire listens to a French podcast for 15 minutes and already understands daily expressions."),
        "writing": ("Write 'Good morning, how are you?' in French.", "Bonjour, comment allez-vous ?"),
        "translation": ("Le monde appartient aux curieux.", "The world belongs to the curious."),
        "challenge": ("What is the feminine definite article in French?", ["la", "le", "un", "du"], "la"),
        "quiz": [
            ("What does 'Lumière' mean?", ["Light", "Night", "City", "Bridge"], "Light"),
            ("Choose the correct translation of 'Thank you very much':", ["Merci beaucoup", "S'il vous plaît", "À bientôt", "Excusez-moi"], "Merci beaucoup"),
        ],
    },
    {
        "name": "German",
        "code": "de",
        "speech_code": "de-DE",
        "native_name": "Deutsch",
        "flag_emoji": "🇩🇪",
        "script_name": "Latin (Umlauts)",
        "symbol_char": "ü",
        "greeting": "Guten Tag",
        "greeting_phonetic": "GOO-ten tahk",
        "greeting_meaning": "Good day",
        "difficulty": "Intermediate",
        "region_label": "Central Europe",
        "description": "Decode structured grammar, brilliant compound nouns, philosophy, and Europe's powerhouse engineering tongue.",
        "career_note": "Automotive engineering, renewable energy, fintech, manufacturing, and academia.",
        "order": 5,
        "vocab": [
            ("Danke", "DAHN-keh", "Thank you", "Vielen Dank für deine Zeit."),
            ("Fernweh", "FEHRN-vay", "Longing for faraway places", "Ich habe großes Fernweh."),
            ("Zukunft", "TSOO-koonft", "Future", "Die Zukunft gehört den Mutigen."),
            ("Erfolg", "ehr-FOLK", "Success", "Viel Erfolg bei deinem Studium!"),
        ],
        "alpha": [
            ("Ü / ü", "ue", "Rounded 'ee' sound", "Say 'ee' while rounding your lips as for 'oo'."),
            ("ß (Eszett)", "ss", "Sharp double 's'", "Used in Straße (street) and groß (big)."),
            ("Ö / ö", "oe", "Rounded 'eh' sound", "Common in schön (beautiful)."),
        ],
        "grammar": ("V2 Word Order Rule", "In main clauses, the conjugated verb always sits in the second position.", "Heute lerne ich Deutsch.", "When a time phrase comes first, the subject moves after the verb."),
        "speaking": ("Können wir das zusammen üben?", "KUH-nen veer das tsoo-ZAH-men UE-ben", "Can we practice that together?"),
        "listening": ("Der Zug nach München fährt um acht Uhr ab.", "Where is the train going?", ["Munich", "Hamburg", "Vienna", "Zurich"], "Munich"),
        "reading": ("Sprachen öffnen neue Welten. Wer täglich ein wenig lernt, macht erstaunliche Fortschritte.", "Languages open new worlds. Whoever learns a little daily makes astonishing progress."),
        "writing": ("Write a polite greeting meaning 'Good day, my name is...'", "Guten Tag, mein Name ist Maya."),
        "translation": ("Wissen ist Macht.", "Knowledge is power."),
        "challenge": ("Which German letter represents a sharp 'ss' sound?", ["ß", "ü", "ö", "ä"], "ß"),
        "quiz": [
            ("Where does the main verb sit in a standard German statement?", ["Second position", "Last position", "First position", "Anywhere"], "Second position"),
            ("What does 'Zukunft' mean?", ["Future", "Past", "Weather", "Garden"], "Future"),
        ],
    },
    {
        "name": "Spanish",
        "code": "es",
        "speech_code": "es-ES",
        "native_name": "Español",
        "flag_emoji": "🇪🇸",
        "script_name": "Latin (Tilde)",
        "symbol_char": "ñ",
        "greeting": "¡Hola!",
        "greeting_phonetic": "OH-lah",
        "greeting_meaning": "Hello",
        "difficulty": "Beginner Friendly",
        "region_label": "Spain & Americas",
        "description": "Speak warmly across twenty-plus countries with rhythmic vowels, vibrant storytelling, and crystal spelling rules.",
        "career_note": "Global trade, healthcare, journalism, hospitality, and international marketing.",
        "order": 6,
        "vocab": [
            ("Gracias", "GRAH-syahs", "Thank you", "Muchas gracias por venir."),
            ("Aventura", "ah-ven-TOO-rah", "Adventure", "Cada idioma es una aventura."),
            ("Corazón", "ko-rah-SOHN", "Heart", "Habla con el corazón."),
            ("Estrella", "es-TREH-yah", "Star", "Brillas como una estrella."),
        ],
        "alpha": [
            ("Ñ / ñ", "ny", "Like 'ny' in canyon", "Unique hallmark letter in español and mañana."),
            ("RR / rr", "trilled r", "Rolled alveolar trill", "Appears in perro (dog) and tierra (earth)."),
            ("J / j", "h", "Breathy 'h' sound", "As in viajar (to travel)."),
        ],
        "grammar": ("Ser vs. Estar", "Both mean 'to be': 'ser' for essence/identity, 'estar' for states/locations.", "Soy estudiante, pero estoy en casa.", "Think permanent traits vs. temporary condition or place."),
        "speaking": ("¡Mucho gusto en conocerte!", "MOO-cho GOOS-to en ko-no-SEHR-teh", "Very nice to meet you!"),
        "listening": ("La biblioteca abre a las nueve de la mañana.", "When does the library open?", ["9:00 AM", "8:00 AM", "10:00 AM", "7:00 PM"], "9:00 AM"),
        "reading": ("Aprender español te conecta con más de quinientos millones de personas en todo el mundo.", "Learning Spanish connects you with over 500 million people worldwide."),
        "writing": ("Write 'Good morning, how are you?' in Spanish.", "Buenos días, ¿cómo estás?"),
        "translation": ("El viaje de mil millas comienza con un paso.", "A journey of a thousand miles begins with a single step."),
        "challenge": ("Which verb means 'to be' for location?", ["estar", "ser", "tener", "hacer"], "estar"),
        "quiz": [
            ("What does 'Aventura' mean?", ["Adventure", "Window", "Clock", "River"], "Adventure"),
            ("Which letter makes the 'ny' sound in Spanish?", ["ñ", "ll", "z", "v"], "ñ"),
        ],
    },
    {
        "name": "Chinese",
        "code": "zh",
        "speech_code": "zh-CN",
        "native_name": "中文",
        "flag_emoji": "🇨🇳",
        "script_name": "Hanzi (Simplified)",
        "symbol_char": "中",
        "greeting": "你好",
        "greeting_phonetic": "Nǐ hǎo",
        "greeting_meaning": "Hello",
        "difficulty": "Challenging",
        "region_label": "East Asia",
        "description": "Discover Mandarin tones, expressive Hanzi characters, and centuries of wisdom with modern business relevance.",
        "career_note": "Supply chain, AI research, international commerce, and fintech.",
        "order": 7,
        "vocab": [
            ("谢谢", "Xièxie", "Thank you", "非常谢谢你的帮助。"),
            ("朋友", "Péngyou", "Friend", "他是我的好朋友。"),
            ("世界", "Shìjiè", "World", "我想去看看世界。"),
            ("学习", "Xuéxí", "Study / Learn", "我喜欢学习语言。"),
        ],
        "alpha": [
            ("1st Tone (ā)", "high flat", "Steady high pitch", "Keep your voice level like singing a note."),
            ("2nd Tone (á)", "rising", "Rising like asking 'What?'", "Glide smoothly upward."),
            ("3rd Tone (ǎ)", "dipping", "Low falling-rising", "Drop gently then lift slightly."),
        ],
        "grammar": ("Subject + Time + Verb + Object", "Time expressions come right before the verb rather than at the end.", "我今天学习中文。(Wǒ jīntiān xuéxí Zhōngwén.)", "No verb conjugation required for tense!"),
        "speaking": ("很高兴认识你！", "Hěn gāoxìng rènshí nǐ!", "Very happy to meet you!"),
        "listening": ("我要一杯热茶。", "What did the speaker request?", ["A cup of hot tea", "A bowl of noodles", "Cold juice", "A ticket"], "A cup of hot tea"),
        "reading": ("每天学五个汉字，一年以后你就可以读很多有趣的故事了。", "Learn five characters daily, and in a year you can read many fascinating stories."),
        "writing": ("Write 'Hello' in Chinese Hanzi or Pinyin (Ni hao).", "你好"),
        "translation": ("千里之行，始于足下。", "A journey of a thousand miles starts beneath your feet."),
        "challenge": ("How many main tones does Mandarin Chinese have?", ["4 main tones", "2 tones", "8 tones", "No tones"], "4 main tones"),
        "quiz": [
            ("What does '谢谢' (xièxie) mean?", ["Thank you", "Hello", "Tomorrow", "Water"], "Thank you"),
            ("Where do time words normally go in Mandarin?", ["Before the verb", "After the object", "Inside the noun", "At the very end"], "Before the verb"),
        ],
    },
    {
        "name": "Hindi",
        "code": "hi",
        "speech_code": "hi-IN",
        "native_name": "हिन्दी",
        "flag_emoji": "🇮🇳",
        "script_name": "Devanagari",
        "symbol_char": "अ",
        "greeting": "नमस्ते",
        "greeting_phonetic": "Namaste",
        "greeting_meaning": "Hello / I bow to you",
        "difficulty": "Intermediate",
        "region_label": "South Asia",
        "description": "Experience the rhythmic beauty of Devanagari script, poetic cinema, warm hospitality, and vibrant Indian culture.",
        "career_note": "Software ecosystems, media, startups, diplomacy, and regional leadership.",
        "order": 8,
        "vocab": [
            ("धन्यवाद", "Dhanyavād", "Thank you", "आपकी मदद के लिए धन्यवाद।"),
            ("दोस्त", "Dost", "Friend", "वह मेरा सबसे अच्छा दोस्त है।"),
            ("सपना", "Sapnā", "Dream", "बड़े सपने देखो।"),
            ("यात्रा", "Yātrā", "Journey", "भाषा सीखना एक सुंदर यात्रा है।"),
        ],
        "alpha": [
            ("अ", "a", "Short vowel like 'u' in up", "Base vowel sound in Devanagari."),
            ("क", "ka", "Crisp unaspirated 'k'", "Hanging beneath the signature horizontal Shirorekha bar."),
            ("न", "na", "Clear dental 'n'", "First consonant of नमस्ते (Namaste)."),
        ],
        "grammar": ("Subject + Object + Verb (SOV)", "The verb sits naturally at the end of a Hindi sentence.", "मैं हिन्दी सीख रहा हूँ।", "Postpositions follow nouns instead of prepositions."),
        "speaking": ("आपसे मिलकर बहुत खुशी हुई।", "Āpse milkar bahut khushī huī.", "Very pleased to meet you."),
        "listening": ("मुझे एक कप चाय चाहिए।", "What does the speaker want?", ["A cup of tea", "A glass of milk", "A train ticket", "A book"], "A cup of tea"),
        "reading": ("हिन्दी एक मधुर और समृद्ध भाषा है। इसे बोलना और पढ़ना दोनों बहुत आनंददायक है।", "Hindi is a sweet and rich language; speaking and reading it are both joyful."),
        "writing": ("Write 'Namaste' in Devanagari or Latin script.", "नमस्ते"),
        "translation": ("ज्ञान ही सबसे बड़ी शक्ति है।", "Knowledge is the greatest strength."),
        "challenge": ("What is the script used to write Hindi?", ["Devanagari", "Hangul", "Katakana", "Greek"], "Devanagari"),
        "quiz": [
            ("What does 'धन्यवाद' mean?", ["Thank you", "Goodbye", "Morning", "Book"], "Thank you"),
            ("In Hindi grammar, where does the verb usually appear?", ["At the end", "At the beginning", "In the middle", "Never used"], "At the end"),
        ],
    },
    {
        "name": "Tamil",
        "code": "ta",
        "speech_code": "ta-IN",
        "native_name": "தமிழ்",
        "flag_emoji": "🇮🇳",
        "script_name": "Tamil Script",
        "symbol_char": "த",
        "greeting": "வணக்கம்",
        "greeting_phonetic": "Vaṇakkam",
        "greeting_meaning": "Hello / Respectful greeting",
        "difficulty": "Challenging",
        "region_label": "South India · Sri Lanka · Singapore",
        "description": "Immerse yourself in one of the world's oldest living classical languages, rich in Sangam poetry and graceful curves.",
        "career_note": "Tech hubs across Chennai, Bengaluru & Singapore, literature, arts, and media.",
        "order": 9,
        "vocab": [
            ("நன்றி", "Naṉṟi", "Thank you", "உங்கள் உதவிக்கு மிக்க நன்றி."),
            ("நண்பர்", "Naṇbar", "Friend", "அவர் என் சிறந்த நண்பர்."),
            ("கனவு", "Kaṉavu", "Dream", "புதிய கனவுகளை உருவாக்குங்கள்."),
            ("மொழி", "Moḻi", "Language", "தமிழ் மிக அழகான மொழி."),
        ],
        "alpha": [
            ("அ", "a", "Short vowel 'a'", "Opens the Tamil Uyir (vowel) series."),
            ("த", "ta / tha", "Soft dental consonant", "First consonant in தமிழ் (Tamil)."),
            ("ழ", "ḻa", "Unique retroflex approximant", "Signature classical Tamil sound curled softly back."),
        ],
        "grammar": ("Uyir & Mei Script Harmony", "Tamil combines 12 vowels (உயிர்) with 18 consonants (மெய்) to form 216 compound syllables.", "நான் தமிழ் கற்கிறேன். (I am learning Tamil.)", "Follows SOV word order like other Dravidian languages."),
        "speaking": ("உங்களைச் சந்தித்ததில் மிகவும் மகிழ்ச்சி!", "Uṅgaḷai cantittatil mikavum makiḻcci!", "So delighted to meet you!"),
        "listening": ("காலை வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?", "What is being asked?", ["How are you this morning?", "Where is the bus?", "What time is dinner?", "How much is this?"], "How are you this morning?"),
        "reading": ("தமிழ் உலகின் பழமையான செம்மொழிகளில் ஒன்றாகும். அதன் இலக்கியம் மற்றும் கலாச்சாரம் மிகவும் வளமானது.", "Tamil is one of the world's oldest classical languages with extraordinarily rich literature and culture."),
        "writing": ("Write 'Thank you' in Tamil (or Naṉṟi).", "நன்றி"),
        "translation": ("யாதும் ஊரே யாவரும் கேளிர்.", "To us all towns are one, all people our kin."),
        "challenge": ("Which classical letter gives Tamil its signature curled 'zh' sound?", ["ழ", "அ", "க", "ப"], "ழ"),
        "quiz": [
            ("What does 'வணக்கம்' mean?", ["Hello / Greeting", "Thank you", "Good night", "Water"], "Hello / Greeting"),
            ("What does 'நன்றி' mean?", ["Thank you", "Friend", "Dream", "Sky"], "Thank you"),
        ],
    },
    {
        "name": "Arabic",
        "code": "ar",
        "speech_code": "ar-SA",
        "native_name": "العربية",
        "flag_emoji": "🇦🇪",
        "script_name": "Arabic Abjad",
        "symbol_char": "ع",
        "greeting": "مرحباً",
        "greeting_phonetic": "Marḥaban",
        "greeting_meaning": "Hello / Welcome",
        "difficulty": "Challenging",
        "region_label": "Middle East & North Africa",
        "description": "Master flowing right-to-left calligraphy, trilateral root families, and a strategic language linking over 25 countries.",
        "career_note": "Energy, aviation, architecture, global diplomacy, and luxury commerce.",
        "order": 10,
        "vocab": [
            ("شكراً", "Shukran", "Thank you", "شكراً جزيلاً على مساعدتك."),
            ("صديق", "Ṣadīq", "Friend", "أنت صديق رائع."),
            ("حلم", "Ḥulm", "Dream", "حلمك يستحق الجهد."),
            ("لغة", "Lugha", "Language", "العربية لغة جميلة."),
        ],
        "alpha": [
            ("ا", "ā / alif", "Tall vertical vowel letter", "Written right to left; does not connect on the left."),
            ("ع", "ʿayn", "Deep resonant pharyngeal sound", "Distinctive warm letter of العربية."),
            ("م", "mīm", "Smooth 'm' sound", "Connects gracefully on both sides."),
        ],
        "grammar": ("Trilateral Root System", "Most Arabic words grow from three-consonant roots: K-T-B generates book (kitāb), writer (kātib), library (maktaba).", "الكتاب على الطاولة. (The book is on the table.)", "Spot the root letters to unlock whole word families."),
        "speaking": ("تشرفت بمعرفتك!", "Tasharraftu bimaʿrifatik!", "Honored to meet you!"),
        "listening": ("أريد فنجان قهوة من فضلك.", "What did the speaker ask for?", ["A cup of coffee", "A glass of juice", "A taxi", "A map"], "A cup of coffee"),
        "reading": ("تُكتب اللغة العربية من اليمين إلى اليسار وهي غنية بالشعر والتاريخ.", "Arabic is written right to left and is rich with poetry and history."),
        "writing": ("Write 'Thank you' in Arabic (or Shukran).", "شكراً"),
        "translation": ("العلم نور.", "Knowledge is light."),
        "challenge": ("In which direction is Arabic read and written?", ["Right to left", "Left to right", "Top to bottom", "Alternating"], "Right to left"),
        "quiz": [
            ("What does 'شكراً' mean?", ["Thank you", "Welcome", "Night", "Road"], "Thank you"),
            ("The K-T-B root in Arabic relates to:", ["Writing / Books", "Travel", "Music", "Cooking"], "Writing / Books"),
        ],
    },
    {
        "name": "Italian",
        "code": "it",
        "speech_code": "it-IT",
        "native_name": "Italiano",
        "flag_emoji": "🇮🇹",
        "script_name": "Latin",
        "symbol_char": "à",
        "greeting": "Ciao",
        "greeting_phonetic": "CHOW",
        "greeting_meaning": "Hi / Hello",
        "difficulty": "Beginner Friendly",
        "region_label": "Italy & Switzerland",
        "description": "Embrace musical cadence, Renaissance art, culinary mastery, and expressive hand-in-hand conversation.",
        "career_note": "Design, architecture, luxury automotive, gastronomy, and art history.",
        "order": 11,
        "vocab": [
            ("Grazie", "GRAHT-syeh", "Thank you", "Grazie mille per tutto."),
            ("Amico", "ah-MEE-ko", "Friend", "Sei un vero amico."),
            ("Sogno", "SOH-nyo", "Dream", "Segui il tuo sogno."),
            ("Stelle", "STEHL-leh", "Stars", "Guardiamo le stelle stanotte."),
        ],
        "alpha": [
            ("GN / gn", "ny", "Like 'ny' in canyon", "As in sogno (dream) and lasagna."),
            ("GL / gl", "ly", "Liquid 'ly' before i", "Heard in famiglia (family)."),
            ("CI / ci", "ch", "Soft 'ch' sound", "Used in ciao and cinema."),
        ],
        "grammar": ("Musical Vowel Endings", "Most Italian nouns end in vowels that signal gender and number (-o/-i masc., -a/-e fem.).", "La lingua italiana è molto musicale.", "Pronounce every vowel clearly and evenly."),
        "speaking": ("Piacere di conoscerti!", "pyah-CHEH-reh dee ko-NOH-shehr-tee", "Pleasure to meet you!"),
        "listening": ("Vorrei un espresso e un cornetto, per favore.", "What is the order?", ["An espresso and a pastry", "A pizza and soda", "Two salads", "Water"], "An espresso and a pastry"),
        "reading": ("Ogni nuova parola italiana sembra una nota di musica. Imparare è un piacere quotidiano.", "Every new Italian word sounds like a note of music; learning is a daily delight."),
        "writing": ("Write 'Hello, pleasure to meet you' in Italian.", "Ciao, piacere di conoscerti!"),
        "translation": ("Chi dorme non piglia pesci.", "The early bird catches the worm."),
        "challenge": ("How is 'gn' pronounced in Italian words like 'sogno'?", ["Like 'ny'", "Like hard 'g'", "Silent", "Like 'sh'"], "Like 'ny'"),
        "quiz": [
            ("What does 'Sogno' mean?", ["Dream", "Morning", "Street", "Book"], "Dream"),
            ("Choose the Italian word for 'Thank you':", ["Grazie", "Prego", "Scusa", "Arrivederci"], "Grazie"),
        ],
    },
    {
        "name": "Portuguese",
        "code": "pt",
        "speech_code": "pt-BR",
        "native_name": "Português",
        "flag_emoji": "🇵🇹",
        "script_name": "Latin (Nasal Marks)",
        "symbol_char": "ã",
        "greeting": "Olá",
        "greeting_phonetic": "oh-LAH",
        "greeting_meaning": "Hello",
        "difficulty": "Beginner Friendly",
        "region_label": "Brazil · Portugal · Lusophone World",
        "description": "Flow effortlessly through warm nasal melodies connecting Lisbon, Rio de Janeiro, and vibrant Atlantic cultures.",
        "career_note": "Agri-tech, renewable energy, fintech, music, and international tourism.",
        "order": 12,
        "vocab": [
            ("Obrigado", "oh-bree-GAH-doo", "Thank you", "Muito obrigado pela ajuda!"),
            ("Saudade", "sow-DAH-jee", "Warm longing / nostalgia", "Tenho saudade de casa."),
            ("Caminho", "kah-MEE-nyo", "Path / Way", "O caminho se faz caminhando."),
            ("Futuro", "foo-TOO-roo", "Future", "O futuro começa agora."),
        ],
        "alpha": [
            ("Ã / ã", "ahn (nasal)", "Soft nasalized 'a'", "Signature mark of Português and manhã (morning)."),
            ("NH / nh", "ny", "Like 'ny' in canyon", "Heard in caminho (path)."),
            ("Ç / ç", "s", "Soft 's' before a/o/u", "Used in coração (heart)."),
        ],
        "grammar": ("Obrigado vs. Obrigada", "Portuguese 'thank you' agrees with the speaker's gender.", "Muito obrigado! / Muito obrigada!", "Short everyday speech often softens syllables musically."),
        "speaking": ("Muito prazer em conhecer você!", "MOO-ee-too prah-ZEHR ehm ko-nyeh-SEHR voh-SEH", "Very pleased to meet you!"),
        "listening": ("A praia fica a cinco minutos daqui.", "How far away is the beach?", ["Five minutes", "One hour", "Two miles", "Closed today"], "Five minutes"),
        "reading": ("O português é falado em vários continentes e traz uma musicalidade única a cada frase.", "Portuguese is spoken across several continents and brings unique musicality to every phrase."),
        "writing": ("Write 'Hello, thank you very much!' in Portuguese.", "Olá, muito obrigado!"),
        "translation": ("A prática leva à perfeição.", "Practice leads to perfection."),
        "challenge": ("What unique Portuguese word expresses warm longing for someone or a place?", ["Saudade", "Amanhã", "Janela", "Chuva"], "Saudade"),
        "quiz": [
            ("What does 'Caminho' mean?", ["Path / Way", "Sky", "Table", "Clock"], "Path / Way"),
            ("What does the tilde in 'ã' indicate?", ["Nasal vowel", "Silent letter", "Rolled consonant", "Question mark"], "Nasal vowel"),
        ],
    },
]

MODULES_DATA = [
    ("vocabulary", "Vocabulary", "High-frequency words with audio & bookmarks", "Build an active lexicon through interactive 3D flashcards, phonetics, contextual examples, and one-tap bookmarking.", "layers", 20, 1, "Core Skill"),
    ("alphabet", "Alphabet & Pronunciation", "Scripts, tones & crisp voice feedback", "Decode writing systems from Hangul to Devanagari and practice native-like sounds with instant speech synthesis.", "type", 25, 2, "Foundation"),
    ("grammar", "Grammar", "Visual patterns without dry memorization", "Master sentence order, markers, gender agreement, and essential rules with annotated examples.", "compass", 25, 3, "Structure"),
    ("speaking", "Speaking", "Guided voice & pronunciation studio", "Speak natural phrases aloud using built-in voice playback and microphone speech recognition feedback.", "mic", 30, 4, "Fluency"),
    ("listening", "Listening", "Train your ear on realistic audio", "Listen to spoken sentences at normal or slow cadence and verify comprehension interactively.", "headphones", 25, 5, "Comprehension"),
    ("reading", "Reading", "Short stories & cultural passages", "Read authentic mini-passages paired with optional translation reveals and pronunciation guidance.", "book-open", 25, 6, "Immersion"),
    ("writing", "Writing", "Guided prompt & script composition", "Compose phrases, greetings, and sentences with instant model answers and self-checks.", "pen-tool", 30, 7, "Output"),
    ("translation", "Translation", "Bidirectional phrase bridge", "Practice natural meaning-based translation between your target language and English with quick dictionary lookup.", "repeat", 25, 8, "Bridge"),
    ("daily-challenges", "Daily Challenges", "High-energy streak boosters", "Complete today's curated micro-challenge to ignite your streak and earn bonus XP rewards.", "zap", 45, 9, "Streak Boost"),
    ("quizzes", "Quizzes", "Timed mastery checks & XP surges", "Test your retention with interactive multi-question quizzes, instant feedback, and celebration confetti.", "trophy", 50, 10, "Mastery"),
]

BADGES_DATA = [
    ("first-word", "First Footstep", "Complete your very first lesson on MyLearns.", "sparkles", "Milestone", "lessons", 1, 30, 1),
    ("polyglot-starter", "World Explorer", "Add 2 or more languages to your learning journey.", "globe", "Languages", "languages", 2, 50, 2),
    ("polyglot-trio", "Rising Polyglot", "Enroll in 3 languages simultaneously.", "compass", "Languages", "languages", 3, 75, 3),
    ("streak-3", "Ignited Flame", "Reach a 3-day learning streak.", "flame", "Streak", "streak", 3, 60, 4),
    ("streak-7", "Unstoppable Week", "Maintain a 7-day learning streak.", "zap", "Streak", "streak", 7, 120, 5),
    ("xp-200", "Century Climber", "Earn 200 total XP points.", "star", "XP", "xp", 200, 40, 6),
    ("curator", "Word Collector", "Bookmark 3 favorite vocabulary words.", "bookmark", "Collection", "bookmarks", 3, 40, 7),
    ("quiz-ace", "Quiz Tactician", "Complete a mastery quiz.", "trophy", "Mastery", "quizzes", 1, 60, 8),
]

MISSIONS_DATA = [
    ("daily-lesson-2", "Complete 2 Lessons", "Finish any two learning cards today.", 2, "lessons", 40, "book-open"),
    ("daily-xp-60", "Earn 60 XP Today", "Stay active and climb your daily goal ring.", 60, "xp", 50, "zap"),
    ("daily-bookmark-1", "Bookmark a Word", "Save one word for quick future review.", 1, "bookmarks", 25, "bookmark"),
    ("daily-quiz-1", "Pass a Mastery Quiz", "Complete one quiz inside any language.", 1, "quiz", 45, "trophy"),
]

class Command(BaseCommand):
    help = "Populate MyLearns database with 12 languages, 10 modules, lessons, badges, and daily missions."

    def handle(self, *args, **options):
        self.stdout.write("Seeding MyLearns modules...")
        for slug, title, subtitle, desc, icon, xp, order, tag in MODULES_DATA:
            LearningModule.objects.update_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "subtitle": subtitle,
                    "description": desc,
                    "icon": icon,
                    "xp_reward": xp,
                    "order": order,
                    "accent_tag": tag,
                },
            )

        self.stdout.write("Seeding 12 languages & realistic lesson content...")
        lang_map = {}
        for item in LANGUAGES_DATA:
            lang, _ = Language.objects.update_or_create(
                code=item["code"],
                defaults={
                    "name": item["name"],
                    "speech_code": item["speech_code"],
                    "native_name": item["native_name"],
                    "flag_emoji": item["flag_emoji"],
                    "script_name": item["script_name"],
                    "symbol_char": item["symbol_char"],
                    "greeting": item["greeting"],
                    "greeting_phonetic": item["greeting_phonetic"],
                    "greeting_meaning": item["greeting_meaning"],
                    "difficulty": item["difficulty"],
                    "region_label": item["region_label"],
                    "description": item["description"],
                    "career_note": item["career_note"],
                    "order": item["order"],
                },
            )
            lang_map[item["code"]] = lang

            # Clear and rebuild lessons cleanly only when empty to preserve user progress FKs
            if lang.lesson_items.exists():
                continue

            # 1. Vocabulary
            for idx, (term, phonetic, meaning, example) in enumerate(item["vocab"], start=1):
                LessonItem.objects.create(
                    language=lang,
                    module_slug="vocabulary",
                    title=term,
                    target_text=term,
                    phonetic=phonetic,
                    translation=meaning,
                    example_sentence=example,
                    example_translation=f"Example usage of {term} ({meaning}).",
                    xp_reward=20,
                    order=idx,
                )

            # 2. Alphabet & Pronunciation
            for idx, (char, sound, cue, tip) in enumerate(item["alpha"], start=1):
                LessonItem.objects.create(
                    language=lang,
                    module_slug="alphabet",
                    title=f"Sound: {char}",
                    target_text=char,
                    phonetic=sound,
                    translation=cue,
                    explanation=tip,
                    xp_reward=25,
                    order=idx,
                )

            # 3. Grammar
            g_title, g_rule, g_ex, g_note = item["grammar"]
            LessonItem.objects.create(
                language=lang,
                module_slug="grammar",
                title=g_title,
                target_text=g_ex,
                translation=g_rule,
                explanation=g_note,
                xp_reward=25,
                order=1,
            )

            # 4. Speaking
            s_text, s_phon, s_meaning = item["speaking"]
            LessonItem.objects.create(
                language=lang,
                module_slug="speaking",
                title="Natural Expression",
                prompt="Listen to the native cadence, then repeat aloud using your microphone.",
                target_text=s_text,
                phonetic=s_phon,
                translation=s_meaning,
                xp_reward=30,
                order=1,
            )

            # 5. Listening
            l_text, l_q, l_opts, l_ans = item["listening"]
            LessonItem.objects.create(
                language=lang,
                module_slug="listening",
                title="Audio Comprehension",
                prompt=l_q,
                target_text=l_text,
                translation=l_ans,
                options_json=l_opts,
                correct_answer=l_ans,
                xp_reward=25,
                order=1,
            )

            # 6. Reading
            r_text, r_trans = item["reading"]
            LessonItem.objects.create(
                language=lang,
                module_slug="reading",
                title=f"Short Passage · {item['name']}",
                target_text=r_text,
                translation=r_trans,
                xp_reward=25,
                order=1,
            )

            # 7. Writing
            w_prompt, w_sample = item["writing"]
            LessonItem.objects.create(
                language=lang,
                module_slug="writing",
                title="Guided Composition",
                prompt=w_prompt,
                target_text=w_sample,
                translation=w_sample,
                xp_reward=30,
                order=1,
            )

            # 8. Translation
            t_src, t_dst = item["translation"]
            LessonItem.objects.create(
                language=lang,
                module_slug="translation",
                title="Signature Phrase Bridge",
                prompt="Translate this expression into English (or reveal the natural translation).",
                target_text=t_src,
                translation=t_dst,
                xp_reward=25,
                order=1,
            )

            # 9. Daily Challenges
            c_q, c_opts, c_ans = item["challenge"]
            LessonItem.objects.create(
                language=lang,
                module_slug="daily-challenges",
                title="Today's Lightning Challenge",
                prompt=c_q,
                target_text=c_q,
                translation=c_ans,
                options_json=c_opts,
                correct_answer=c_ans,
                xp_reward=45,
                order=1,
            )

            # 10. Quizzes
            for idx, (q_text, q_opts, q_ans) in enumerate(item["quiz"], start=1):
                LessonItem.objects.create(
                    language=lang,
                    module_slug="quizzes",
                    title=f"Question {idx}",
                    prompt=q_text,
                    target_text=q_text,
                    translation=q_ans,
                    options_json=q_opts,
                    correct_answer=q_ans,
                    xp_reward=30,
                    order=idx,
                )

        self.stdout.write("Seeding badges and daily missions...")
        for slug, title, desc, icon, cat, r_type, r_val, bonus, order in BADGES_DATA:
            Badge.objects.update_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "description": desc,
                    "icon": icon,
                    "category": cat,
                    "requirement_type": r_type,
                    "requirement_value": r_val,
                    "xp_bonus": bonus,
                    "order": order,
                },
            )

        for slug, title, desc, target, m_type, xp, icon in MISSIONS_DATA:
            DailyMission.objects.update_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "description": desc,
                    "target_count": target,
                    "mission_type": m_type,
                    "xp_reward": xp,
                    "icon": icon,
                },
            )

        self.stdout.write(self.style.SUCCESS("MyLearns seed complete! (12 languages, 10 modules, badges, and daily missions)"))
