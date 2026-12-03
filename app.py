
import gradio as gr
from textblob import TextBlob

def analyze_sentiment(feedback):
    if not feedback.strip():
        return "Please enter your feedback."

    analysis = TextBlob(feedback)
    polarity = analysis.sentiment.polarity

    if polarity > 0:
        sentiment = "Positive 😊"
    elif polarity < 0:
        sentiment = "Negative 😞"
    else:
        sentiment = "Neutral 😐"

    return f"""
    Sentiment: {sentiment}

    Polarity Score: {polarity:.2f}
    """

demo = gr.Interface(
    fn=analyze_sentiment,
    inputs=gr.Textbox(
        lines=5,
        placeholder="Enter your college feedback here...",
        label="College Feedback"
    ),
    outputs=gr.Textbox(label="Sentiment Result"),
    title="College Feedback Sentiment Analysis",
    description="Analyze student feedback and identify whether it is Positive, Negative, or Neutral.",
    examples=[
        ["The teaching quality is excellent and faculty are very supportive."],
        ["The college infrastructure is poor and classrooms are uncomfortable."],
        ["The college has an average library and laboratory facilities."]
    ]
)

demo.launch()
