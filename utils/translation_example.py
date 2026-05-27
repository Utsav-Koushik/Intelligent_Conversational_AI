from deep_translator import GoogleTranslator

def translate_text_simple(text: str, dest: str) -> str:
    """
    Simple translation function similar to googletrans example.
    """
    translator = GoogleTranslator(target=dest)
    result = translator.translate(text)
    return result

# Example usage, similar to the googletrans code
if __name__ == "__main__":
    result = translate_text_simple("Good Morning", "fr")
    print(result)  # Output: Bonjour
