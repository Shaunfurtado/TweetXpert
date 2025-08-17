# TweetXpert

### **AI-Powered Twitter Growth Tool**

This browser extension helps users effortlessly generate high-quality Twitter content while browsing the web. By analyzing the focus page or ongoing discussions, it provides AI-driven tweet suggestions and thread ideas, making it easier to grow and engage an audience in real time.
#### **Key Features:**

1. **AI-Powered Thread Generator** – Automatically creates optimized Twitter threads from articles, topics, or existing tweets, integrating multimedia for better engagement.
2. **Interest-Based Personalization** – Tailors content based on user preferences, bio, and selected topics to maintain a consistent personal brand.
3. **Context-Aware Content Generation** – Analyzes the current webpage or article being read to generate relevant, insightful tweets that align with the user’s niche and audience.
4. **Real-Time Tweet Suggestions** – Instantly provides tweet ideas while users browse the web or engage in Twitter conversations, ensuring seamless content creation.
5. **AI-Powered Tweet Refinement** – Enhances tweets with smart rewriting suggestions, offering constructive improvements to maximize impact.
6. **Diverse Content Suggestions** – Generates multiple tweet variations in different styles (e.g., fun, personal, discussion-based, informative) to suit different engagement strategies.

This tool is designed to make content creation effortless, helping users consistently share valuable insights and grow their Twitter presence without breaking their workflow.

#### **Instructions:**

**Browser Extension (Frontend):**
 ```sh
cd .\frontend
npm install
npm run format # Format code
npm run dev # Development mode
npm run build # Production Build
 ```

 **For using in browser extension:**
 Once the build succeeds, head over to `chrome://extensions/` , enable ‘Developer mode’ and ‘Load unpacked’ by selecting the build directory (/dist) that was just created!

**Backend:**
 ```sh
cd .\backend
python -m venv venv
source venv/bin/activate or .\venv\Scripts\Activate.ps1 
pip install -r requirements.txt
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask run # Run the server
 ```