import streamlit as st
import requests
import os
from datetime import datetime
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

os.environ['OPENWEATHER_API_KEY'] = '19f2a5652a8076d22b86e914d816e358'
os.environ['GROQ_API_KEY'] = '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'

st.set_page_config(page_title="🌦️ Weather Dashboard", layout="wide")

st.title("🌦️ AI-Powered Weather Dashboard")
st.markdown("Get real-time weather + AI insights for any city!")

col1, col2 = st.columns([2, 1])

with col1:
    city = st.text_input("Enter city name:", "New York")

with col2:
    units = st.selectbox("Units:", ["Metric (°C)", "Imperial (°F)"])

unit_param = "metric" if units == "Metric (°C)" else "imperial"

if city:
    try:
        api_key = os.getenv("OPENWEATHER_API_KEY")
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units={unit_param}"
        
        response = requests.get(url)
        data = response.json()
        
        if response.status_code == 200:
            st.success(f"✅ Weather data for {data['name']}, {data['sys']['country']}")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🌡️ Temperature", f"{data['main']['temp']}°")
            with col2:
                st.metric("💧 Humidity", f"{data['main']['humidity']}%")
            with col3:
                st.metric("💨 Wind Speed", f"{data['wind']['speed']} m/s")
            with col4:
                st.metric("🌊 Pressure", f"{data['main']['pressure']} hPa")
            
            st.markdown("---")
            
            weather_desc = data['weather'][0]['description'].title()
            st.info(f"**Current Weather:** {weather_desc}")
            
            st.markdown("---")
            
            st.subheader("🤖 AI Weather Insights")
            
            llm = ChatGroq(
                api_key=os.getenv("GROQ_API_KEY"),
                model_name="llama3-8b-8192"
            )
            
            prompt = f"""Analyze this weather data for {data['name']} and provide:
1. Weather summary (1-2 sentences)
2. What to wear recommendation
3. Activity suggestion
4. Health tips

Weather Data:
- Temperature: {data['main']['temp']}°
- Humidity: {data['main']['humidity']}%
- Wind Speed: {data['wind']['speed']} m/s
- Condition: {weather_desc}

Keep response concise and friendly!"""
            
            with st.spinner("🤔 AI is analyzing..."):
                response = llm.invoke(prompt)
                st.write(response.content)
            
            st.markdown("---")
            
            st.subheader("📊 Detailed Weather Data")
            
            details = {
                "Feels Like": f"{data['main']['feels_like']}°",
                "Min Temperature": f"{data['main']['temp_min']}°",
                "Max Temperature": f"{data['main']['temp_max']}°",
                "Visibility": f"{data.get('visibility', 'N/A')} m",
                "Cloudiness": f"{data['clouds']['all']}%",
                "Sunrise": datetime.fromtimestamp(data['sys']['sunrise']).strftime("%H:%M:%S"),
                "Sunset": datetime.fromtimestamp(data['sys']['sunset']).strftime("%H:%M:%S"),
            }
            
            for key, value in details.items():
                st.write(f"**{key}:** {value}")
        
        else:
            st.error(f"❌ City not found! Please try another city.")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

st.markdown("---")
st.caption("🔧 Built with Streamlit + OpenWeatherMap + Groq AI | Data updates in real-time")