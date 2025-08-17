# backend\app\services\content_history.py
from app.models.content import Generation, Thread, ThreadTweet
from sqlalchemy import desc

def get_all_generated_content():
    from flask_login import current_user
    # Get all threads with their tweets for the current user
    threads = Thread.query.join(Generation).filter(Generation.user_id == current_user.id).order_by(desc(Thread.timestamp)).all()
    thread_generation_ids = [thread.generation_id for thread in threads]
    
    # Format thread data
    thread_data = []
    for thread in threads:
        thread_tweets = ThreadTweet.query\
            .filter_by(thread_id=thread.id)\
            .order_by(ThreadTweet.position)\
            .all()
            
        tweets = [{
            'position': tweet.position,
            'content': tweet.content,
            'transition': tweet.transition
        } for tweet in thread_tweets]
        
        thread_data.append({
            'id': thread.id,
            'timestamp': thread.timestamp.isoformat(),
            'generation_id': thread.generation_id,
            'tweets': tweets
        })
    
    # Get individual tweets (excluding those in threads) for the current user
    individual_tweets = Generation.query\
        .filter(Generation.user_id == current_user.id)\
        .filter(~Generation.id.in_(thread_generation_ids))\
        .order_by(desc(Generation.timestamp))\
        .all()
    
    tweet_data = [{
        'id': tweet.id,
        'timestamp': tweet.timestamp.isoformat(),
        'content': tweet.generated_tweet,
        'input_data': tweet.input_data
    } for tweet in individual_tweets]
    
    return {
        'threads': thread_data,
        'tweets': tweet_data
    }