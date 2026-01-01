import os
import uuid
import logging
from config import EMERGENT_LLM_KEY, UPLOAD_DIR

logger = logging.getLogger(__name__)

async def extract_document_data(file_path: str, mime_type: str, form_type: str) -> dict:
    """Extract data from uploaded document using AI"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"doc-extract-{uuid.uuid4()}",
            system_message="You are an expert document data extractor. Extract all form fields from the uploaded document and return them as JSON."
        ).with_model("gemini", "gemini-2.5-flash")
        
        file_content = FileContentWithMimeType(
            file_path=str(file_path),
            mime_type=mime_type
        )
        
        if form_type == "advance":
            prompt = """Extract all data from this Site Visit Advance Request form (Annexure-A).
Return a JSON object with these fields:
- date_of_travel: string (date)
- project_sites_planned: array of strings
- no_of_people: number
- expected_travel_time: number (hours)
- expected_travel_distance: number (km)
- vehicle_type: "OWN" or "HIRED"
- budget_petrol: number
- budget_maintenance: number
- budget_hired_vehicle: number
- budget_pocket_expenses: number
- remarks: string (optional)

Only return the JSON, no other text."""
        else:
            prompt = """Extract all data from this Site Visit Final Claim form (Annexure-B).
Return a JSON object with these fields:
- no_of_people_travelled: number
- actual_travel_time: number (hours)
- actual_travel_distance: number (km)
- vehicle_type: "OWN" or "HIRED"
- vehicle_number: string
- vehicle_make: string
- expense_petrol: number
- expense_maintenance: number
- expense_hired_vehicle: number
- expense_pocket: number
- travel_persons: array of {name, category, aadhar_no}
- project_visits: array of {project_site_name, arrival_time, buyer_name, plot_no}
- travel_legs: array of {start_place, start_time, end_time, next_place, reason, distance_km}
- remarks: string (optional)

Only return the JSON, no other text."""
        
        message = UserMessage(text=prompt, file_contents=[file_content])
        response = await chat.send_message(message)
        
        return {"raw_response": response}
        
    except Exception as e:
        logger.error(f"Document extraction error: {e}")
        raise

async def analyze_team_performance(analysis_data: dict, user_id: str) -> dict:
    """Analyze team performance using AI"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"team-analysis-{uuid.uuid4()}",
            system_message="You are a business analyst expert in real estate marketing team performance."
        ).with_model("openai", "gpt-5.2")
        
        prompt = f"""Analyze this team performance data for a real estate marketing company:

Date Range: {analysis_data['start_date']} to {analysis_data['end_date']}
Scope: {analysis_data['scope']}

Summary:
- Total Advance Requests: {analysis_data['total_advances']}
- Total Final Claims: {analysis_data['total_claims']}
- Total Advance Amount: ₹{analysis_data['total_advance_amount']:,.2f}
- Total Claim Amount: ₹{analysis_data['total_claim_amount']:,.2f}
- Total Users: {analysis_data['total_users']}
- Active Users (with site visits): {analysis_data['active_users']}
- Inactive Users: {analysis_data['inactive_users']}

Inactive Users:
{analysis_data['inactive_user_names']}

Provide analysis in this format:
1. ACTIVITY LEVELS: Overall assessment of marketing activity
2. TOP PERFORMERS: Identify highly active people/teams (if data allows)
3. INACTIVE MEMBERS: List people with no activity and recommendations
4. EXPENSE ANALYSIS: Patterns in expenses vs results
5. SUGGESTIONS: 3-5 actionable suggestions for better company money management

Be specific and actionable. Use bullet points."""

        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        return {"analysis": response}
        
    except Exception as e:
        logger.error(f"AI analysis error: {e}")
        raise
