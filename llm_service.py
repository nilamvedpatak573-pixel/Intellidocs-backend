import ollama
import os
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

print("GROQ_API_KEY =", os.getenv("GROQ_API_KEY"))


def build_prompt(question, context):
    prompt = f"""
You are an Enterprise knowledge Assistant.

Answer ONLY using the provided context.

If the answer is not present in the context,
reply:
"I don't have enough information to answer this."

Context:
{context}

Question:
{question}

Answer:
"""
    return prompt

def ask_question_to_ollama(prompt):
    response = ollama.chat(model = "llama3.1", messages = [
        {
            "role": "user",
            "content": prompt
        }
    ])
    return response["message"]["content"]

def ask_question_to_groq(prompt):
    # ADD THESE TWO LINES
    print("GROQ_API_KEY =", os.getenv("GROQ_API_KEY"))
    print("-----------------------------------------")

    client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

    response = client.chat.completions.create(
        model = "llama-3.3-70b-versatile",
        messages = [
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature = 0.3,
        max_completion_tokens = 500
    )    

    return response.choices[0].message.content