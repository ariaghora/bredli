# Differential test for pickle.dumps/loads and email.message.EmailMessage
import email.message
import pickle

data = {"nums": [1, 2, 3], "nested": (True, None, "abc", 3.5)}
print("pickle:", pickle.loads(pickle.dumps(data)) == data)

msg = email.message.EmailMessage()
msg["Subject"] = "Hello Canopy"
msg["From"] = "a@example.com"
msg["To"] = "b@example.com"
msg.set_content("Body text")
print("email:", msg["Subject"], msg.get_content().strip())
