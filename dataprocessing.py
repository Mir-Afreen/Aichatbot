
import nltk
import re
import string

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, WordNetLemmatizer


# Download required NLTK resources
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)


# Initialize NLP tools
stop_words = set(stopwords.words("english"))

# Preserve negation and important conversational words
stop_words = stop_words - {
    "not", "no", "nor",
    "how", "what", "when", "where",
    "who", "why", "you", "i"
}

stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()


def preprocess_text(text):

    # 1. Convert text to lowercase
    text = text.lower()

    # 2. Remove punctuation
    text = text.translate(
        str.maketrans("", "", string.punctuation)
    )

    # 3. Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # 4. Tokenization
    tokens = word_tokenize(text)

    # 5. Remove stopwords
    filtered_words = [
        word for word in tokens
        if word not in stop_words
    ]

    # 6. Stemming
    stemmed_words = [
        stemmer.stem(word)
        for word in filtered_words
    ]

    # 7. Lemmatization
    lemmatized_words = [
        lemmatizer.lemmatize(word)
        for word in filtered_words
    ]

    # Return only lemmatized tokens
    return lemmatized_words





# def preprocess_text(text):
#      # Step 1: Convert to lowercase
#     text = text.lower()
#     # Step 2: Remove punctuation
#     text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
#     # Step 3: Remove extra spaces
#     text = " ".join(text.split())
#     # Step 4: Tokenization
#     tokens = text.split()
#     return tokens