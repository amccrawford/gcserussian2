import replicate

input = {
    "text": "Опиши эту фотографию.",
    "emotion": "happy",
    "voice_id": "Deep_Voice_Man",
    "language_boost": "Russian",
    "english_normalization": False
}

output = replicate.run(
    "minimax/speech-02-turbo",
    input=input
)

# To access the file URL:
print(output.url())
#=> "https://replicate.delivery/.../output.mp3"

# To write the file to disk:
with open("output.mp3", "wb") as file:
    file.write(output.read())
#=> output.mp3 written to disk