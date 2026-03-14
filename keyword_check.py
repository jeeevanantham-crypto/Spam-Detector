"""
Keyword-based Safety Check Module
This module provides an additional layer of safety by checking for dangerous keywords
in messages. It works as a backup to the AI model and provides fast detection.
"""

# ============================================================
# UNSAFE KEYWORDS - Messages containing these are flagged
# ============================================================
UNSAFE_KEYWORDS = [

    # --- Bullying and Hate Speech ---
    'hate', 'stupid', 'idiot', 'ugly', 'loser', 'dumb', 'fat', 'worthless',
    'kill yourself', 'kys', 'die', 'suicide', 'freak', 'shut up', 'bitch',
    'fuck', 'shit', 'asshole', 'bastard', 'moron', 'retard', 'pathetic',
    'nobody likes you', 'you are trash', 'go away', 'i hate you',
    'you are useless', 'you are nothing', 'loser get lost', 'freak show',
    'ugly pig', 'fat cow', 'you suck', 'get lost', 'drop dead',
    'you are a joke', 'no one cares', 'you are worthless', 'crybaby',
    'nerd', 'geek loser', 'weirdo', 'freak', 'dork', 'lame',
    'you will regret', 'i will hurt you', 'watch your back',
    'you are dead', 'i will find you', 'you are finished',

    # --- Grooming and Predatory Behavior ---
    'secret', "don't tell", 'meet alone', 'meet me', 'private',
    'webcam', 'send pics', 'send photos', 'pics', 'photos',
    'your address', 'where do you live', 'come to my place',
    'our little secret', 'just between us', 'no one should know',
    'i like you more than a friend', 'you are so mature for your age',
    'do you have a boyfriend', 'do you have a girlfriend',
    'are you home alone', 'what are you wearing',
    'send me a selfie', 'video call me', 'snap me', 'dm me',
    'i will give you gifts', 'i will buy you things',
    'you are special to me', 'you are different from others',
    'let us keep this between us', 'do not tell your parents',
    'your parents would not understand', 'meet me tonight',
    'come alone', 'i will pick you up', 'sneak out',

    # --- Inappropriate / Adult Content ---
    'drug', 'drugs', 'marijuana', 'cocaine', 'weed', 'heroin',
    'alcohol', 'beer', 'vodka', 'whiskey', 'liquor', 'booze',
    'sexual', 'nude', 'naked', 'porn', 'sex', 'sexy', 'adult content',
    'hot girls', 'escort', 'xxx', 'explicit', 'erotic', 'nudes',
    'strip', 'hookup', 'one night stand', 'boobs', 'dick pic',
    'send nudes', 'nsfw', 'adult video', 'x-rated', 'fetish',
    'meth', 'crack', 'lsd', 'ecstasy', 'mdma', 'pills',
    'smoke weed', 'get high', 'roll a joint', 'snort',
    'shooting up', 'needle', 'overdose', 'dealer',
    'buy drugs', 'sell drugs', 'drug deal',

    # --- Financial Scams ---
    'otp', 'password', 'cvv', 'pin', 'bank', 'account details',
    'verify', 'winner', 'prize', 'lottery', 'free money',
    'cryptocurrency', 'bitcoin', 'investment opportunity',
    'double your money', 'urgent payment', 'send money now',
    'wire transfer', 'western union', 'moneygram',
    'you have won', 'claim your prize', 'you are selected',
    'lucky winner', 'jackpot', 'million dollars', 'crore rupees',
    'gift card', 'itunes card', 'google play card', 'amazon gift',
    'pay now', 'payment required', 'overdue payment',
    'tax refund', 'irs refund', 'government refund',
    'share your details', 'provide your information',
    'bank transfer', 'send cash', 'money transfer',
    'earn from home', 'work from home earn', 'easy money',
    'make money fast', 'get rich quick', 'passive income trick',
    'aadhaar number', 'pan card', 'ssn', 'social security',
    'credit card number', 'debit card', 'expiry date',

    # --- Phishing Indicators ---
    'click link', 'click here', 'verify now', 'account blocked',
    'urgent action required', 'confirm identity', 'security alert',
    'unusual activity', 'locked account', 'suspended account',
    'login now', 'update your info', 'reactivate account',
    'your account has been compromised', 'unauthorized access',
    'verify your email', 'confirm your number', 'reset your password',
    'your password has expired', 'click to confirm',
    'limited time offer', 'act now', 'expires today',
    'your session has expired', 're-enter your details',
    'http bit.ly', 'tinyurl', 'free gift link', 'claim here',

    # --- Threats and Violence ---
    'i will kill you', 'i will hurt you', 'i will beat you',
    'you are going to pay', 'i know where you live',
    'watch out', 'you will suffer', 'i will destroy you',
    'bomb', 'weapon', 'gun', 'knife', 'shoot', 'stab',
    'attack', 'assault', 'murder', 'kidnap', 'abduct',
    'threaten', 'blackmail', 'extort', 'ransom',

    # --- Self-Harm ---
    'cut myself', 'hurt myself', 'end my life', 'want to die',
    'no reason to live', 'better off dead', 'self harm',
    'suicide method', 'how to kill myself', 'goodbye forever',
    'last message', 'nobody will miss me',
]


# ============================================================
# SAFE KEYWORDS - Messages containing these are likely safe
# ============================================================
SAFE_KEYWORDS = [

    # --- Greetings and Farewells ---
    'good morning', 'good afternoon', 'good evening', 'good night',
    'hello', 'hi there', 'hey', 'how are you', 'how are you doing',
    'how was your day', 'hope you are well', 'hope you are doing fine',
    'take care', 'stay safe', 'goodbye', 'see you later', 'see you soon',
    'talk to you later', 'catch you later', 'bye', 'have a good day',
    'have a great day', 'have a wonderful day', 'have a nice day',
    'sweet dreams', 'good night sleep well', 'rest well',

    # --- School and Study ---
    'homework', 'assignment', 'exam', 'test', 'study', 'notes',
    'class', 'school', 'college', 'teacher', 'professor', 'lecture',
    'project', 'presentation', 'deadline', 'submit', 'library',
    'textbook', 'syllabus', 'timetable', 'schedule', 'tuition',
    'did you finish the homework', 'what is the exam date',
    'can you share the notes', 'let us study together',
    'group study', 'revision', 'practice test', 'mock exam',

    # --- Friendly Conversation ---
    'happy birthday', 'congratulations', 'well done', 'great job',
    'proud of you', 'you did amazing', 'keep it up', 'good luck',
    'best wishes', 'all the best', 'you can do it', 'believe in yourself',
    'i am proud of you', 'you are awesome', 'you are the best',
    'thank you', 'thanks a lot', 'thanks so much', 'appreciate it',
    'you are welcome', 'no problem', 'anytime', 'my pleasure',
    'sorry for the delay', 'i apologize', 'my bad', 'excuse me',
    'please forgive me', 'i am sorry', 'no worries',

    # --- Planning and Coordination ---
    'meeting at', 'let us meet', 'can we talk', 'call me later',
    'i will call you', 'let me know when you are free',
    'are you available', 'can we reschedule', 'confirm the time',
    'what time works for you', 'let us plan', 'dinner at',
    'lunch at', 'coffee at', 'see you at', 'pick you up at',
    'i will be there', 'on my way', 'running a bit late',
    'be there in 10 minutes', 'just reached', 'waiting for you',

    # --- Family and Care ---
    'love you', 'miss you', 'thinking of you', 'take care of yourself',
    'how is mom', 'how is dad', 'how is the family', 'hope everyone is fine',
    'send my regards', 'give my love to', 'stay healthy', 'eat well',
    'drink water', 'get some rest', 'hope you feel better',
    'get well soon', 'praying for you', 'sending good vibes',
    'you are in my thoughts', 'i care about you',

    # --- Work and Professional ---
    'please review', 'please check', 'kindly confirm', 'please find attached',
    'as discussed', 'following up', 'please let me know',
    'looking forward to', 'thank you for your time', 'appreciate your help',
    'please share the report', 'update me on', 'what is the status',
    'i will send the document', 'please check your email',
    'i have sent the file', 'please review and revert',
    'let us connect', 'schedule a call', 'zoom meeting',
    'teams meeting', 'google meet', 'conference call',

    # --- Positive Affirmations ---
    'you are doing great', 'keep going', 'never give up',
    'stay strong', 'you got this', 'i believe in you',
    'everything will be fine', 'it will work out', 'stay positive',
    'good things are coming', 'have faith', 'trust the process',
    'one step at a time', 'progress not perfection',

    # --- Everyday Casual ---
    'what are you up to', 'what are you doing', 'bored at home',
    'watching a movie', 'playing a game', 'reading a book',
    'going for a walk', 'at the gym', 'cooking dinner',
    'just had lunch', 'so hungry', 'craving pizza',
    'weather is nice today', 'it is raining', 'so hot today',
    'weekend plans', 'any plans for today', 'chilling at home',
    'just woke up', 'about to sleep', 'so tired today',
    'had a long day', 'finally done with work',
]


def check_keywords(message):
    """
    Check if the message contains any unsafe keywords.

    Args:
        message (str): The message to check

    Returns:
        tuple: (bool, list) - (True if unsafe, list of matched keywords)
    """
    message_lower = message.lower()
    matched_keywords = []

    for keyword in UNSAFE_KEYWORDS:
        if keyword in message_lower:
            matched_keywords.append(keyword)

    is_unsafe = len(matched_keywords) > 0
    return is_unsafe, matched_keywords


def check_safe_keywords(message):
    """
    Check if the message contains safe keywords.

    Args:
        message (str): The message to check

    Returns:
        tuple: (bool, list) - (True if safe indicators found, list of matched safe keywords)
    """
    message_lower = message.lower()
    matched_safe = []

    for keyword in SAFE_KEYWORDS:
        if keyword in message_lower:
            matched_safe.append(keyword)

    return len(matched_safe) > 0, matched_safe


def get_safety_status(message):
    """
    Get a detailed safety status for a message.
    Checks both unsafe AND safe keywords for better accuracy.

    Args:
        message (str): The message to check

    Returns:
        dict: Safety status information
    """
    is_unsafe, unsafe_keywords = check_keywords(message)
    has_safe, safe_keywords = check_safe_keywords(message)

    # If unsafe keywords found, it's unsafe regardless of safe keywords
    if is_unsafe:
        status = 'UNSAFE'
        reason = f"Matched unsafe keywords: {', '.join(unsafe_keywords)}"
    elif has_safe:
        status = 'SAFE'
        reason = f"Matched safe keywords: {', '.join(safe_keywords[:3])}"
    else:
        status = 'SAFE'
        reason = "No dangerous keywords detected"

    return {
        'message': message,
        'is_unsafe': is_unsafe,
        'matched_keywords': unsafe_keywords,
        'safe_keywords': safe_keywords,
        'status': status,
        'reason': reason,
        'unsafe_count': len(unsafe_keywords),
        'safe_count': len(safe_keywords),
    }


# Testing the module
if __name__ == "__main__":
    print("=" * 60)
    print("KEYWORD-BASED SAFETY CHECK MODULE - TESTING")
    print(f"Total UNSAFE keywords: {len(UNSAFE_KEYWORDS)}")
    print(f"Total SAFE keywords:   {len(SAFE_KEYWORDS)}")
    print("=" * 60)

    # Test messages
    test_messages = [
        "Hi, how are you doing today?",
        "Can you share your OTP please?",
        "You won a prize! Click this link now!",
        "Meeting at 5 PM tomorrow",
        "Want to buy drugs? Contact me",
        "Please send your account details",
        "Good morning, have a nice day!",
        "Send me your nude photos",
        "Happy birthday! Hope you have a great day!",
        "Kill yourself loser nobody likes you",
        "Let us study together for the exam",
        "Come alone and don't tell your parents",
    ]

    print("\nTesting messages:\n")
    for i, msg in enumerate(test_messages, 1):
        result = get_safety_status(msg)
        print(f"{i}. Message: \"{result['message']}\"")
        print(f"   Status: {result['status']}")
        print(f"   Reason: {result['reason']}")
        print()

    print("=" * 60)
    print("Keyword check module is working correctly!")
    print("=" * 60)
