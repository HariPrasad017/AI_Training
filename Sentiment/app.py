
import spaces  # Must be imported first
import gradio as gr
from transformers import pipeline

# Load DistilBERT on CPU
classifier = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
    device=-1
)

# This is the actual Gradio event handler
@spaces.GPU(duration=60)
def analyze_sentiment(text):

    if not text or not text.strip():
        return "Please enter some text!", 0

    prediction = classifier(text[:512])[0]

    sentiment = prediction["label"]
    confidence = round(prediction["score"] * 100, 2)

    if sentiment == "POSITIVE":
        result = "😊 Positive Sentiment"
    else:
        result = "😞 Negative Sentiment"

    return result, confidence


with gr.Blocks(theme=gr.themes.Soft()) as demo:

    gr.Markdown("""
    # 💬 AI Sentiment Analysis
    ### Analyze emotions in text using DistilBERT.
    """)

    text_input = gr.Textbox(
        label="Enter your text",
        placeholder="Write your review here...",
        lines=5
    )

    analyze_button = gr.Button(
        "Analyze Sentiment",
        variant="primary"
    )

    sentiment_output = gr.Textbox(label="Sentiment")
    confidence_output = gr.Number(label="Confidence (%)")

    analyze_button.click(
        fn=analyze_sentiment,
        inputs=text_input,
        outputs=[sentiment_output, confidence_output]
    )

    gr.Examples(
        examples=[
            ["I absolutely love this product!"],
            ["This is a terrible experience."],
            ["The service was excellent!"],
            ["I am very disappointed."]
        ],
        inputs=text_input
    )

if __name__ == "__main__":
    demo.launch()
