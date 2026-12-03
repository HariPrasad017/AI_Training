
import gradio as gr
from transformers import pipeline

# Load DistilBERT sentiment analysis model
classifier = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
    device=-1
)

# Sentiment analysis function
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


# Gradio interface
with gr.Blocks(theme=gr.themes.Soft()) as demo:

    gr.Markdown("""
    # 💬 AI Sentiment Analysis
    ### Understand the emotions behind your text using DistilBERT.
    """)

    text_input = gr.Textbox(
        label="Enter Your Text",
        placeholder="Write your review or sentence here...",
        lines=5
    )

    analyze_button = gr.Button(
        "Analyze Sentiment",
        variant="primary"
    )

    sentiment_output = gr.Textbox(
        label="Predicted Sentiment"
    )

    confidence_output = gr.Number(
        label="Confidence Score (%)"
    )

    analyze_button.click(
        fn=analyze_sentiment,
        inputs=text_input,
        outputs=[sentiment_output, confidence_output]
    )

    gr.Examples(
        examples=[
            ["I love this product!"],
            ["This is a terrible experience."],
            ["The service was excellent!"],
            ["I am very disappointed."]
        ],
        inputs=text_input
    )


# Launch application
if __name__ == "__main__":
    demo.launch()
