import replicate

output = replicate.run(
    "black-forest-labs/flux-schnell",
    input={
        "prompt": "A vibrant, wide-angle shot of a large international charity fun run taking place on a sunny day in a bustling city street. Hundreds of diverse participants of all ages and backgrounds are visible, running and walking together. They are wearing brightly colored sports t-shirts, many featuring the logo of a 'благотворительная организация' (charity) and slogans like 'против бедности' (against poverty) or 'спорт за мир'. Some runners are holding small flags representing different nations, such as the Netherlands or India, highlighting the international aspect. The street is lined with cheering spectators and large banners promoting the event and its good cause. In the background, modern city buildings rise, with a clear blue sky above. The mood is energetic, joyful, and full of community spirit and hope.",
        "go_fast": True,
        "megapixels": "1",
        "num_outputs": 1,
        "aspect_ratio": "1:1",
        "output_format": "webp",
        "output_quality": 80,
        "num_inference_steps": 4
    }
)

# To access the file URL:
print(output[0].url())
#=> "http://example.com"

# To write the file to disk:
with open("my-image.png", "wb") as file:
    file.write(output[0].read())