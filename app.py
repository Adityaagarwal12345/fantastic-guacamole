import streamlit as st
import json
import os
from src.corep_models import OwnFundsTemplate
from src.rag_engine import SimpleRAGEngine

# Page Config
st.set_page_config(page_title="PRA COREP Assistant", layout="wide")

st.title("🛡️ PRA COREP Reporting Assistant (Prototype)")
st.markdown("""
This prototype demonstrates an LLM-assisted workflow for completing the **C 01.00 (Own Funds)** return.
It retrieves relevant rules from the PRA Rulebook and COREP Instructions to populate the template.
""")

# Sidebar: Configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("OpenAI API Key", type="password")
    if not api_key:
        st.warning("Please enter your OpenAI API Key to proceed.")
        st.stop()
    
    st.info("Loaded Knowledge Base: \n- PRA Rulebook (Own Funds)\n- COREP Instructions (C 01.00)")

# Initialize RAG Engine
@st.cache_resource
def get_rag_engine():
    # Use the absolute path or relative path to data
    data_dir = os.path.join(os.getcwd(), "data")
    return SimpleRAGEngine(data_dir)

rag = get_rag_engine()

# Main Interface
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Describe Reporting Scenario")
    user_query = st.text_area(
        "Enter your scenario (e.g., balance sheet figures):",
        height=150,
        placeholder="We have 100m in common shares, 20m in share premium, and 15m in retained earnings. We also have 5m in deferred tax assets relying on future profitability."
    )
    
    generate_btn = st.button("Generate Template", type="primary")

if generate_btn and user_query:
    with st.spinner("Analyzing regulations and mapping data..."):
        try:
            # 1. Retrieve Context
            context = rag.retrieve_context(user_query)
            
            # 2. Generate JSON via LLM
            # We construct a prompt that asks for JSON
            full_query = f"Based on these figures, populate the Own Funds template: {user_query}"
            
            # Call the LLM (Simulated call if no API key, but we enforced it in sidebar)
            response_text = rag.generate_response(full_query, api_key) # Need to update rag_engine to accept query
            
            # Clean up response if it has markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
                
            data = json.loads(response_text)
            
            # 3. Validation via Pydantic
            try:
                template = OwnFundsTemplate(**data)
                template.validate_totals()
                st.session_state['template_data'] = template
                st.session_state['validation_error'] = None
                st.session_state['raw_json'] = data
                st.session_state['context'] = context
            except Exception as e:
                 st.session_state['template_data'] = None
                 st.session_state['raw_json'] = data
                 st.session_state['validation_error'] = str(e)
                 st.session_state['context'] = context

        except Exception as e:
            st.error(f"Error during generation: {str(e)}")

# Display Results
if 'template_data' in st.session_state:
    with col2:
        st.subheader("2. Audit Log & Rationale")
        with st.expander("View Regulatory Context Used", expanded=True):
            st.markdown(st.session_state.get('context', 'No context retrieved.'))

    st.divider()
    
    st.subheader("3. Populated COREP Template (C 01.00)")
    
    if st.session_state.get('validation_error'):
        st.error(f"Validation Error: {st.session_state['validation_error']}")
        st.json(st.session_state['raw_json'])
    else:
        template = st.session_state['template_data']
        
        # Create a list for the dataframe
        rows = [
            template.r010.dict(),
            template.r020.dict(),
            template.r030.dict(),
            template.r040.dict(),
            template.r050.dict(),
            template.r524.dict(),
            template.r529.dict(),
        ]
        
        # Display as a clean table
        st.dataframe(
            rows, 
            column_order=["row_id", "description", "amount", "regulation_ref"],
            hide_index=True,
            use_container_width=True
        )
        
        st.success("Template populated and validated against internal logic.")

        # Download button
        st.download_button(
            "Download XBRL/JSON",
            data=json.dumps(st.session_state['raw_json'], indent=2),
            file_name="corep_c0100.json",
            mime="application/json"
        )

elif 'validation_error' in st.session_state: # Case where Pydantic failed but we have data
    st.error("Validation Failed")
    st.error(st.session_state['validation_error'])
    st.subheader("Raw Generated Data")
    st.json(st.session_state.get('raw_json', {}))
