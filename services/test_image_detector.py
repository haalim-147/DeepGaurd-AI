from PIL import Image
from transformers import pipeline

# Model sirf EK dafa load hota hai jab yeh file pehli baar import hoti hai
# (server start hote waqt), taake har upload pe dobara load na karna pade -
# warna har request bohot slow ho jayegi.
#
# Pehli baar chalane pe yeh model internet se download hoga (~300MB),
# isliye pehla request thoda slow hoga, uske baad fast chalega.
_detector = pipeline(
    "image-classification",
    model="prithivMLmods/Deep-Fake-Detector-v2-Model"
)

# Threshold: model ka bias "Deepfake" ki taraf zyada hai (real images bhi
# high confidence se "Deepfake" keh deta hai), isliye 0.5 ki bajaye 0.75
# use kar rahe hain - matlab 75% se kam confidence pe hum "Fake" nahi
# maanenge, "Real" mana jayega
FAKE_THRESHOLD = 0.75


def analyze_image(image_path):
    original_image = Image.open(image_path)

    # IMPORTANT: filename/format/width/height convert() se PEHLE nikaal lo,
    # kyunki .convert("RGB") ek naya image object banata hai jiske paas
    # .filename attribute hota hi nahi - isi wajah se pehle error aa raha tha.
    filename = original_image.filename
    image_format = original_image.format
    width = original_image.width
    height = original_image.height

    rgb_image = original_image.convert("RGB")

    # Model ka output aisa aata hai:
    # [{"label": "Deepfake", "score": 0.91}, {"label": "Realism", "score": 0.09}]
    predictions = _detector(rgb_image)
    print(predictions)

    # Dono labels alag alag nikal lete hain (max() ki bajaye), kyunki hume
    # specifically "Deepfake" wala score chahiye threshold compare karne ke liye
    deepfake_score = next(p["score"] for p in predictions if p["label"] == "Deepfake")

    result = "Fake" if deepfake_score >= FAKE_THRESHOLD else "Real"

    # Confidence hamesha us label ka score hoga jo hum result mein de rahe hain
    confidence = deepfake_score if result == "Fake" else (1 - deepfake_score)

    return {
        "filename": filename,
        "format": image_format,
        "width": width,
        "height": height,
        "result": result,
        "confidence": round(confidence, 4)
    }