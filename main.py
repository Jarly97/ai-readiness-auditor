import asyncio
from anthropic.types import TextBlock
from dotenv import load_dotenv
import anthropic
from nicegui import ui

load_dotenv()
client = anthropic.Anthropic()

# --- Core Logic ---

async def run_audit(industry: str, size: str, ai_usage: str) -> str:
    prompt = f"""
    You are an expert AI adoption consultant. Analyze this company profile and 
    produce a structured AI Readiness Audit Report.

    Company Profile:
    - Industry: {industry}
    - Company Size: {size}
    - Current AI Usage: {ai_usage}

    Your report must include exactly these five sections:

    1. READINESS SCORE: Give a score from 1-10 with one sentence explaining it.
    
    2. CURRENT STATE ANALYSIS: Two to three sentences on where they actually are 
    today based on their inputs.
    
    3. TOP 3 GAPS: The three most critical gaps blocking their AI maturity. 
    Each gap gets one sentence.
    
    4. PRIORITY RECOMMENDATIONS: Three specific, actionable next steps ranked 
    by impact. Each recommendation gets two sentences max.
    
    5. RISK FLAGS: Two risks they face if they delay AI adoption. 
    One sentence each.

    Be direct, specific to their industry, and avoid generic advice.
    """

    response = await asyncio.to_thread(
        lambda: client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
    )

    text_block = next(block for block in response.content if isinstance(block, TextBlock))
    return text_block.text


# --- UI ---

@ui.page('/')
def main_page():
    ui.add_head_html('''
    <style>
        body {
            background-color: #0f1117;
            font-family: "Segoe UI", sans-serif;
        }

        /* Force all Quasar inputs to be visible on dark background */
        .q-field__control {
            background: #1e2130 !important;
            border: 1px solid #3a3f5c !important;
            border-radius: 8px !important;
            color: white !important;
        }

        .q-field__native,
        .q-field__input,
        textarea {
            color: white !important;
            caret-color: white !important;
        }

        .q-field__label {
            color: #9ca3af !important;
        }

        .q-field--focused .q-field__control {
            border-color: #3b82f6 !important;
        }

        .q-field--float .q-field__label {
            color: #60a5fa !important;
        }

        /* Dropdown menu */
        .q-menu {
            background: #1e2130 !important;
            border: 1px solid #3a3f5c !important;
        }

        .q-item {
            color: white !important;
        }

        .q-item:hover {
            background: #2d3250 !important;
        }

        /* Output area */
        .output-box {
            background: #1e2130;
            border: 1px solid #3a3f5c;
            border-radius: 8px;
            padding: 20px;
            color: #e2e8f0;
            font-size: 0.875rem;
            line-height: 1.7;
            white-space: pre-wrap;
        }

        .output-box h1,
        .output-box h2,
        .output-box h3 {
            margin-top: 0.4em;
            margin-bottom: 0.15em;
        }

        .output-box p {
            font-size: 0.95rem;
            line-height: 1.6;
            margin-top: 0.1em;
            margin-bottom: 0.35em;
        }
    </style>
    ''')

    with ui.column().classes('w-full max-w-2xl mx-auto p-8 gap-6'):

        # Header
        ui.label('AI Readiness Auditor').classes(
            'text-3xl font-bold text-white'
        )
        ui.label(
            'Enter your company profile to receive a tailored AI maturity assessment.'
        ).classes('text-gray-400 text-sm')

        ui.separator()

        # Inputs
        industry_input = ui.input(
            label='Industry',
            placeholder='e.g. Healthcare, Infrastructure, Financial Services'
        ).classes('w-full')

        size_input = ui.select(
            label='Company Size',
            options=[
                '1–50 employees',
                '51–500 employees',
                '501–5000 employees',
                '5000+ employees'
            ]
        ).classes('w-full')

        ai_usage_input = ui.textarea(
            label='Current AI Usage',
            placeholder='Describe what AI tools or processes your company currently uses, if any.'
        ).classes('w-full')

        # Output area — hidden until result arrives
        output_container = ui.column().classes('w-full hidden')
        with output_container:
            ui.label('Audit Report').classes('text-white font-semibold text-lg')
            output_label = ui.markdown('').classes('output-box w-full text-white')

        spinner = ui.spinner(size='lg').classes('mx-auto hidden')

        # Button logic
        async def handle_audit():
            if not industry_input.value or not size_input.value or not ai_usage_input.value:
                ui.notify('Please fill in all fields.', color='negative')
                return

            output_container.classes(add='hidden')
            output_label.set_content('')
            spinner.classes(remove='hidden')

            result = await run_audit(
                industry_input.value,
                size_input.value,
                ai_usage_input.value
            )

            spinner.classes(add='hidden')
            output_label.set_content(result)
            output_container.classes(remove='hidden')

        ui.button('Generate Audit Report', on_click=handle_audit).classes(
            'w-full bg-blue-600 text-white font-semibold py-2 rounded'
        )


ui.run(title='AI Readiness Auditor', port=8080, reload=False)