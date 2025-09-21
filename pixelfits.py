import streamlit as st
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import io
import base64

# Simple body shape classification rules
dress_recommendations = {
    'Pear': {
        'suitable': ['A-line dress', 'Empire waist dress', 'Fit-and-flare dress', 'Wrap dress'],
        'colors': ['Dark bottom, light top', 'Vertical stripes', 'Solid colors'],
        'avoid': ['Tight hip-hugging', 'Horizontal stripes on hips']
    },
    'Apple': {
        'suitable': ['Empire waist dress', 'A-line dress', 'Shift dress', 'Wrap dress'],
        'colors': ['V-neck styles', 'Flowing fabrics', 'Solid colors'],
        'avoid': ['Tight waist', 'Clingy materials']
    },
    'Hourglass': {
        'suitable': ['Bodycon dress', 'Wrap dress', 'Fit-and-flare', 'Belted dress'],
        'colors': ['Most colors work', 'Fitted styles', 'Show waist'],
        'avoid': ['Loose shapeless', 'Drop waist']
    },
    'Rectangle': {
        'suitable': ['Bodycon dress', 'Peplum dress', 'Belted dress', 'Ruffled dress'],
        'colors': ['Create curves', 'Textured fabrics', 'Layered looks'],
        'avoid': ['Straight cuts', 'Minimal styling']
    }
}

# Style tips
style_tips = {
    'Pear': "Emphasize your upper body and draw attention upward",
    'Apple': "Create a defined waistline and elongate your torso",
    'Hourglass': "Highlight your natural curves and maintain balance",
    'Rectangle': "Create curves and add dimension with textures"
}

# Set page configuration
st.set_page_config(page_title="Fashion Advisor Prototype", page_icon="👗", layout="wide")

# Header
st.title("👗 AI Fashion Advisor - Prototype")
st.markdown("**Upload your photo + body measurements → Get personalized dress recommendations → See virtual try-on**")

# Initialize session state
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False

# Sidebar for inputs
with st.sidebar:
    st.header("📝 Your Information")
    
    # Body measurements
    st.subheader("Body Measurements")
    height = st.number_input("Height (cm)", min_value=140, max_value=200, value=165, step=1)
    weight = st.number_input("Weight (kg)", min_value=40, max_value=120, value=60, step=1)
    bust = st.number_input("Bust (cm)", min_value=70, max_value=120, value=85, step=1)
    waist = st.number_input("Waist (cm)", min_value=60, max_value=100, value=70, step=1)
    hips = st.number_input("Hips (cm)", min_value=70, max_value=130, value=90, step=1)
    
    # Occasion
    occasion = st.selectbox("Occasion", ['casual', 'formal', 'party', 'work'])
    
    # Photo upload
    st.subheader("📸 Upload Your Photo")
    user_photo = st.file_uploader("Upload your photo", type=['jpg', 'jpeg', 'png'], key="user")
    
    if st.button("🔍 Analyze My Body Type", type="primary"):
        if user_photo:
            st.session_state.analysis_done = True
            st.session_state.user_photo = user_photo
            st.session_state.measurements = (height, weight, bust, waist, hips)
            st.session_state.occasion = occasion
            st.rerun()
        else:
            st.error("Please upload your photo first!")

# Main content area
if st.session_state.analysis_done and 'user_photo' in st.session_state:
    
    # Load user image
    user_image = Image.open(st.session_state.user_photo)
    height, weight, bust, waist, hips = st.session_state.measurements
    
    # -- Body Shape Analysis --
    try:
        bust_waist_ratio = bust / waist if waist > 0 else 0
        hip_waist_ratio = hips / waist if waist > 0 else 0
        bust_hip_ratio = bust / hips if hips > 0 else 0
        
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        
        if hip_waist_ratio > 1.25 and bust_hip_ratio < 0.9:
            body_shape = 'Pear'
        elif bust_waist_ratio > 1.25 and hip_waist_ratio < 1.1:
            body_shape = 'Apple'
        elif bust_waist_ratio > 1.2 and hip_waist_ratio > 1.2 and abs(bust - hips) <= 5:
            body_shape = 'Hourglass'
        else:
            body_shape = 'Rectangle'
        
        body_analysis = {
            'shape': body_shape,
            'bmi': round(bmi, 1),
            'bust_waist_ratio': round(bust_waist_ratio, 2),
            'hip_waist_ratio': round(hip_waist_ratio, 2),
            'measurements': {'height': height, 'weight': weight, 'bust': bust, 'waist': waist, 'hips': hips}
        }
    except:
        body_analysis = {'shape': 'Rectangle', 'bmi': 0, 'measurements': {}}

    # -- Skin Tone Detection --
    try:
        img_array = np.array(user_image)
        h, w = img_array.shape[:2]
        center_region = img_array[h//4:3*h//4, w//4:3*w//4]
        avg_color = np.mean(center_region.reshape(-1, 3), axis=0)
        r, g, b = avg_color
        brightness = (r + g + b) / 3
        if brightness > 180:
            skin_tone = 'Light'
        elif brightness > 120:
            skin_tone = 'Medium'
        else:
            skin_tone = 'Dark'
    except:
        skin_tone = 'Medium'

    # -- Dress Recommendation Logic --
    recommendations = dress_recommendations.get(body_analysis['shape'], dress_recommendations['Rectangle']).copy()
    
    if st.session_state.occasion == 'formal':
        formal_suggestions = ['Cocktail dress', 'Evening gown', 'Midi dress']
        recommendations['suitable'].extend(formal_suggestions)
    elif st.session_state.occasion == 'party':
        party_suggestions = ['Sequin dress', 'Little black dress', 'Bodycon dress']
        recommendations['suitable'].extend(party_suggestions)
    
    color_suggestions = {
        'Light': ['Pastels', 'Soft blues', 'Light pinks', 'Cream'],
        'Medium': ['Earth tones', 'Jewel tones', 'Warm colors', 'Coral'],
        'Dark': ['Bright colors', 'Bold patterns', 'Deep colors', 'Metallics']
    }
    recommendations['skin_tone_colors'] = color_suggestions.get(skin_tone, color_suggestions['Medium'])

    # Display results
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        st.subheader("📊 Your Analysis")
        st.image(user_image, caption="Your Photo", use_column_width=True)
        
        st.write("**Body Shape:** " + body_analysis['shape'])
        st.write("**Skin Tone:** " + skin_tone)
        st.write("**BMI:** " + str(body_analysis['bmi']))
        
        with st.expander("📏 Measurements Summary"):
            st.write(f"Height: {height} cm")
            st.write(f"Weight: {weight} kg")
            st.write(f"Bust: {bust} cm")
            st.write(f"Waist: {waist} cm")
            st.write(f"Hips: {hips} cm")
    
    with col2:
        st.subheader("👗 Dress Recommendations")
        
        st.write("**✅ Perfect for your body:**")
        for dress in recommendations['suitable'][:4]:
            st.write(f"• {dress}")
        
        st.write("**🎨 Colors that suit you:**")
        for color in recommendations['skin_tone_colors'][:3]:
            st.write(f"• {color}")
        
        st.write("**❌ Better to avoid:**")
        for avoid in recommendations['avoid']:
            st.write(f"• {avoid}")
        
        st.info("💡 **Tip:** " + style_tips.get(body_analysis['shape'], "Choose styles that make you feel confident!"))
    
    with col3:
        st.subheader("🔄 Virtual Try-On")
        
        outfit_photo = st.file_uploader("Upload outfit/dress image", type=['jpg', 'jpeg', 'png'], key="outfit")
        
        if outfit_photo:
            outfit_image = Image.open(outfit_photo)
            
            # -- Outfit Compatibility Analysis --
            compatibility_scores = {
                'Pear': {
                    'A-line dress': 95, 'Bodycon dress': 60, 'Shift dress': 80,
                    'Wrap dress': 90, 'Fit-and-flare': 95, 'Empire waist': 85
                },
                'Apple': {
                    'A-line dress': 90, 'Bodycon dress': 50, 'Shift dress': 85,
                    'Wrap dress': 95, 'Empire waist': 90, 'Fit-and-flare': 80
                },
                'Hourglass': {
                    'A-line dress': 85, 'Bodycon dress': 95, 'Shift dress': 70,
                    'Wrap dress': 95, 'Fit-and-flare': 90, 'Belted dress': 95
                },
                'Rectangle': {
                    'A-line dress': 80, 'Bodycon dress': 85, 'Shift dress': 60,
                    'Wrap dress': 80, 'Peplum dress': 90, 'Ruffled dress': 85
                }
            }
            outfit_type = st.selectbox("What type of dress is this?", 
                ['A-line dress', 'Bodycon dress', 'Shift dress', 'Wrap dress', 'Empire waist', 'Fit-and-flare', 'Belted dress', 'Peplum dress', 'Ruffled dress'])
            scores = compatibility_scores.get(body_analysis['shape'], compatibility_scores['Rectangle'])
            compatibility_score = scores.get(outfit_type, 70)
            
            if compatibility_score >= 85:
                st.success(f"🎉 Excellent match! ({compatibility_score}% compatibility)")
            elif compatibility_score >= 70:
                st.warning(f"👍 Good choice! ({compatibility_score}% compatibility)")
            else:
                st.error(f"🤔 Might not be ideal ({compatibility_score}% compatibility)")
            
            if st.button("✨ Generate Virtual Try-On"):
                # -- Virtual Try-On Creation --
                try:
                    user_img = user_image.resize((300, 400))
                    outfit_img = outfit_image.resize((300, 400))
                    combined = Image.new('RGB', (600, 400), 'white')
                    combined.paste(user_img, (0, 0))
                    combined.paste(outfit_img, (300, 0))
                    draw = ImageDraw.Draw(combined)
                    try:
                        font = ImageFont.truetype("arial.ttf", 20)
                    except:
                        font = ImageFont.load_default()
                    draw.text((50, 10), "You", fill='black', font=font)
                    draw.text((400, 10), "Outfit", fill='black', font=font)
                    virtual_tryon = combined
                except Exception as e:
                    st.error(f"Error creating virtual try-on: {str(e)}")
                    virtual_tryon = None
                
                if virtual_tryon:
                    st.image(virtual_tryon, caption="Virtual Try-On Preview", use_column_width=True)
                    feedback = f"""
                    **Outfit Analysis:**
                    - **Body Shape:** {body_analysis['shape']}
                    - **Outfit Type:** {outfit_type}
                    - **Compatibility:** {compatibility_score}%
                    - **Recommendation:** {'Perfect choice!' if compatibility_score >= 85 else 'Consider alternatives' if compatibility_score < 70 else 'Good option!'}
                    """
                    st.markdown(feedback)
        else:
            st.info("👆 Upload an outfit image to see how it looks on you!")
    
    st.markdown("---")
    st.subheader("🤖 Personal Fashion Assistant")
    
    chat_response = f"""
    Hi! Based on your analysis, here's what I recommend:
    
    **Your Body Type: {body_analysis['shape']}**
    
    🎯 **Perfect dresses for you:**
    {', '.join(recommendations['suitable'][:3])}
    
    🌈 **Colors that will make you glow:**
    {', '.join(recommendations['skin_tone_colors'][:3])}
    
    💡 **Pro tip:** {style_tips.get(body_analysis['shape'], 'Choose what makes you feel confident!')}
    
    Would you like to try on any specific outfit? Upload an image above! 👆
    """
    
    st.info(chat_response)
else:
    # Welcome screen
    st.markdown("## 🌟 How it works:")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 1️⃣ Input")
        st.write("• Upload your photo")
        st.write("• Enter body measurements")
        st.write("• Select occasion")
    
    with col2:
        st.markdown("### 2️⃣ Analysis")
        st.write("• AI analyzes body shape")
        st.write("• Detects skin tone")
        st.write("• Calculates compatibility")
    
    with col3:
        st.markdown("### 3️⃣ Results")
        st.write("• Personalized recommendations")
        st.write("• Virtual try-on preview")
        st.write("• Styling tips")
    
    st.markdown("### 👈 **Start by entering your information in the sidebar!**")
    
    st.markdown("---")
    st.subheader("📸 Sample Results")
    st.write("Here's what you can expect:")
    
    sample_col1, sample_col2 = st.columns(2)
    with sample_col1:
        st.write("**Body Analysis Results:**")
        st.write("• Body Shape: Hourglass")
        st.write("• Skin Tone: Medium")
        st.write("• BMI: 22.1")
    
    with sample_col2:
        st.write("**Recommendations:**")
        st.write("• Bodycon dress ✅")
        st.write("• Wrap dress ✅")
        st.write("• Jewel tones 🎨")
