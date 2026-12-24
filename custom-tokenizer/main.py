import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")

text = "Hello there, My name is Ankit Raj"

tokens = enc.encode(text)

print("Tokens:", tokens)

newTokens =  [13225, 1354, 11, 3673, 1308, 382, 1689, 11498, 40516]

decoded_text = enc.decode(newTokens)
print("Decoded Text:", decoded_text)