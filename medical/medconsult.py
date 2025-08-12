import gradio as gr
import google.generativeai as genai
from datetime import datetime
import json

# Configure Gemini API
GEMINI_API_KEY = "AIzaSyBPRNB8vfiRpUKrL4b-WHd-q2KbjLQKm0E"  # Replace with your actual API key

# Initialize Gemini API (with error handling)
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-1.5-pro')  # Using stable model
    print("✅ Gemini API configured successfully")
except Exception as e:
    print(f"❌ Error configuring Gemini API: {e}")
    model = None

# Doctor specializations
SPECIALIZATIONS = [
    "Dermatologist",
    "Gynecologist", 
    "Cardiologist",
    "Neurologist",
    "Orthopedist"
]

# Common symptoms for each specialization
SYMPTOMS = {
    "Dermatologist": [
        "Skin rash", "Acne", "Dry skin", "Itching", "Skin discoloration",
        "Hair loss", "Nail problems", "Moles/skin growths", "Eczema", "Psoriasis"
    ],
    "Gynecologist": [
        "Irregular periods", "Heavy bleeding", "Pelvic pain", "Vaginal discharge",
        "Painful periods", "Missed periods", "Breast pain", "Urinary issues",
        "Menopause symptoms", "Fertility concerns"
    ],
    "Cardiologist": [
        "Chest pain", "Shortness of breath", "Heart palpitations", "Dizziness",
        "Fatigue", "Swollen legs/ankles", "High blood pressure", "Irregular heartbeat",
        "Fainting", "Exercise intolerance"
    ],
    "Neurologist": [
        "Headaches", "Memory problems", "Seizures", "Numbness/tingling",
        "Muscle weakness", "Balance problems", "Vision changes", "Speech difficulties",
        "Tremors", "Sleep disorders"
    ],
    "Orthopedist": [
        "Joint pain", "Back pain", "Neck pain", "Muscle pain", "Stiffness",
        "Limited range of motion", "Swelling", "Bone pain", "Sports injury", "Arthritis"
    ]
}

# Global variables to store patient data
patient_data = {}
conversation_history = []

def register_patient(name, age, gender, phone, medical_history, current_medications, allergies):
    """Register patient with basic information"""
    global patient_data
    
    if not name or not age or not gender or not phone:
        return "Please fill in all required fields (Name, Age, Gender, Phone)", "", []
    
    try:
        age = int(age)
        if age <= 0 or age > 150:
            return "Please enter a valid age", "", []
    except:
        return "Please enter a valid age", "", []
    
    patient_data = {
        "name": name,
        "age": age,
        "gender": gender,
        "phone": phone,
        "medical_history": medical_history,
        "current_medications": current_medications,
        "allergies": allergies,
        "registration_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    success_msg = f"✅ Patient registered successfully!\n\nWelcome, {name}!\nYou can now select a doctor specialization and symptoms."
    
    # Return updated specialization choices
    return success_msg, gr.update(choices=SPECIALIZATIONS, value=None, interactive=True), []

def update_symptoms(specialization):
    """Update symptom checkboxes based on selected specialization"""
    if not specialization or specialization not in SYMPTOMS:
        return gr.update(choices=[], value=[], interactive=False)
    
    return gr.update(choices=SYMPTOMS[specialization], value=[], interactive=True)

def generate_doctor_response(specialization, selected_symptoms, user_message, chat_history):
    """Generate doctor response using Gemini API"""
    global patient_data, conversation_history
    
    # Clear any previous errors
    error_msg = ""
    
    # Validation checks
    if not patient_data:
        return chat_history, "", "❌ Please register as a patient first!"
    
    if not specialization:
        return chat_history, "", "❌ Please select a doctor specialization!"
    
    if not user_message.strip():
        return chat_history, "", "❌ Please enter your message!"
    
    # Check if Gemini API is configured
    if model is None or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        # Fallback: Use a mock doctor response for demonstration
        doctor_response = get_mock_doctor_response(specialization, selected_symptoms, user_message)
    else:
        try:
            # Prepare context for the AI doctor
            patient_info = f"""
            Patient Information:
            - Name: {patient_data['name']}
            - Age: {patient_data['age']}
            - Gender: {patient_data['gender']}
            - Medical History: {patient_data.get('medical_history', 'None provided')}
            - Current Medications: {patient_data.get('current_medications', 'None')}
            - Allergies: {patient_data.get('allergies', 'None')}
            """
            
            symptoms_text = ", ".join(selected_symptoms) if selected_symptoms else "None selected"
            
            system_prompt = f"""
            You are an experienced {specialization} providing medical consultation. 
            
            {patient_info}
            
            Selected Symptoms: {symptoms_text}
            
            Guidelines:
            1. Be professional, empathetic, and thorough
            2. Ask relevant follow-up questions if needed
            3. Provide medical advice based on symptoms and patient history
            4. Suggest appropriate medications when necessary (include dosage and duration)
            5. Recommend when to seek immediate medical attention
            6. Always remind that this is a consultation and not a replacement for in-person examination
            7. Be specific about medication names, dosages, and instructions
            
            Patient's message: {user_message}
            """
            
            response = model.generate_content(system_prompt)
            doctor_response = response.text
            
        except Exception as e:
            print(f"API Error: {e}")
            doctor_response = get_mock_doctor_response(specialization, selected_symptoms, user_message)
            error_msg = "⚠️ Using demo mode - Add your Gemini API key for full functionality"
    
    # Add to conversation history
    conversation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "patient": user_message,
        "doctor": doctor_response,
        "symptoms": selected_symptoms
    })
    
    # Update chat history for display
    chat_history.append([user_message, doctor_response])
    
    return chat_history, "", error_msg

def get_mock_doctor_response(specialization, selected_symptoms, user_message):
    """Generate mock doctor response for demonstration when API is not available"""
    symptoms_text = ", ".join(selected_symptoms) if selected_symptoms else "no specific symptoms selected"
    
    mock_responses = {
        "Dermatologist": f"""
        Thank you for your consultation, {patient_data['name']}. 

        Based on your concern about {user_message.lower()} and the symptoms you've selected ({symptoms_text}), I can provide the following guidance:

        **Assessment:**
        - Your age ({patient_data['age']}) and symptoms suggest this could be a common dermatological condition
        - The combination of {symptoms_text} needs proper evaluation

        **Recommendations:**
        1. **Topical Treatment**: Consider applying a gentle moisturizer twice daily
        2. **Avoid Irritants**: Stay away from harsh soaps and fragrances
        3. **Medication**: You may try over-the-counter hydrocortisone cream (0.5%) for 5-7 days

        **When to seek immediate care:**
        - If symptoms worsen rapidly
        - Signs of infection (pus, increased redness, warmth)
        - If you develop fever

        **Important:** This is a virtual consultation. Please visit a dermatologist in person for proper examination and diagnosis.

        Do you have any other concerns or questions?
        """,
        
        "Cardiologist": f"""
        Hello {patient_data['name']}, 

        Thank you for consulting me about {user_message.lower()}. Given your symptoms ({symptoms_text}), let me provide you with some guidance:

        **Assessment:**
        - At {patient_data['age']} years old, cardiovascular health is important to monitor
        - Your symptoms need careful evaluation

        **Immediate Recommendations:**
        1. **Lifestyle**: Maintain regular exercise (as tolerated)
        2. **Diet**: Reduce sodium intake, increase fruits and vegetables
        3. **Monitoring**: Check blood pressure regularly

        **Medication (if appropriate):**
        - Consider low-dose aspirin (81mg daily) - consult your physician first
        - If you have hypertension: ACE inhibitors may be recommended

        **⚠️ Seek immediate medical attention if:**
        - Severe chest pain
        - Shortness of breath at rest
        - Fainting or severe dizziness

        **Important:** Cardiac conditions require in-person evaluation. Please schedule an appointment for proper testing (ECG, echocardiogram if needed).

        Any other questions about your heart health?
        """,
        
        "Gynecologist": f"""
        Dear {patient_data['name']},

        Thank you for your consultation regarding {user_message.lower()}. Considering your symptoms ({symptoms_text}), here's my assessment:

        **Clinical Evaluation:**
        - Your age ({patient_data['age']}) and symptoms provide important context
        - These concerns are common and often treatable

        **Treatment Recommendations:**
        1. **Lifestyle**: Maintain good hygiene, wear breathable cotton underwear
        2. **Diet**: Stay hydrated, consider probiotics
        3. **Monitoring**: Track your symptoms and menstrual cycle

        **Possible Medications:**
        - For infections: Antifungal cream (if yeast infection suspected)
        - For irregular periods: May need hormonal evaluation
        - Pain management: Ibuprofen 400mg as needed

        **Follow-up needed if:**
        - Symptoms persist beyond 7 days
        - Severe pain or fever
        - Unusual discharge or bleeding

        **Important:** Gynecological health requires proper examination. Please schedule an in-person appointment for accurate diagnosis.

        Do you have any other women's health concerns?
        """
    }
    
    # Default response for other specializations
    default_response = f"""
    Hello {patient_data['name']},

    Thank you for consulting me about {user_message.lower()}. As a {specialization}, I've reviewed your symptoms ({symptoms_text}).

    **My Assessment:**
    - Your age ({patient_data['age']}) and symptoms require careful evaluation
    - These concerns fall within my specialty area

    **General Recommendations:**
    1. **Rest and Recovery**: Allow your body time to heal
    2. **Hydration**: Drink plenty of water
    3. **Monitor Symptoms**: Keep track of any changes

    **When to seek immediate care:**
    - If symptoms worsen significantly
    - Development of fever or severe pain
    - Any concerning new symptoms

    **Important:** This virtual consultation cannot replace a physical examination. Please schedule an in-person appointment for proper diagnosis and treatment.

    What other concerns would you like to discuss?
    """
    
    return mock_responses.get(specialization, default_response)

def clear_chat():
    """Clear the chat history"""
    global conversation_history
    conversation_history = []
    return [], ""

def export_consultation():
    """Export consultation history as formatted text"""
    global patient_data, conversation_history
    
    if not patient_data or not conversation_history:
        return "No consultation data to export"
    
    # Create formatted text report
    report = f"""
╔═══════════════════════════════════════════════════════════════════
║                    MEDICAL CONSULTATION REPORT
╚═══════════════════════════════════════════════════════════════════

📋 PATIENT INFORMATION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Name:                   {patient_data['name']}
Age:                    {patient_data['age']} years
Gender:                 {patient_data['gender']}
Phone:                  {patient_data['phone']}
Registration Date:      {patient_data['registration_time']}

Medical History:        {patient_data.get('medical_history', 'None provided')}
Current Medications:    {patient_data.get('current_medications', 'None')}
Known Allergies:        {patient_data.get('allergies', 'None')}

╔═══════════════════════════════════════════════════════════════════
║                    CONSULTATION HISTORY
╚═══════════════════════════════════════════════════════════════════

"""
    
    # Add each consultation exchange
    for i, exchange in enumerate(conversation_history, 1):
        symptoms_text = ", ".join(exchange['symptoms']) if exchange['symptoms'] else "None"
        
        report += f"""
┌─────────────────────────────────────────────────────────────────────
│ CONSULTATION #{i} - {exchange['timestamp']}
└─────────────────────────────────────────────────────────────────────

👤 PATIENT SYMPTOMS SELECTED:
{symptoms_text}

👤 PATIENT MESSAGE:
{exchange['patient']}

👨‍⚕️ DOCTOR RESPONSE:
{exchange['doctor']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

"""
    
    # Add footer
    report += f"""
╔═══════════════════════════════════════════════════════════════════
║                    REPORT SUMMARY
╚═══════════════════════════════════════════════════════════════════

Total Consultations:    {len(conversation_history)}
Report Generated:       {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

⚠️  MEDICAL DISCLAIMER:
This virtual consultation is for informational purposes only and does not 
replace professional medical advice, diagnosis, or treatment. Always seek 
the advice of qualified healthcare providers for any medical concerns.

═══════════════════════════════════════════════════════════════════════
                    END OF MEDICAL CONSULTATION REPORT
═══════════════════════════════════════════════════════════════════════
"""
    
    return report

# Create Gradio Interface
with gr.Blocks(title="Medical Consultation System", theme=gr.themes.Soft()) as app:
    
    gr.Markdown("# 🏥 Medical Consultation System")
    gr.Markdown("Connect with specialized doctors for professional medical consultation")
    
    with gr.Tab("📋 Patient Registration"):
        gr.Markdown("## Patient Information")
        
        with gr.Row():
            with gr.Column():
                name_input = gr.Textbox(label="Full Name *", placeholder="Enter your full name")
                age_input = gr.Textbox(label="Age *", placeholder="Enter your age")
                gender_input = gr.Dropdown(
                    choices=["Male", "Female", "Other"], 
                    label="Gender *"
                )
                phone_input = gr.Textbox(label="Phone Number *", placeholder="Enter phone number")
            
            with gr.Column():
                medical_history = gr.Textbox(
                    label="Medical History", 
                    placeholder="Previous illnesses, surgeries, chronic conditions...",
                    lines=3
                )
                current_medications = gr.Textbox(
                    label="Current Medications", 
                    placeholder="List any medications you are currently taking...",
                    lines=2
                )
                allergies = gr.Textbox(
                    label="Known Allergies", 
                    placeholder="Drug allergies, food allergies, etc...",
                    lines=2
                )
        
        register_btn = gr.Button("Register Patient", variant="primary", size="lg")
        registration_status = gr.Textbox(label="Registration Status", interactive=False)
    
    with gr.Tab("👨‍⚕️ Doctor Consultation"):
        gr.Markdown("## Select Doctor & Symptoms")
        
        with gr.Row():
            with gr.Column(scale=1):
                specialization_dropdown = gr.Dropdown(
                    choices=[],
                    label="Select Doctor Specialization",
                    interactive=False
                )
                
                symptoms_checkbox = gr.CheckboxGroup(
                    choices=[],
                    label="Select Your Symptoms",
                    interactive=False
                )
            
            with gr.Column(scale=2):
                chatbot = gr.Chatbot(
                    label="Consultation Chat",
                    height=400,
                    placeholder="Select a specialization and start your consultation..."
                )
                
                with gr.Row():
                    msg_input = gr.Textbox(
                        label="Your Message",
                        placeholder="Describe your symptoms and concerns...",
                        lines=2,
                        scale=4
                    )
                    send_btn = gr.Button("Send", variant="primary", scale=1)
                
                error_output = gr.Textbox(label="Status", interactive=False, visible=True)
        
        with gr.Row():
            clear_btn = gr.Button("Clear Chat", variant="secondary")
            export_btn = gr.Button("Export Consultation", variant="secondary")
    
    with gr.Tab("📄 Consultation Summary"):
        gr.Markdown("## Consultation Report")
        gr.Markdown("Export your complete medical consultation history as a formatted text report")
        export_output = gr.Textbox(
            label="Medical Consultation Report", 
            lines=20, 
            max_lines=30,
            interactive=False,
            placeholder="Complete your consultation first, then click 'Export Consultation' to generate your report..."
        )
    
    # Event handlers
    register_btn.click(
        register_patient,
        inputs=[name_input, age_input, gender_input, phone_input, 
                medical_history, current_medications, allergies],
        outputs=[registration_status, specialization_dropdown, symptoms_checkbox]
    )
    
    specialization_dropdown.change(
        update_symptoms,
        inputs=[specialization_dropdown],
        outputs=[symptoms_checkbox]
    )
    
    send_btn.click(
        generate_doctor_response,
        inputs=[specialization_dropdown, symptoms_checkbox, msg_input, chatbot],
        outputs=[chatbot, msg_input, error_output]
    )
    
    msg_input.submit(
        generate_doctor_response,
        inputs=[specialization_dropdown, symptoms_checkbox, msg_input, chatbot],
        outputs=[chatbot, msg_input, error_output]
    )
    
    clear_btn.click(
        clear_chat,
        outputs=[chatbot, error_output]
    )
    
    export_btn.click(
        export_consultation,
        outputs=[export_output]
    )

# Launch the application
if __name__ == "__main__":
    print("🏥 Starting Medical Consultation System...")
    print("⚠️  Remember to replace 'YOUR_GEMINI_API_KEY_HERE' with your actual Gemini API key")
    app.launch(
        server_name="localhost",
        server_port=7863,
        share=False,
        debug=True
    )