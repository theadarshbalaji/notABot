import streamlit as st
import boto3
import pandas as pd

# --- FAKE 5-MINUTE LOGIN PAGE ---
# This is what your friend working on Cognito will replace.

st.set_page_config(page_title="Code Explorer", layout="wide")

password = st.text_input("Enter Demo Password", type="password")

if password == "demo123":
    
    # --- IF LOGIN IS GOOD, SHOW THE REAL DASHBOARD ---
    
    st.title("🤖 AI Codebase Explorer")
    st.write("Real-time dashboard of GitHub PR risk analysis, powered by AWS Bedrock.")
    
    # --- AWS DYNAMODB CONNECTION ---
    try:
        # IMPORTANT: For this to work on your laptop, you must
        # install the AWS CLI and run `aws configure` in your terminal
        # with the AWS keys.
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        table = dynamodb.Table('pr_analyses') # The table you will create
        
        # Fetch all data from the table
        response = table.scan()
        items = response.get('Items', [])
        
    except Exception as e:
        st.error(f"Error connecting to AWS DynamoDB: {e}")
        st.info("Ensure you have AWS credentials configured locally (`aws configure`) and have created the 'pr_analyses' table.")
        items = []
    
    # --- END OF AWS CONNECTION ---
    
    if not items:
        st.warning("No PR analyses found in the database. Go create a PR in your test repo!")
    else:
        # Sort by risk score, highest first
        items.sort(key=lambda x: int(x.get('risk_score', 0)), reverse=True)
        
        st.success(f"Fetched {len(items)} PR analyses from DynamoDB.")
        
        # --- DISPLAY THE DATA ---
        st.subheader("High-Risk PRs")
        
        # Convert list of dicts to a Pandas DataFrame for easy display
        df = pd.DataFrame(items)
        
        # Show the main table
        st.dataframe(df[['risk_score', 'title', 'summary', 'pr_url']])
        
        st.subheader("Latest Analysis Details")
        
        # Show the most high-risk one
        if items:
            latest = items[0]
            st.metric(label="Top Risk Score", value=f"{latest['risk_score']}/10")
            st.write(f"**Title:** [{latest['title']}]({latest['pr_url']})")
            st.write(f"**AI Summary:** {latest['summary']}")
            
            with st.expander("See Full AI Assessment"):
                st.markdown(latest['details']) # 'details' was the key we used

elif password:
    st.error("Wrong password. (Hint: it's 'demo123')")
else:
    st.info("Please enter the demo password to see the dashboard.")