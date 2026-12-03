
import gradio as gr
from transformers import pipeline

# Load the sentiment analysis model
classifier = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english"
)

def analyze_sentiment(text):

    if not text or not text.strip():
        return "Please enter some text!", 0

    result = classifier(text[:512])[0]

    label = result["label"]
    confidence = round(result["score"] * 100, 2)

    if label == "POSITIVE":
        output = "😊 Positive Sentiment"
    else:
        output = "😞 Negative Sentiment"

    return output, confidence


with gr.Blocks(theme=gr.themes.Soft()) as demo:

    gr.Markdown("""
    # 💬 AI Sentiment Analysis
    ### Understand the emotions behind your text.
    """)

    input_text = gr.Textbox(
        label="Enter your text",
        placeholder="Type your review or sentence here...",
        lines=5
    )

    button = gr.Button("Analyze Sentiment", variant="primary")

    result = gr.Textbox(label="Sentiment Result")
    confidence = gr.Number(label="Confidence (%)")

    button.click(
        analyze_sentiment,
        inputs=input_text,
        outputs=[result, confidence]
    )

    gr.Examples(
        examples=[
            ["I love this product!"],
            ["This is the worst experience ever."],
            ["The service was excellent."],
            ["I am very disappointed."]
        ],
        inputs=input_text
    )

demo.launch()
