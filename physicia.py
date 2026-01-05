

import json
import re
import os
import sys
from typing import Dict, List, Tuple, Any
from datetime import datetime

try:
    import spacy
except ImportError:
    print("Installing required packages...")
    os.system("pip install spacy")
    import spacy

class InteractiveMedicalNLP:
    """Interactive medical NLP processing system"""

    def __init__(self):
        """Initialize the system"""
        self.conversation_history = []
        self.results = {}
        self.initialize_models()

    def initialize_models(self):
        """Initialize NLP models"""
        print("=" * 60)
        print("INITIALIZING MEDICAL NLP PIPELINE")
        print("=" * 60)

        try:
            # Try to load spaCy model
            self.nlp = spacy.load("en_core_web_sm")
            print("✓ spaCy model loaded")
        except:
            print("Downloading spaCy model... This may take a minute.")
            import subprocess
            subprocess.run([sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
                          capture_output=True)
            self.nlp = spacy.load("en_core_web_sm")
            print("✓ spaCy model downloaded and loaded")

        # Initialize medical dictionaries
        self.medical_terms = {
            'symptoms': ['pain', 'discomfort', 'ache', 'stiffness', 'tenderness',
                        'headache', 'backache', 'nausea', 'dizziness', 'fatigue',
                        'fever', 'cough', 'shortness of breath', 'swelling',
                        'rash', 'bleeding', 'bruising', 'inflammation', 'soreness',
                        'weakness', 'numbness', 'tingling', 'itching', 'burning'],
            'treatments': ['physiotherapy', 'medication', 'surgery', 'therapy',
                          'painkillers', 'antibiotics', 'injection', 'operation',
                          'prescription', 'analgesics', 'anti-inflammatory',
                          'rehabilitation', 'exercise', 'rest', 'ice', 'heat'],
            'diagnosis': ['injury', 'infection', 'fracture', 'sprain', 'strain',
                         'disease', 'condition', 'syndrome', 'disorder',
                         'arthritis', 'tendonitis', 'bursitis', 'hernia',
                         'migraine', 'concussion', 'pneumonia', 'bronchitis'],
            'body_parts': ['head', 'neck', 'back', 'chest', 'abdomen', 'arm',
                          'leg', 'hand', 'foot', 'shoulder', 'knee', 'elbow',
                          'wrist', 'ankle', 'hip', 'thigh', 'calf', 'finger',
                          'toe', 'spine', 'rib', 'pelvis']
        }

        print("✓ Medical terminology loaded")
        print("✓ System ready for input")
        print("=" * 60)

    def display_menu(self):
        """Display main menu"""
        print("\n" + "=" * 60)
        print("MEDICAL NLP PROCESSOR - MAIN MENU")
        print("=" * 60)
        print("1. Enter a new medical conversation")
        print("2. Use sample conversation")
        print("3. View previous results")
        print("4. Save results to file")
        print("5. Clear current conversation")
        print("6. Exit")
        print("=" * 60)

    def get_user_choice(self):
        """Get user menu choice"""
        while True:
            try:
                choice = input("\nEnter your choice (1-6): ").strip()
                if choice in ['1', '2', '3', '4', '5', '6']:
                    return int(choice)
                else:
                    print("Please enter a number between 1 and 6")
            except ValueError:
                print("Invalid input. Please enter a number.")

    def input_conversation(self):
        """Get conversation input from user - FIXED VERSION"""
        print("\n" + "=" * 60)
        print("ENTER MEDICAL CONVERSATION")
        print("=" * 60)
        print("\nYou can:")
        print("1. Type conversation line by line")
        print("2. Paste entire conversation (RECOMMENDED)")
        print("3. Go back to menu")

        choice = input("\nChoose input method (1/2/3): ").strip()

        if choice == '3':
            return None

        conversation_lines = []

        if choice == '1':
            print("\nEnter conversation line by line.")
            print("Format: 'Physician: text' or 'Patient: text'")
            print("Type 'END' on a new line to finish.")
            print("Type 'BACK' to go back.\n")

            line_num = 1
            while True:
                try:
                    line = input(f"Line {line_num}: ").strip()
                except EOFError:
                    print("\nEnd of input detected.")
                    break

                if line.upper() == 'END':
                    if conversation_lines:
                        break
                    else:
                        print("Conversation cannot be empty.")
                        continue
                elif line.upper() == 'BACK':
                    return None
                elif line:
                    # Validate format
                    if ':' in line:
                        conversation_lines.append(line)
                        line_num += 1
                    else:
                        print("Please use format: 'Speaker: text'")
                else:
                    print("Empty line ignored.")

        elif choice == '2':
            print("\n" + "=" * 60)
            print("PASTE ENTIRE CONVERSATION")
            print("=" * 60)
            print("\nPaste your conversation below.")
            print("\nIMPORTANT: Make sure each speaker is on a new line:")
            print("Physician: How are you feeling?")
            print("Patient: I have back pain.")
            print("Physician: How long has it been?")
            print("Patient: About 3 days.")
            print("\nOr paste as-is and I'll try to fix it automatically.")
            print("=" * 60)

            print("\nPaste your conversation now:\n")

            try:
                # Read the pasted text
                pasted_text = input("")

                if not pasted_text:
                    print("\nNo text pasted.")
                    return None

                # Clean up the text
                pasted_text = pasted_text.strip()

                # Try to split by common patterns
                lines = []

                # First, try to split by newlines
                if '\n' in pasted_text:
                    lines = pasted_text.split('\n')
                else:
                    # If it's all on one line, try to split by speaker patterns
                    # Pattern 1: "Speaker: text" pattern (with asterisks)
                    pattern1 = r'(\*?\*?\s*(?:Physician|Patient|Doctor|Dr\.?)\s*\*?\*?\s*:\s*[^:]+?(?=\s*(?:\*?\*?\s*(?:Physician|Patient|Doctor|Dr\.?)\s*\*?\*?\s*:|$)))'
                    matches1 = re.findall(pattern1, pasted_text, re.IGNORECASE)

                    # Pattern 2: "**Speaker**: text" pattern
                    pattern2 = r'(\*\*[^:]+?\*\*:\s*[^:]+?(?=\s*\*\*[^:]+?\*\*:|$))'
                    matches2 = re.findall(pattern2, pasted_text)

                    # Pattern 3: Simple split by "Physician:" or "Patient:"
                    pattern3 = r'(Physician:|Patient:|Doctor:|Dr\.:)(.*?)(?=(?:Physician:|Patient:|Doctor:|Dr\.:|$))'
                    matches3 = re.findall(pattern3, pasted_text, re.IGNORECASE)

                    if matches1:
                        lines = matches1
                    elif matches2:
                        lines = matches2
                    elif matches3:
                        lines = [f"{speaker}{text}" for speaker, text in matches3]
                    else:
                        # Last resort: split by periods and question marks
                        sentences = re.split(r'(?<=[.!?])\s+', pasted_text)

                        # Group sentences into speaker turns
                        current_speaker = None
                        current_text = ""
                        for sentence in sentences:
                            if re.match(r'^(Physician|Patient|Doctor|Dr\.)', sentence, re.IGNORECASE):
                                if current_speaker:
                                    lines.append(f"{current_speaker}: {current_text}")
                                # Extract speaker from sentence
                                match = re.match(r'^((?:Physician|Patient|Doctor|Dr\.)\s*:?\s*)(.*)', sentence, re.IGNORECASE)
                                if match:
                                    current_speaker = match.group(1).strip()
                                    current_text = match.group(2).strip()
                            else:
                                current_text += " " + sentence

                        if current_speaker:
                            lines.append(f"{current_speaker}: {current_text}")

                # Clean up each line
                for line in lines:
                    line = line.strip()
                    if line:
                        # Fix common formatting issues
                        line = re.sub(r'\*\*(Physician|Patient|Doctor|Dr\.?)\*\*:', r'\1:', line)
                        line = re.sub(r'\*(Physician|Patient|Doctor|Dr\.?)\*:', r'\1:', line)
                        line = re.sub(r'\s+:\s*', ': ', line)
                        line = re.sub(r'\s{2,}', ' ', line)

                        # Ensure there's a colon
                        if ':' not in line:
                            # Try to add colon after speaker
                            match = re.match(r'^(Physician|Patient|Doctor|Dr\.?)(\s+)(.*)$', line, re.IGNORECASE)
                            if match:
                                line = f"{match.group(1)}: {match.group(3)}"

                        conversation_lines.append(line)

            except Exception as e:
                print(f"Error reading input: {e}")
                return None

        else:
            print("Invalid choice. Returning to menu.")
            return None

        if not conversation_lines:
            print("\nNo valid conversation lines found.")
            print("Make sure your conversation has 'Physician:' or 'Patient:' in it.")
            return None

        conversation = "\n".join(conversation_lines)
        print(f"\n✓ Conversation received ({len(conversation_lines)} lines)")

        # Show preview
        print("\nPreview of conversation:")
        print("-" * 40)
        for i, line in enumerate(conversation_lines[:5], 1):
            # Truncate long lines
            if len(line) > 60:
                print(f"{i}. {line[:57]}...")
            else:
                print(f"{i}. {line}")
        if len(conversation_lines) > 5:
            print(f"... and {len(conversation_lines) - 5} more lines")
        print("-" * 40)

        confirm = input("\nProcess this conversation? (y/n): ").lower().strip()
        if confirm != 'y':
            print("Conversation discarded.")
            return None

        return conversation

    def get_sample_conversation(self):
        """Return a sample medical conversation"""
        samples = {
            1: """Physician: Good morning, how are you feeling today?
Patient: Not too good, doctor. I've been having severe headaches for the past week.
Physician: Can you describe the pain?
Patient: It's a throbbing pain on both sides of my head. Sometimes it gets so bad I feel nauseous.
Physician: Have you taken any medication?
Patient: Yes, I tried ibuprofen but it only helps for a few hours.
Physician: Let me examine you.""",

            2: """Patient: I fell while hiking yesterday and hurt my ankle.
Physician: I see. Can you walk on it?
Patient: It's very painful to put weight on it. It's swollen and bruised.
Physician: Does it hurt when I press here?
Patient: Yes, that's very tender!
Physician: We should get an X-ray to check for fractures.""",

            3: """Physician: What brings you in today?
Patient: I've been coughing for two weeks and have a fever.
Physician: Any other symptoms?
Patient: Yes, I feel very tired and have body aches.
Physician: Let me listen to your lungs. Take a deep breath."""
        }

        print("\n" + "=" * 60)
        print("CHOOSE SAMPLE CONVERSATION")
        print("=" * 60)
        print("1. Headache case")
        print("2. Ankle injury case")
        print("3. Respiratory infection case")

        while True:
            try:
                choice = input("\nChoose sample (1-3): ").strip()
                if choice in ['1', '2', '3']:
                    return samples[int(choice)]
                else:
                    print("Please enter 1, 2, or 3")
            except ValueError:
                print("Invalid input.")

    def process_conversation(self, conversation):
        """Process the medical conversation"""
        print("\n" + "=" * 60)
        print("PROCESSING CONVERSATION...")
        print("=" * 60)

        # Parse conversation
        utterances = self.parse_conversation(conversation)

        # Display parsing results
        print(f"✓ Parsed {len(utterances)} utterances")

        if not utterances:
            print("✗ No valid utterances found. Please check the conversation format.")
            return None

        # Extract patient and physician speech
        patient_text = self.extract_patient_speech(utterances)
        physician_text = self.extract_physician_speech(utterances)

        print(f"✓ Found {len(patient_text)} patient utterances")
        print(f"✓ Found {len(physician_text)} physician utterances")

        # Generate medical summary
        medical_summary = self.generate_medical_summary(conversation, patient_text)

        # Analyze sentiment
        sentiment_analysis = self.analyze_sentiment(patient_text)

        # Generate SOAP note
        soap_note = self.generate_soap_note(patient_text, physician_text, medical_summary)

        # Store results
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "conversation": conversation,
            "utterances": utterances,
            "medical_summary": medical_summary,
            "sentiment_analysis": sentiment_analysis,
            "soap_note": soap_note,
            "statistics": {
                "total_utterances": len(utterances),
                "patient_utterances": len([u for u in utterances if u["speaker"] == "Patient"]),
                "physician_utterances": len([u for u in utterances if u["speaker"] == "Physician"]),
                "extracted_symptoms": len(medical_summary.get("symptoms", [])),
                "extracted_treatments": len(medical_summary.get("treatments_mentioned", [])),
                "body_parts_mentioned": len(medical_summary.get("body_parts_affected", []))
            }
        }

        print("✓ Processing complete!")
        return self.results

    def parse_conversation(self, conversation):
        """Parse conversation into structured utterances - IMPROVED VERSION"""
        utterances = []
        lines = conversation.strip().split('\n')

        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue

            # Clean up the line first
            line = line.replace('**', '').replace('*', '').strip()

            # Check for different formats
            if ':' in line:
                parts = line.split(':', 1)
                speaker = parts[0].strip()
                text = parts[1].strip() if len(parts) > 1 else ""

                # Standardize speaker labels
                speaker_lower = speaker.lower()
                if any(term in speaker_lower for term in ['physician', 'doctor', 'dr.', 'nurse', 'provider']):
                    speaker = "Physician"
                elif any(term in speaker_lower for term in ['patient', 'client', 'pt']):
                    speaker = "Patient"
                else:
                    # If speaker is too long or unclear, try to guess from content
                    if len(speaker) > 30:
                        # Probably not a speaker name
                        continue
                    elif text:
                        # Check if it's a question (likely physician)
                        if text.strip().endswith('?'):
                            speaker = "Physician"
                        else:
                            # Default to Patient for statements
                            speaker = "Patient"

                if text:
                    utterances.append({
                        "speaker": speaker,
                        "text": text,
                        "original": line,
                        "line_number": line_num
                    })
            else:
                # Try to extract speaker from line without colon
                # Pattern for "Physician text" or "Patient text"
                match = re.match(r'^(Physician|Patient|Doctor|Dr\.)\s+(.*)$', line, re.IGNORECASE)
                if match:
                    speaker = match.group(1)
                    text = match.group(2)

                    # Standardize speaker
                    speaker_lower = speaker.lower()
                    if any(term in speaker_lower for term in ['physician', 'doctor', 'dr.']):
                        speaker = "Physician"
                    else:
                        speaker = "Patient"

                    utterances.append({
                        "speaker": speaker,
                        "text": text,
                        "original": line,
                        "line_number": line_num
                    })

        return utterances

    def extract_patient_speech(self, utterances):
        """Extract all patient utterances"""
        return [u["text"] for u in utterances if u["speaker"] == "Patient"]

    def extract_physician_speech(self, utterances):
        """Extract all physician utterances"""
        return [u["text"] for u in utterances if u["speaker"] == "Physician"]

    def generate_medical_summary(self, conversation, patient_utterances):
        """Generate medical summary from conversation"""
        if not patient_utterances:
            return {
                "symptoms": [],
                "body_parts_affected": [],
                "treatments_mentioned": [],
                "diagnosis_keywords": [],
                "timeline": {},
                "severity": "Unknown",
                "patient_description": "No patient speech found"
            }

        all_text = " ".join(patient_utterances).lower()

        # Extract symptoms
        symptoms = []
        for term in self.medical_terms['symptoms']:
            if term in all_text:
                # Find context around the symptom
                pattern = r'([^.]*?' + re.escape(term) + r'[^.]*\.)'
                matches = re.findall(pattern, all_text)
                for match in matches:
                    symptoms.append(match.strip())

        # Extract body parts mentioned
        body_parts = []
        for part in self.medical_terms['body_parts']:
            if re.search(r'\b' + re.escape(part) + r'\b', all_text):
                body_parts.append(part)

        # Extract treatments
        treatments = []
        for treatment in self.medical_terms['treatments']:
            if re.search(r'\b' + re.escape(treatment) + r'\b', all_text):
                treatments.append(treatment)

        # Extract diagnosis keywords
        diagnosis_terms = []
        for term in self.medical_terms['diagnosis']:
            if re.search(r'\b' + re.escape(term) + r'\b', all_text):
                diagnosis_terms.append(term)

        # Extract timeline information
        timeline = self.extract_timeline(all_text)

        # Extract severity
        severity_keywords = ['severe', 'mild', 'moderate', 'intense', 'sharp', 'dull',
                            'unbearable', 'excruciating', 'minimal', 'slight']
        severity = "Unknown"
        for keyword in severity_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', all_text):
                severity = keyword.capitalize()
                break

        return {
            "symptoms": list(set(symptoms))[:10],
            "body_parts_affected": list(set(body_parts)),
            "treatments_mentioned": list(set(treatments)),
            "diagnosis_keywords": list(set(diagnosis_terms)),
            "timeline": timeline,
            "severity": severity,
            "patient_description": " ".join(patient_utterances[:3]) + ("..." if len(patient_utterances) > 3 else "")
        }

    def extract_timeline(self, text):
        """Extract timeline information"""
        timeline = {}

        # Look for duration patterns
        duration_patterns = [
            r'for (?:the past |last )?(\d+)\s*(?:day|week|month|year|hour)s?',
            r'since (\w+ \d+(?:, \d+)?|\d+/\d+/\d+|\d+-\d+-\d+)',
            r'(\d+) (?:day|week|month|year|hour)s? ago',
            r'about (\d+) (?:day|week|month|year|hour)s?',
            r'approximately (\d+) (?:day|week|month|year|hour)s?'
        ]

        for pattern in duration_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                timeline['duration'] = matches[0]
                break

        # Look for frequency
        freq_patterns = [
            r'every (\w+|\d+\s*\w+)',
            r'(\d+) times (?:a|per|each) (\w+)',
            r'(\d+)\s*-\s*(\d+) times',
            r'(constant|continuous|intermittent|occasional|frequent|daily|weekly|monthly)'
        ]

        for pattern in freq_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                if isinstance(matches[0], tuple):
                    timeline['frequency'] = ' '.join(matches[0])
                else:
                    timeline['frequency'] = matches[0]
                break

        return timeline

    def analyze_sentiment(self, patient_utterances):
        """Analyze patient sentiment"""
        if not patient_utterances:
            return {
                "overall_sentiment": "No patient speech",
                "sentiment_score": 0,
                "is_anxious": False,
                "intent": ["Unknown"],
                "key_emotional_words": []
            }

        all_text = " ".join(patient_utterances).lower()

        # Rule-based sentiment analysis
        positive_words = ['better', 'good', 'improving', 'relief', 'thank',
                         'appreciate', 'great', 'helpful', 'improved', 'fine',
                         'okay', 'alright', 'manageable', 'tolerable']
        negative_words = ['pain', 'hurt', 'bad', 'worse', 'worsening', 'severe',
                         'terrible', 'awful', 'horrible', 'unbearable', 'intolerable',
                         'difficult', 'struggling', 'suffering', 'miserable']
        anxious_words = ['worried', 'concerned', 'anxious', 'nervous', 'afraid',
                        'scared', 'frightened', 'panicked', 'terrified', 'stressed']

        sentiment_score = 0
        sentiment = "Neutral"

        # Count sentiment words
        for word in positive_words:
            if re.search(r'\b' + re.escape(word) + r'\b', all_text):
                sentiment_score += 1

        for word in negative_words:
            if re.search(r'\b' + re.escape(word) + r'\b', all_text):
                sentiment_score -= 1

        # Check for anxiety
        is_anxious = any(re.search(r'\b' + re.escape(word) + r'\b', all_text) for word in anxious_words)

        # Determine sentiment
        if sentiment_score > 2:
            sentiment = "Positive/Reassured"
        elif sentiment_score < -2:
            sentiment = "Negative/Concerned"
        elif is_anxious:
            sentiment = "Anxious/Worried"
        else:
            sentiment = "Neutral/Informative"

        # Analyze intent
        intent = self.determine_intent(patient_utterances)

        return {
            "overall_sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "is_anxious": is_anxious,
            "intent": intent,
            "key_emotional_words": self.extract_emotional_words(all_text)
        }

    def determine_intent(self, patient_utterances):
        """Determine patient intent"""
        if not patient_utterances:
            return ["Unknown"]

        text = " ".join(patient_utterances).lower()

        intents = {
            "seeking_diagnosis": ['what is', 'what could be', 'diagnose', 'what\'s wrong',
                                 'do i have', 'could it be', 'is it possible'],
            "seeking_treatment": ['treatment', 'medicine', 'medication', 'what should i do',
                                 'how to treat', 'what can i take', 'remedy', 'cure'],
            "seeking_reassurance": ['worry', 'concerned', 'anxious', 'is this serious',
                                   'should i worry', 'is it dangerous', 'emergency'],
            "reporting_symptoms": ['pain', 'hurt', 'ache', 'symptom', 'feeling',
                                  'experience', 'have been', 'been having'],
            "follow_up": ['follow up', 'check up', 'progress', 'how am i doing',
                         'follow-up', 'check-up', 'previous visit']
        }

        detected_intents = []
        for intent_type, keywords in intents.items():
            for keyword in keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', text):
                    detected_intents.append(intent_type.replace('_', ' ').title())
                    break

        return detected_intents if detected_intents else ["Reporting Information"]

    def extract_emotional_words(self, text):
        """Extract emotional words from text"""
        emotional_words = {
            'pain': ['pain', 'hurt', 'ache', 'sore', 'tender', 'throbbing', 'stabbing'],
            'worry': ['worry', 'concern', 'anxious', 'nervous', 'afraid', 'scared'],
            'relief': ['better', 'improved', 'relief', 'good', 'great', 'helpful'],
            'frustration': ['frustrated', 'annoyed', 'tired of', 'had enough', 'fed up'],
            'fear': ['frightened', 'terrified', 'panicked', 'alarmed', 'dread'],
            'comfort': ['comfortable', 'eased', 'soothed', 'calm', 'peaceful']
        }

        found_words = []
        for category, words in emotional_words.items():
            for word in words:
                if re.search(r'\b' + re.escape(word) + r'\b', text):
                    found_words.append(f"{word} ({category})")

        return list(set(found_words))[:5]

    def generate_soap_note(self, patient_text, physician_text, medical_summary):
        """Generate SOAP note"""
        # Subjective (patient-reported)
        subjective = {
            "chief_complaint": self.extract_chief_complaint(patient_text),
            "history_of_present_illness": self.extract_hpi(patient_text),
            "symptoms": medical_summary.get("symptoms", [])[:5],
            "patient_concerns": self.extract_patient_concerns(patient_text),
            "medications_tried": self.extract_medications(patient_text)
        }

        # Objective (observed/measured)
        objective = {
            "physician_observations": physician_text[-3:] if physician_text else ["No physician observations recorded"],
            "mentioned_examinations": self.extract_examinations(physician_text),
            "vitals_mentioned": self.extract_vitals(physician_text),
            "tests_ordered": self.extract_ordered_tests(physician_text)
        }

        # Assessment
        assessment = {
            "likely_diagnosis": " ".join(medical_summary.get("diagnosis_keywords", ["Needs further evaluation"])),
            "differential_diagnosis": self.generate_differential_dx(medical_summary),
            "severity": medical_summary.get("severity", "Unknown"),
            "urgency": self.assess_urgency(patient_text, physician_text)
        }

        # Plan
        plan = {
            "recommended_tests": self.suggest_tests(medical_summary),
            "treatment_suggestions": self.suggest_treatments(medical_summary),
            "follow_up": self.suggest_followup(medical_summary),
            "patient_instructions": self.generate_patient_instructions(medical_summary)
        }

        return {
            "Subjective": subjective,
            "Objective": objective,
            "Assessment": assessment,
            "Plan": plan
        }

    def extract_chief_complaint(self, patient_text):
        """Extract chief complaint from patient's first utterances"""
        if not patient_text:
            return "No chief complaint recorded"

        first_utterance = patient_text[0].lower()

        # Look for pain or symptom mentions
        pain_keywords = ['pain', 'hurt', 'ache', 'sore', 'problem', 'issue', 'complaint', 'trouble']
        for keyword in pain_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', first_utterance):
                # Extract the phrase containing the keyword
                sentences = re.split(r'[.!?]', first_utterance)
                for sentence in sentences:
                    if re.search(r'\b' + re.escape(keyword) + r'\b', sentence):
                        return sentence.strip().capitalize()

        return first_utterance[:100].capitalize() + ("..." if len(first_utterance) > 100 else "")

    def extract_hpi(self, patient_text):
        """Extract History of Present Illness"""
        if not patient_text:
            return "No HPI available"

        # Combine first few utterances for HPI
        hpi_text = " ".join(patient_text[:3])
        if len(patient_text) > 3:
            hpi_text += "..."

        return hpi_text

    def extract_patient_concerns(self, patient_text):
        """Extract patient concerns"""
        concerns = []
        concern_keywords = ['worry', 'concern', 'afraid', 'scared', 'anxious', 'nervous', 'frightened']

        for utterance in patient_text:
            for keyword in concern_keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', utterance.lower()):
                    # Extract the sentence with the concern
                    sentences = re.split(r'[.!?]', utterance)
                    for sentence in sentences:
                        if re.search(r'\b' + re.escape(keyword) + r'\b', sentence.lower()):
                            concerns.append(sentence.strip())
                            break

        return concerns[:3] if concerns else ["No specific concerns expressed"]

    def extract_medications(self, patient_text):
        """Extract medications mentioned"""
        meds = []
        med_keywords = ['ibuprofen', 'tylenol', 'aspirin', 'advil', 'aleve',
                       'medication', 'painkiller', 'antibiotic', 'prescription']

        for utterance in patient_text:
            for keyword in med_keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', utterance.lower()):
                    meds.append(keyword)

        return list(set(meds)) if meds else ["None mentioned"]

    def extract_examinations(self, physician_text):
        """Extract mentioned examinations"""
        examinations = []
        exam_keywords = ['examine', 'check', 'look at', 'listen', 'press', 'touch',
                        'feel', 'palpate', 'inspect', 'observe', 'test']

        for utterance in physician_text:
            for keyword in exam_keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', utterance.lower()):
                    examinations.append(utterance[:100] + ("..." if len(utterance) > 100 else ""))
                    break

        return examinations[:3] if examinations else ["No specific examinations mentioned"]

    def extract_vitals(self, physician_text):
        """Extract mentioned vital signs"""
        vitals = []
        vital_keywords = ['temperature', 'fever', 'blood pressure', 'heart rate',
                         'pulse', 'breathing', 'respiratory', 'oxygen', 'saturation']

        for utterance in physician_text:
            for keyword in vital_keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', utterance.lower()):
                    vitals.append(keyword)

        return list(set(vitals))

    def extract_ordered_tests(self, physician_text):
        """Extract tests ordered by physician"""
        tests = []
        test_keywords = ['x-ray', 'xray', 'mri', 'ct', 'scan', 'blood test',
                        'urine test', 'ultrasound', 'ecg', 'ekg']

        for utterance in physician_text:
            for keyword in test_keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', utterance.lower()):
                    tests.append(keyword)

        return list(set(tests))

    def generate_differential_dx(self, medical_summary):
        """Generate differential diagnosis"""
        dx = []

        symptoms = str(medical_summary.get('symptoms', [])).lower()
        body_parts = medical_summary.get('body_parts_affected', [])

        if any(part in ['head', 'neck'] for part in body_parts):
            if 'headache' in symptoms:
                dx.extend(["Tension headache", "Migraine", "Sinusitis"])

        if any(part in ['back', 'spine'] for part in body_parts):
            if 'pain' in symptoms:
                dx.extend(["Muscle strain", "Herniated disc", "Sciatica"])

        if any(part in ['chest'] for part in body_parts):
            if 'pain' in symptoms:
                dx.extend(["Costochondritis", "GERD", "Musculoskeletal pain"])

        return dx[:3] if dx else ["Needs further evaluation"]

    def assess_urgency(self, patient_text, physician_text):
        """Assess urgency of the case"""
        all_text = " ".join(patient_text + physician_text).lower()

        emergency_keywords = ['emergency', 'urgent', 'immediate', 'severe pain',
                            "can't breathe", 'chest pain', 'unconscious', 'bleeding heavily']
        urgent_keywords = ['soon', 'asap', 'today', 'now', 'worsening', 'getting worse']
        routine_keywords = ['routine', 'checkup', 'follow up', 'chronic', 'maintenance']

        for keyword in emergency_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', all_text):
                return "Emergency - Requires immediate attention"

        for keyword in urgent_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', all_text):
                return "Urgent - Should be addressed within 24-48 hours"

        for keyword in routine_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', all_text):
                return "Routine - Can be addressed in 1-2 weeks"

        return "Standard - Schedule appointment"

    def suggest_tests(self, medical_summary):
        """Suggest tests based on symptoms"""
        suggestions = []

        # Map symptoms to common tests
        test_mapping = {
            'head': ['CT scan', 'MRI brain', 'Neurological exam'],
            'chest': ['Chest X-ray', 'ECG', 'Blood tests (CBC, CRP)'],
            'abdomen': ['Abdominal ultrasound', 'Blood tests', 'Urinalysis'],
            'back': ['Spine X-ray', 'Lumbar MRI', 'Physical exam'],
            'limb': ['X-ray', 'Ultrasound', 'Physical exam'],
            'neck': ['Cervical spine X-ray', 'Neck MRI', 'Neurological exam']
        }

        for body_part in medical_summary.get('body_parts_affected', []):
            for key, tests in test_mapping.items():
                if key in body_part.lower():
                    suggestions.extend(tests)

        return list(set(suggestions))[:3] if suggestions else ["Physical examination recommended"]

    def suggest_treatments(self, medical_summary):
        """Suggest treatments based on symptoms"""
        suggestions = []

        symptoms_str = str(medical_summary.get('symptoms', [])).lower()

        if 'pain' in symptoms_str:
            suggestions.append("Pain management: NSAIDs, rest, ice/heat therapy")

        if any(part in str(medical_summary.get('body_parts_affected', [])).lower()
               for part in ['back', 'neck', 'shoulder', 'knee']):
            suggestions.append("Physical therapy evaluation")

        if 'infection' in str(medical_summary.get('diagnosis_keywords', [])).lower():
            suggestions.append("Antibiotics if bacterial infection confirmed")

        if 'fracture' in str(medical_summary.get('diagnosis_keywords', [])).lower():
            suggestions.append("Orthopedic consultation, possible immobilization")

        if 'headache' in symptoms_str or 'migraine' in symptoms_str:
            suggestions.append("Headache management: hydration, stress reduction, medication review")

        return suggestions if suggestions else ["Conservative management with follow-up"]

    def suggest_followup(self, medical_summary):
        """Suggest follow-up timing"""
        severity = medical_summary.get('severity', '').lower()

        if 'severe' in severity or 'emergency' in severity:
            return "Follow up in 24-48 hours or sooner if worsening"
        elif 'moderate' in severity:
            return "Follow up in 3-5 days"
        elif 'mild' in severity:
            return "Follow up in 1-2 weeks"
        else:
            return "Schedule follow-up in 1-2 weeks if symptoms persist"

    def generate_patient_instructions(self, medical_summary):
        """Generate patient instructions"""
        instructions = []

        if 'pain' in str(medical_summary.get('symptoms', [])).lower():
            instructions.append("Rest affected area, apply ice for 20 minutes every 2-3 hours")

        if 'fever' in str(medical_summary.get('symptoms', [])).lower():
            instructions.append("Stay hydrated, monitor temperature, rest")

        if any(part in ['back', 'neck'] for part in medical_summary.get('body_parts_affected', [])):
            instructions.append("Maintain proper posture, avoid heavy lifting")

        instructions.append("Return immediately if symptoms worsen or new symptoms develop")
        instructions.append("Take medications as prescribed")

        return instructions[:5]

    def display_results(self):
        """Display processing results"""
        if not self.results:
            print("\nNo results to display. Please process a conversation first.")
            return

        print("\n" + "=" * 60)
        print("PROCESSING RESULTS")
        print("=" * 60)

        # Display conversation summary
        stats = self.results.get("statistics", {})
        print(f"\n📊 Conversation Statistics:")
        print(f"   Total utterances: {stats.get('total_utterances', 0)}")
        print(f"   Patient utterances: {stats.get('patient_utterances', 0)}")
        print(f"   Physician utterances: {stats.get('physician_utterances', 0)}")

        # Display medical summary
        print("\n🏥 Medical Summary:")
        summary = self.results.get("medical_summary", {})
        if summary.get("symptoms"):
            symptoms_display = summary['symptoms'][:3]
            if len(summary['symptoms']) > 3:
                symptoms_display.append(f"... and {len(summary['symptoms']) - 3} more")
            print(f"   Symptoms: {', '.join(symptoms_display)}")
        if summary.get("body_parts_affected"):
            print(f"   Affected areas: {', '.join(summary['body_parts_affected'])}")
        if summary.get("severity") != "Unknown":
            print(f"   Severity: {summary.get('severity')}")
        if summary.get("timeline"):
            timeline = summary.get("timeline", {})
            if timeline.get("duration"):
                print(f"   Duration: {timeline.get('duration')}")

        # Display sentiment analysis
        print("\n😊 Sentiment Analysis:")
        sentiment = self.results.get("sentiment_analysis", {})
        print(f"   Overall: {sentiment.get('overall_sentiment', 'Unknown')}")
        print(f"   Intent: {', '.join(sentiment.get('intent', ['Unknown']))}")
        if sentiment.get('is_anxious'):
            print("   ⚠️  Patient shows signs of anxiety")
        if sentiment.get('key_emotional_words'):
            print(f"   Emotional words: {', '.join(sentiment['key_emotional_words'][:3])}")

        # Display SOAP note highlights
        print("\n📋 SOAP Note Highlights:")
        soap = self.results.get("soap_note", {})
        if soap.get("Subjective", {}).get("chief_complaint"):
            print(f"   Chief Complaint: {soap['Subjective']['chief_complaint']}")
        if soap.get("Assessment", {}).get("likely_diagnosis"):
            print(f"   Assessment: {soap['Assessment']['likely_diagnosis']}")
        if soap.get("Plan", {}).get("recommended_tests"):
            print(f"   Plan: {soap['Plan']['recommended_tests'][0]}")

        print("\n" + "=" * 60)

        # Ask if user wants to see detailed results
        while True:
            choice = input("\nView detailed results? (y/n): ").lower().strip()
            if choice == 'y':
                self.display_detailed_results()
                break
            elif choice == 'n':
                break
            else:
                print("Please enter 'y' or 'n'")

    def display_detailed_results(self):
        """Display detailed JSON results"""
        print("\n" + "=" * 60)
        print("DETAILED RESULTS (JSON FORMAT)")
        print("=" * 60)

        # Pretty print the results
        print(json.dumps(self.results, indent=2, default=str))

        print("\n" + "=" * 60)

    def save_results(self):
        """Save results to file"""
        if not self.results:
            print("\nNo results to save. Please process a conversation first.")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"medical_nlp_results_{timestamp}.json"

        try:
            with open(filename, 'w') as f:
                json.dump(self.results, f, indent=2, default=str)
            print(f"\n✓ Results saved to: {filename}")
            print(f"  Location: {os.path.abspath(filename)}")

            # Also save a readable text version
            txt_filename = f"medical_summary_{timestamp}.txt"
            self.save_text_version(txt_filename)

        except Exception as e:
            print(f"\n✗ Error saving file: {e}")

    def save_text_version(self, filename):
        """Save a human-readable text version"""
        try:
            with open(filename, 'w') as f:
                f.write("=" * 60 + "\n")
                f.write("MEDICAL CONVERSATION SUMMARY\n")
                f.write("=" * 60 + "\n\n")

                f.write("CONVERSATION:\n")
                f.write("-" * 40 + "\n")
                f.write(self.results.get("conversation", "No conversation") + "\n\n")

                f.write("MEDICAL SUMMARY:\n")
                f.write("-" * 40 + "\n")
                summary = self.results.get("medical_summary", {})
                if summary.get("symptoms"):
                    f.write(f"Symptoms: {', '.join(summary['symptoms'][:5])}\n")
                if summary.get("body_parts_affected"):
                    f.write(f"Affected areas: {', '.join(summary['body_parts_affected'])}\n")
                if summary.get("severity") != "Unknown":
                    f.write(f"Severity: {summary.get('severity')}\n\n")

                f.write("SOAP NOTE:\n")
                f.write("-" * 40 + "\n")
                soap = self.results.get("soap_note", {})
                if soap.get("Subjective", {}).get("chief_complaint"):
                    f.write(f"Chief Complaint: {soap['Subjective']['chief_complaint']}\n")
                if soap.get("Assessment", {}).get("likely_diagnosis"):
                    f.write(f"Assessment: {soap['Assessment']['likely_diagnosis']}\n")
                if soap.get("Plan", {}).get("recommended_tests"):
                    f.write(f"Plan: {', '.join(soap['Plan']['recommended_tests'])}\n")

            print(f"✓ Text summary saved to: {filename}")
        except Exception as e:
            print(f"Note: Could not save text version: {e}")

    def clear_conversation(self):
        """Clear current conversation and results"""
        self.conversation_history = []
        self.results = {}
        print("\n✓ Conversation and results cleared.")

    def run(self):
        """Main interactive loop"""
        print("\n" + "=" * 60)
        print("WELCOME TO PHYSICIAN NOTETAKER")
        print("Medical NLP Processing System")
        print("=" * 60)

        while True:
            self.display_menu()
            choice = self.get_user_choice()

            if choice == 1:
                # Enter new conversation
                conversation = self.input_conversation()
                if conversation:
                    self.process_conversation(conversation)
                    self.display_results()

            elif choice == 2:
                # Use sample conversation
                conversation = self.get_sample_conversation()
                if conversation:
                    print("\n" + "=" * 60)
                    print("SAMPLE CONVERSATION")
                    print("=" * 60)
                    print(conversation)
                    print("=" * 60)

                    confirm = input("\nProcess this conversation? (y/n): ").lower().strip()
                    if confirm == 'y':
                        self.process_conversation(conversation)
                        self.display_results()

            elif choice == 3:
                # View previous results
                self.display_results()

            elif choice == 4:
                # Save results
                self.save_results()

            elif choice == 5:
                # Clear conversation
                self.clear_conversation()

            elif choice == 6:
                # Exit
                print("\n" + "=" * 60)
                print("Thank you for using Physician Notetaker!")
                print("=" * 60)
                break


def main():
    """Main function"""
    # Check Python version
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required.")
        sys.exit(1)

    # Create and run the interactive system
    try:
        processor = InteractiveMedicalNLP()
        processor.run()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please make sure all dependencies are installed.")
        sys.exit(1)


if __name__ == "__main__":
    main()