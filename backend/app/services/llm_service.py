# backend\app\services\llm_service.py
from langchain_core.prompts import PromptTemplate
# from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.runnables import RunnablePassthrough
import json

class LLMService:
    def __init__(self):
        # # Initialize connection to local Ollama model
        # self.llm = ChatOllama(model="llama3.2:1b")
        # Initialize connection to Google's Gemini model
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
        
    def generate_tweet(self, extracted_content):
        # Define the tweet generation prompt
        prompt = PromptTemplate.from_template("""
        Craft an engaging tweet, no more than 280 characters, using only the following extracted content.

        GOAL:
        Create a tweet that will maximize engagement on Twitter by being:
        - Clear and concise with compelling language
        - Attention-grabbing in the first few words
        - Providing value to the reader
        - Perfectly aligned with the identified profile voice

        PROFILE VOICE ADAPTATION:
        1. First identify any profile information in the input:
        - Personal profile tone, target audience, keywords
        - Selected profile's tweeting style, linguistic patterns, catchphrases
        2. Adopt the primary voice characteristics:
        - Mimic their typical sentence structures and hook patterns
        - Use their characteristic keywords and hashtag style
        - Match their emotional tone and engagement approach
        - Selected profile takes priority if both are available

        REQUIREMENTS:
        - Must be under 280 characters
        - Include 1-2 relevant hashtags only if typical for the profile
        - Include URL only if provided in extracted content
        - Add a call-to-action that matches the profile's usual style
        - Use emojis only if they appear in the profile's typical style

        EXTRACTED CONTENT:
        {content}

        Return only the tweet text with no explanation or additional commentary.""")

        # Create a simple chain: format prompt -> run LLM -> parse output
        chain = (
            {"content": RunnablePassthrough()} 
            | prompt 
            | self.llm 
            | StrOutputParser()
        )
        
        # Execute the chain and return the result, ensuring it's within the 280 character limit
        try:
            result = chain.invoke(extracted_content).strip()
            if len(result) <= 280:
                return result
            else:
                # Truncate the result to fit within 280 characters
                return result[:277] + "..."
        except Exception as e:
            raise Exception(f"Error generating tweet: {str(e)}")
    
    def generate_thread(self, extracted_content):
        """
        Analyzes the provided content and generates a coherent Twitter thread.
        
        Args:
            extracted_content (str): The content to analyze and convert into a thread
            
        Returns:
            dict: A JSON object containing the generated thread
        """
        # Define the thread generation prompt
        thread_prompt = PromptTemplate.from_template("""
        You are a Twitter thread generation expert who transforms content into viral-worthy threads.

        INPUT CONTENT:
        {content}

        PROFILE CONTEXT:
        {profile_info}

        INSTRUCTIONS:
        1. First, determine if the content is substantial enough for a thread (if not, create a compelling 2-tweet thread anyway)
        2. Create a thread with 2-5 tweets maximum unless content absolutely requires more
        3. Structure the thread as follows:
        - First tweet: Hook + promise of value (must captivate in first 10 words)
        - Middle tweets: Deliver digestible insights in logical progression
        - Final tweet: Conclusion with clear takeaway + call to action

        TWEET FORMAT REQUIREMENTS:
        - Each tweet MUST be 280 characters or less
        - First tweet: Include 1-2 relevant hashtags and 1-2 strategic emojis
        - Middle tweets: Use bullet points or numbered lists for scannable content where appropriate
        - Include transitions between tweets ("But that's not all..." or "Here's where it gets interesting...")
        - Final tweet: Include 1 relevant hashtag and a specific call to action

        ENGAGEMENT OPTIMIZATION:
        - Use power words that trigger emotion or curiosity
        - Format content with strategic line breaks for readability
        - Create a knowledge gap in first tweet that later tweets fulfill
        - Ensure thread reads naturally when viewed as a whole

        RESPONSE FORMAT:
        Return ONLY valid JSON with this structure:
        ```json
        {{
            "thread": [
                {{
                    "id": 1,
                    "tweet": "First tweet content (280 chars max)",
                    "transition": "Natural transition to next tweet"
                }},
                {{
                    "id": 2,
                    "tweet": "Second tweet content (280 chars max)",
                    "transition": "Natural transition to next tweet"
                }},
                {{
                    "id": N, 
                    "tweet": "Final tweet content (280 chars max)",
                    "transition": ""
                }}
            ]
        }}
        """)
        
        try:
            # Create a chain: format prompt -> run LLM -> parse output as string first
            chain = (
                {"content": lambda x: x.get("content", ""), "profile_info": lambda x: x.get("profile_info", "")} 
                | thread_prompt 
                | self.llm 
                | StrOutputParser()
            )
            
            # Execute the chain
            result_str = chain.invoke({
                "content": extracted_content,
                "profile_info": self._extract_profile_info(extracted_content)
            })
            
            # Clean up the result string to ensure it's valid JSON
            # Remove any potential markdown code fences and whitespace
            result_str = result_str.strip()
            if result_str.startswith("```json"):
                result_str = result_str[7:]
            if result_str.endswith("```"):
                result_str = result_str[:-3]
            result_str = result_str.strip()
            
            # Parse the JSON response
            thread_data = json.loads(result_str)
            
            # Validate tweet lengths and truncate if necessary
            for tweet in thread_data.get("thread", []):
                if len(tweet.get("tweet", "")) > 280:
                    tweet["tweet"] = tweet["tweet"][:277] + "..."
            
            return thread_data
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing JSON from LLM: {str(e)}")
        except Exception as e:
            raise Exception(f"Error generating thread: {str(e)}")
    
    def analyze_profile(self, extracted_content):
        """
        Analyzes a Twitter profile and extracts insights using LLM.

        Args:
            extracted_content (str): Extracted profile page and tweets.

        Returns:
            dict: JSON-formatted profile analysis.
        """
        profile_prompt = PromptTemplate.from_template("""
        Analyze this Twitter profile with the precision of a social media expert.

        INPUT:
        {content}

        ANALYSIS REQUIREMENTS:
        1. TWEETING STYLE:
        - Identify primary communication style (informative, conversational, provocative, etc.)
        - Note voice characteristics (authoritative, friendly, technical, etc.)
        - Detect emotion/sentiment patterns

        2. LINGUISTIC PATTERNS:
        - Extract recurring keywords (minimum 5, maximum 10)
        - Identify signature hashtags (maximum 5)
        - Isolate unique catchphrases or repeating expressions (2-3 examples)
        - Document sentence structures frequently used as hooks (2-3 examples)

        3. CONTENT STRATEGY:
        - Categorize primary content themes (3-5 themes)
        - Identify content types that generate highest engagement
        - Note posting patterns (thread usage, image inclusion, reply strategies)

        4. AUDIENCE TARGETING:
        - Determine likely target audience based on content
        - Identify emotional triggers used to connect with audience

        OUTPUT FORMAT:
        Return ONLY valid JSON with exactly these fields:
        ```json
        {{
            "tweeting_style": {{
                "primary_style": "Style description",
                "voice_characteristics": ["characteristic1", "characteristic2"],
                "sentiment_profile": "Overall sentiment analysis"
            }},
            "linguistic_patterns": {{
                "core_keywords": ["keyword1", "keyword2", "keyword3"],
                "signature_hashtags": ["hashtag1", "hashtag2"],
                "catchphrases": ["phrase1", "phrase2"],
                "hook_structures": ["hook1", "hook2"]
            }},
            "content_strategy": {{
                "primary_themes": ["theme1", "theme2", "theme3"],
                "high_engagement_content": ["content_type1", "content_type2"],
                "posting_patterns": ["pattern1", "pattern2"]
            }},
            "audience_targeting": {{
                "target_audience": ["audience_segment1", "audience_segment2"],
                "emotional_triggers": ["trigger1", "trigger2"]
            }}
        }}
        """)

        try:
            # Process extracted content through LLM
            chain = (
                {"content": lambda x: x.get("content", "")}
                | profile_prompt
                | self.llm
                | StrOutputParser()
            )

            # Execute and clean response
            result_str = chain.invoke({"content": extracted_content}).strip()
            
            try:
                # First try to parse as-is in case it's already valid JSON
                profile_analysis = json.loads(result_str)
            except json.JSONDecodeError:
                # If that fails, try to clean up markdown formatting
                if result_str.startswith("```json"):
                    result_str = result_str[7:]
                if result_str.endswith("```"):
                    result_str = result_str[:-3]
                result_str = result_str.strip()
                
                try:
                    profile_analysis = json.loads(result_str)
                except json.JSONDecodeError as e:
                    raise Exception(f"Invalid JSON format in LLM response: {str(e)}")
            
            return profile_analysis

        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing JSON from LLM: {str(e)}")
        except Exception as e:
            raise Exception(f"Error analyzing profile: {str(e)}")
    
    def _extract_profile_info(self, content):
        """
        Extracts profile information from the content if available
        
        Args:
            content (str): The content containing profile information
            
        Returns:
            str: Extracted profile information or empty string
        """
        # Try to extract profile information section
        if "Profile Information:" in content:
            profile_section = content.split("Profile Information:")[1].split("\n\n")[0]
            return f"Profile Information:{profile_section}"
        return ""

    def analyze_document_for_keywords(self, document_text):
        """Analyzes a document to generate comprehensive keyword sets and example phrases.

        Args:
            document_text (str): The document text to analyze.

        Returns:
            dict: JSON-formatted analysis containing keywords, phrases, and hashtags.
        """
        document_analysis_prompt = PromptTemplate.from_template("""
        You are a semantic analysis expert who extracts high-value keywords and patterns from documents.

        DOCUMENT:
        {content}

        EXTRACTION OBJECTIVE:
        Create a comprehensive, structured taxonomy of keywords and phrases that precisely map the semantic landscape of this document.

        EXTRACTION REQUIREMENTS:
        1. CORE TERMINOLOGY (max 15 terms):
        - Extract primary service/topic keywords with highest relevance
        - Include exact terminology used in the document
        - Rank by frequency and contextual importance

        2. SEMANTIC NETWORK (max 20 terms):
        - Identify synonyms and variations of core terms
        - Include industry-specific jargon and technical terminology
        - Extract professional terminology that signals expertise

        3. CONTEXTUAL PATTERNS (max 15 patterns):
        - Identify recurring topics that appear in proximity to core terms
        - Extract common discussion frameworks or approaches
        - Note problem-solution patterns in the document

        4. CONCEPTUAL TAXONOMY:
        - Create 3-5 thematic clusters of related keywords
        - Organize terms hierarchically by relevance and specificity
        - Map relationships between different concept groups

        5. AUDIENCE PROFILING:
        - Extract terms suggesting audience demographics
        - Identify professional indicators (industries, roles, expertise levels)
        - Map interest patterns and knowledge requirements
        - Note geographic or location-specific terminology

        6. PRACTICAL APPLICATIONS:
        - Generate 5-7 example phrases that encapsulate key concepts
        - Create 5-10 relevant hashtags formatted with "#" prefix
        - Suggest 3-5 search queries that would match this content

        OUTPUT FORMAT:
        Return ONLY valid JSON with exactly these fields:
        ```json
        {{
            "core_terminology": ["term1", "term2", "term3"],
            "semantic_network": {{
                "synonyms": ["term1", "term2"],
                "technical_terms": ["term1", "term2"],
                "industry_jargon": ["term1", "term2"]
            }},
            "contextual_patterns": ["pattern1", "pattern2"],
            "conceptual_taxonomy": {{
                "cluster1_name": ["term1", "term2"],
                "cluster2_name": ["term3", "term4"],
                "cluster3_name": ["term5", "term6"]
            }},
            "audience_profile": {{
                "professional_indicators": ["indicator1", "indicator2"],
                "interest_patterns": ["pattern1", "pattern2"],
                "demographic_signals": ["signal1", "signal2"],
                "geographic_terms": ["term1", "term2"]
            }},
            "practical_applications": {{
                "example_phrases": ["phrase1", "phrase2"],
                "hashtags": ["#hashtag1", "#hashtag2"],
                "search_queries": ["query1", "query2"]
            }}
        }}
        """)

        try:
            # Create a chain to process the document
            chain = (
                {"content": RunnablePassthrough()}
                | document_analysis_prompt
                | self.llm
                | StrOutputParser()
            )

            # Execute the chain
            result_str = chain.invoke(document_text).strip()

            # Clean up the result string and parse JSON
            if result_str.startswith("```json"):
                result_str = result_str[7:]
            if result_str.endswith("```"):
                result_str = result_str[:-3]
            result_str = result_str.strip()

            analysis_data = json.loads(result_str)
            return analysis_data

        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing JSON from LLM: {str(e)}")
        except Exception as e:
            raise Exception(f"Error analyzing document: {str(e)}")