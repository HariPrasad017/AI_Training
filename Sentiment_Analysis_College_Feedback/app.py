
# STEP 1: Import libraries
import gradio as gr
import spaces
from textblob import TextBlob

# STEP 2: Define sentiment analysis function
# STEP 3: Validate input
# STEP 4: Perform sentiment analysis
# STEP 5: Classify sentiment
@spaces.GPU(duration=5)
def analyze_sentiment(feedback):

    if not feedback or not feedback.strip():
        return "Please enter your feedback."

    # Analyze feedback
    analysis = TextBlob(feedback)
    polarity = analysis.sentiment.polarity

    # Classify sentiment
    if polarity > 0:
        sentiment = "Positive 😊"
    elif polarity < 0:
        sentiment = "Negative 😞"
    else:
        sentiment = "Neutral 😐"

    # STEP 6: Generate result
    return f"""
Sentiment: {sentiment}

Polarity Score: {polarity:.2f}
"""

# STEP 7: Create Gradio interface
demo = gr.Interface(

    fn=analyze_sentiment,

    # STEP 8: Input component
    inputs=gr.Textbox(
        lines=5,
        placeholder="Enter your college feedback here...",
        label="College Feedback"
    ),

    # STEP 9: Output component
    outputs=gr.Textbox(
        label="Sentiment Result"
    ),

    # STEP 10: Application details
    title="College Feedback Sentiment Analysis",

    description=(
        "Analyze student feedback and identify "
        "whether it is Positive, Negative, or Neutral."
    ),

    examples=[
        ["The teaching quality is excellent and faculty are very supportive."],
        ["The college infrastructure is poor and classrooms are uncomfortable."],
        ["The college has an average library and laboratory facilities."]
    ]
)

# STEP 11: Launch application
demo.launch()
