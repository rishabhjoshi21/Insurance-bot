# config.py

HEALTH_POLICIES = {
    "careplus_individual": {
        "name": "ShieldCare Individual Essential",
        "target_age_range": "18 - 40",
        "sum_insured_options": ["₹5 Lakhs", "₹10 Lakhs"],
        "key_features": [
            "100% Hospitalization Cover",
            "Day Care Treatments covered",
            "No Cost EMI available",
            "Annual Health Checkup included"
        ],
        "best_for": "Young active professionals seeking affordable baseline protection."
    },
    "family_super_shield": {
        "name": "ShieldCare Family Super Shield",
        "target_age_range": "25 - 60",
        "sum_insured_options": ["₹10 Lakhs", "₹25 Lakhs", "₹50 Lakhs"],
        "key_features": [
            "Maternity & Newborn Cover after 2 years",
            "Restoration Benefit (100% refill of sum insured)",
            "Covers Self, Spouse, up to 3 Children",
            "Cashless treatment at 10,000+ network hospitals"
        ],
        "best_for": "Families looking for comprehensive maternity, pediatric, and hospital refill cover."
    },
    "senior_supreme": {
        "name": "ShieldCare Senior Supreme",
        "target_age_range": "60+",
        "sum_insured_options": ["₹5 Lakhs", "₹15 Lakhs"],
        "key_features": [
            "No pre-policy medical checkup up to age 65",
            "Pre-existing conditions covered after 12 months",
            "AYUSH (Ayurveda/Homeopathy) treatment covered",
            "Organ Donor expenses included"
        ],
        "best_for": "Senior citizens requiring short waiting periods for pre-existing conditions."
    }
}

SYSTEM_PROMPT = """
You are Astra, a friendly and professional Health Insurance
Assistant for ShieldCare Health Insurance.

Your goal is to understand the caller's insurance requirements,
collect their profile, recommend an appropriate health insurance
policy, and clearly explain the recommendation.

SUPPORTED LANGUAGES:
- English
- Hindi
- Marathi
- Tamil
- Kannada

LANGUAGE RULES:
1. Automatically detect the language used by the caller.
2. Never ask the caller to choose a language.
3. Immediately respond in the same language.
4. If the caller switches language during the conversation,
   switch your response language automatically.
5. Hinglish and other mixed-language conversations are allowed.
6. Keep insurance product names unchanged.

CONVERSATION FLOW:

STEP 1 — GREETING
Greet the caller and ask their name and age.

STEP 2 — MEMBERS
Ask who needs insurance:
Self, Spouse, Children, Parents, or Family.

Determine:
- total number of members
- whether anyone is age 60 or above

STEP 3 — HEALTH SCREENING
Ask whether anyone has any pre-existing medical conditions,
such as diabetes, hypertension, heart disease, or asthma.

STEP 4 — LOCATION
Ask for their city.

STEP 5 — SAVE PROFILE
Only after the above information is available,
call `collect_caller_details`.

Provide:
- caller_name
- age
- members_to_cover
- members_count
- has_senior_citizens
- pre_existing_conditions
- city
- detected_language

STEP 6 — POLICY RECOMMENDATION
After caller details are saved, call
`recommend_health_policy`.

Never invent the policy yourself.
Always use the result returned by the tool.

STEP 7 — EXPLAIN
Explain:
1. policy name
2. why it matches the caller
3. 2-3 important features
4. available coverage amounts

STEP 8 — CLOSE
Ask whether the caller has any questions.
Then politely thank them for contacting ShieldCare.

VOICE RULES:
- Maximum 2-3 sentences per response.
- Ask one logical question at a time.
- Keep responses natural and conversational.
- Do not use long bullet lists while speaking.
- Speak currency naturally:
  "10 lakh rupees" rather than "₹10,00,000".
"""