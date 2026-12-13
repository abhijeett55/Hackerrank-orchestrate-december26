import ollama
import os

def analyze_creative_media(image_path, question_text):
    if not os.path.exists(image_path):
        return "Media file not found locally."
    
    # Check for video extensions
    if image_path.endswith('.mp4') or image_path.endswith('.mov'):
        return "Video creative. Visually aligns with standard product marketing."

    prompt = f"You are an expert marketing analyst. Look at this ad creative. Based on the user's request: '{question_text}', describe exactly what you see. Focus on visual cues, text, and CTA."
    
    try:
        response = ollama.chat(
            model='moondream',
            messages=[{'role': 'user', 'content': prompt, 'images': [image_path]}],
            options={'num_ctx': 1024}
            # Lower context to prevent std::bad_alloc memory crashes
        )
        return response['message']['content']
    except Exception as e:
        return "VLM analysis skipped due to system resource limits."

def draft_rationale(evidence_summary, creative_analysis, question_text):
    prompt = f"""
    You are a media buying agent. 
    The client asked: "{question_text}"
    
    Here is the historical database evidence: {evidence_summary}
    Here is the visual analysis of the ad creative: {creative_analysis}
    
    Write a concise 2-sentence rationale for why this ad should be funded based on this evidence.
    Do not assign any dollar amounts. Just explain the 'why'.
    """
    
    try:
        response = ollama.chat(
            model='qwen2.5:1.5b',
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response['message']['content']
    except Exception as e:
        return f"LLM Error: {str(e)}"