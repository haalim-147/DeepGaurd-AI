def analyze_image(image_path):
    original_image = Image.open(image_path)

    filename = original_image.filename
    image_format = original_image.format
    width = original_image.width
    height = original_image.height

    rgb_image = original_image.convert("RGB")

    predictions = _detector(rgb_image)

    # Debug ke liye predictions ek file mein save kar rahe hain
    with open("debug_predictions.txt", "a") as f:
        f.write(f"{filename}: {predictions}\n")

    top_prediction = max(predictions, key=lambda p: p["score"])

    result = "Fake" if top_prediction["label"] == "Fake" else "Real"

    return {
        "filename": filename,
        "format": image_format,
        "width": width,
        "height": height,
        "result": result,
        "confidence": round(top_prediction["score"], 4)
    }