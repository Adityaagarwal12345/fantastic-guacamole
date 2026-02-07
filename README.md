# PRA COREP Reporting Assistant (Prototype)

An LLM-assisted tool to help populate COREP Own Funds (C 01.00) templates (Prototype).

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **OpenAI API Key**:
    You will need an OpenAI API key to run the generation features.

## Running the Application

Run the Streamlit app with:

```bash
streamlit run app.py
```

## Usage

1.  Enter your OpenAI API Key in the sidebar.
2.  In the main text area, describe your financial scenario (e.g., "I have 100m in Common Equity Ties 1...").
3.  Click **Generate Template**.
4.  View the populated template and the audit log of which regulations were used.
