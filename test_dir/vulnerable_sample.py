# vulnerable_sample.py
user_input = "2 + 2"
result = eval(user_input)  # This is an unsafe function call
print(result)
